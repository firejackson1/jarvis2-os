#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Bind independently trusted native build, fit, policy and signer reviews."""
import argparse
import hashlib
import json
import os
from pathlib import Path

PARTITIONS = ('system', 'system_ext', 'product')
ARTIFACTS = ('native-target-files', 'prepared-target-files', 'host-signer')
REVIEWS = ('build-review', 'preparation-review', 'image-review', 'fit-review',
           'policy-review', 'public-signer-review')
MAX_REVIEW_BYTES = 1024 * 1024


def regular(path):
    path = path.absolute()
    if path.resolve() != path or not path.is_file():
        raise ValueError(f'Expected a regular file without link ancestry: {path.name}')
    return path


def identity(path):
    path = regular(path)
    with path.open('rb') as stream:
        before = os.fstat(stream.fileno())
        digest = hashlib.file_digest(stream, 'sha256').hexdigest()
        after = path.stat()
    fields = ('st_dev', 'st_ino', 'st_size', 'st_mtime_ns', 'st_ctime_ns')
    if any(getattr(before, field) != getattr(after, field) for field in fields):
        raise ValueError(f'Input changed during readback: {path.name}')
    if not after.st_size:
        raise ValueError(f'Empty input: {path.name}')
    return {'bytes': after.st_size, 'sha256': digest}


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f'Duplicate review key: {key}')
        result[key] = value
    return result


def reviewed(path):
    with regular(path).open('rb') as stream:
        data = stream.read(MAX_REVIEW_BYTES + 1)
    if len(data) > MAX_REVIEW_BYTES:
        raise ValueError(f'Review exceeds size limit: {path.name}')
    parsed = json.loads(data, object_pairs_hook=unique_object)
    if not isinstance(parsed, dict):
        raise ValueError(f'Expected a review object: {path.name}')
    return parsed, hashlib.sha256(data).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def verify(inputs):
    native, prepared, signer = (identity(inputs[name]) for name in ARTIFACTS)
    values = [reviewed(inputs[name]) for name in REVIEWS]
    (build, prep, images, fit, policy, signer_review), pins = zip(*values)
    require(build['archive_integrity_validated'] is True and build['signed'] is False and
            {'sha256': build['archive_sha256'], 'bytes': build['archive_bytes']} == native and
            set(build['properties']) == set(PARTITIONS) and
            all(build['properties'][part][f'ro.{part}.build.type'] == 'user' for part in PARTITIONS),
            'Native build review does not bind the unsigned user archive')
    require(prep['native_variant'] == 'user' and prep['native_target_files'] == native and
            prep['prepared_target_files'] == prepared and prep['signing_performed'] is False and
            prep['device_contacted'] is False and
            type(prep['generated_entries_omitted']) is int and prep['generated_entries_omitted'] > 0 and
            prep['preparation']['image_regeneration_required'] is True and
            prep['preparation']['package_bytes_changed'] is False and prep['preparation']['signed'] is False,
            'Signing preparation review does not bind both unsigned archives')
    require(images['variant'] == 'user' and images['native_archive_sha256'] == native['sha256'] and
            images['signing_performed'] is False and images['device_contacted'] is False and
            images['image_inspection']['errors'] == [],
            'Native image review failed or used a different input')
    readback = images['image_inspection']['image_files']
    sizes = fit['checked_images']
    require(fit['variant'] == 'user' and fit['input_archive'] == native and
            fit['image_readback_sha256'] == pins[REVIEWS.index('image-review')] and
            fit['all_fit_supported_budgets'] is True and fit['signed_images_checked'] is False and
            fit['device_contacted'] is False and set(sizes) == set(PARTITIONS) and
            set(readback) == {part + '.img' for part in PARTITIONS} and
            all(sizes[part]['fits_supported_budget'] is True and
                sizes[part]['generated_image'] == readback[part + '.img'] for part in PARTITIONS),
            'AVB fit review does not bind the three reviewed native images')
    require(policy['mode'] == 'production' and policy['prepared_archive'] == prepared and
            policy['native_input_archive'] == native and policy['init_mode_binary_matches'] is True and
            type(policy['permissive_domains']) is int and policy['permissive_domains'] == 0 and
            policy['release_signing_performed'] is False and
            policy['final_signed_images_verified'] is False and policy['device_contacted'] is False,
            'SELinux policy review failed or used a different archive')
    require(signer_review['mode'] == 'production' and signer_review['prepared_target_files'] == prepared and
            signer_review['host_signer_binary'] == signer and
            signer_review['canonical_single_system_certificate_verified'] is True and
            signer_review['package_signatures_generated'] is False and
            signer_review['private_keys_accessed'] is False and signer_review['device_contacted'] is False,
            'Public signer review failed or used a different archive or signer binary')
    return {'format': 1, 'native_target_files': native, 'prepared_target_files': prepared,
            'host_signer_binary': signer, 'reviews': dict(zip(REVIEWS, pins)),
            'release_signing_performed': False, 'device_contacted': False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for option in (*ARTIFACTS, *REVIEWS, 'output'):
        parser.add_argument('--' + option, required=True, type=Path)
    args = vars(parser.parse_args())
    inputs = {option: args[option.replace('-', '_')] for option in (*ARTIFACTS, *REVIEWS)}
    output = args['output'].absolute()
    try:
        root = Path(__file__).resolve().parents[1]
        require(output.resolve() == output and not output.is_relative_to(root),
                'Use a fresh receipt outside the source checkout')
        require(not output.exists(), 'Use a fresh receipt path')
        receipt = verify(inputs)
        # For later stages, bind reports as bytes. The invocation owner must
        # authenticate who produced them before calling this local verifier.
        encoded = json.dumps(receipt, sort_keys=True, indent=2) + '\n'
        os.umask(0o077)
        with output.open('x') as stream:
            stream.write(encoded)
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.exit(1, f'Native signing handoff failed: {error}\n')


if __name__ == '__main__':
    main()
