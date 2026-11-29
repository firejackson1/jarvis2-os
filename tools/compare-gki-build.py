#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Compare a local Jarvis2 GKI rebuild with pinned Google build 14657224 artifacts."""

import argparse
import hashlib
import json
from pathlib import Path
import struct
import subprocess

ROOT = Path(__file__).resolve().parents[1]
REFERENCE_SYMBOLS = {
    'System.map': '23f92dba39e3678b9b549835b87d5acae36572f444be29e86dd7876ee37dc4d1',
    'vmlinux.symvers': '831dfa48be042a2ea541cae9549776d827ee0562967c2058556e233a9da7309d',
}
REFERENCE_CERTIFICATE = '8ca0310f67330b77b46be1d85a4911f2e96bdac32bec27ab99bc4a8104bfe869'
MAX_IMAGE_BYTES = 128 * 1024 * 1024


def digest(path):
    if not path.is_file():
        raise ValueError(f'Expected a regular build artifact: {path.name}')
    with path.open('rb') as handle:
        return hashlib.file_digest(handle, 'sha256').hexdigest()


def read_bounded(path, limit):
    if not path.is_file():
        raise ValueError(f'Expected a regular build artifact: {path.name}')
    with path.open('rb') as handle:
        data = handle.read(limit + 1)
    if not 0 < len(data) <= limit:
        raise ValueError(f'Unexpected length for {path.name}')
    return data


def certificate_span(image, symbol_map):
    wanted = {'_text', 'system_certificate_list', '__cert_list_end', 'system_certificate_list_size'}
    symbols = {}
    for line in symbol_map.splitlines():
        address, _, name = line.split(maxsplit=2)
        if name in wanted:
            if name in symbols:
                raise ValueError(f'Duplicate certificate symbol: {name}')
            symbols[name] = int(address, 16)
    if set(symbols) != wanted:
        raise ValueError('Missing certificate symbols in System.map')
    base = symbols['_text']
    start = symbols['system_certificate_list'] - base
    end = symbols['__cert_list_end'] - base
    size = symbols['system_certificate_list_size'] - base
    if (not 0 <= start < end <= len(image) or not 0 <= size <= len(image) - 8 or
            struct.unpack_from('<Q', image, size)[0] != end - start):
        raise ValueError('Certificate span is incompatible with the image')
    return start, end


def certificate_only(reference, rebuilt, reference_span, rebuilt_span):
    if len(reference) != len(rebuilt) or reference_span != rebuilt_span:
        return False, None
    start, end = reference_span
    left, right = memoryview(reference), memoryview(rebuilt)
    pairs = ((left[:start], right[:start]), (left[end:], right[end:]))
    outside = sum(sum(a != b for a, b in zip(original, changed))
                  for original, changed in pairs if original != changed)
    return outside == 0 and left[start:end] != right[start:end], outside


def verify_compression(image, compressed, lz4):
    path = compressed.resolve(strict=True)
    if not path.is_file() or not 0 < path.stat().st_size <= MAX_IMAGE_BYTES:
        raise ValueError('Expected a regular LZ4 kernel image of bounded size')
    with subprocess.Popen([str(lz4), '-d', '-q', '-c', str(path)], stdout=subprocess.PIPE) as decoder:
        for offset in range(0, len(image), 1024 * 1024):
            expected = image[offset:offset + 1024 * 1024]
            if decoder.stdout.read(len(expected)) != expected:
                decoder.kill()
                raise ValueError('Compressed kernel does not match the decoded Image')
        if decoder.stdout.read(1):
            decoder.kill()
            raise ValueError('Compressed kernel does not match the decoded Image')
        if decoder.wait() != 0:
            raise ValueError('LZ4 kernel decompression failed')


def compare(reference, rebuilt, lz4):
    provenance = json.loads((ROOT / 'manifests/kernel-gki-14657224-provenance.json').read_text())
    payload = provenance['kernel_payload']
    expected = {'Image': payload['decoded_image_sha256'], 'Image.lz4': payload['sha256'],
                **REFERENCE_SYMBOLS}
    a, b = (read_bounded(path / 'Image', MAX_IMAGE_BYTES) for path in (reference, rebuilt))
    artifacts = {}
    for name, pin in expected.items():
        original = hashlib.sha256(a).hexdigest() if name == 'Image' else digest(reference / name)
        rebuilt_sha = hashlib.sha256(b).hexdigest() if name == 'Image' else digest(rebuilt / name)
        if original != pin:
            raise ValueError(f'Google reference hash differs for {name}')
        artifacts[name] = {'reference_sha256': original, 'rebuilt_sha256': rebuilt_sha,
                           'matches': original == rebuilt_sha}
    verify_compression(a, reference / 'Image.lz4', lz4)
    verify_compression(b, rebuilt / 'Image.lz4', lz4)
    ref_span = certificate_span(a, read_bounded(reference / 'System.map', 32 * 1024 * 1024).decode())
    new_span = certificate_span(b, read_bounded(rebuilt / 'System.map', 32 * 1024 * 1024).decode())
    ref_certificate = hashlib.sha256(a[slice(*ref_span)]).hexdigest()
    if ref_certificate != REFERENCE_CERTIFICATE:
        raise ValueError('Embedded Google certificate hash differs')
    only_certificate, outside = certificate_only(a, b, ref_span, new_span)
    return {'build_id': provenance['build_id'], 'artifacts': artifacts,
            'all_artifacts_match': all(item['matches'] for item in artifacts.values()),
            'both_compressed_images_match_their_decoded_image': True,
            'decoded_difference_limited_to_certificate': only_certificate,
            'decoded_differing_bytes_outside_certificate': outside,
            'reference_certificate_span': ref_span, 'rebuilt_certificate_span': new_span,
            'reference_certificate_sha256': ref_certificate,
            'rebuilt_certificate_sha256': hashlib.sha256(b[slice(*new_span)]).hexdigest()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--reference', type=Path, required=True)
    parser.add_argument('--rebuilt', type=Path, required=True)
    parser.add_argument('--lz4', default='lz4')
    args = parser.parse_args()
    try:
        report = compare(args.reference, args.rebuilt, args.lz4)
    except (OSError, ValueError) as error:
        parser.exit(2, f'{error}\n')
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0 if report['all_artifacts_match'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
