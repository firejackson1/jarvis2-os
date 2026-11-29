#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Replay the reviewed Jarvis2 SELinux policy from final images on a host."""

import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
POLICY_DIRS = {
    'system': 'system/system/etc/selinux',
    'system_ext': 'system_ext/etc/selinux',
    'product': 'product/etc/selinux',
    'vendor': 'vendor/etc/selinux',
    'odm': 'odm/etc/selinux',
}
POLICY_INPUTS = (
    'system/plat_sepolicy.cil',
    'system/mapping/34.0.cil',
    'system/mapping/34.0.compat.cil',
    'system_ext/system_ext_sepolicy.cil',
    'system_ext/mapping/34.0.compat.cil',
    'product/product_sepolicy.cil',
    'vendor/plat_pub_versioned.cil',
    'vendor/vendor_sepolicy.cil',
)
OPTIONAL_INPUTS = ('system_ext/mapping/34.0.cil', 'product/mapping/34.0.cil', 'odm/odm_sepolicy.cil')
STAMPS = {'system': 'plat', 'system_ext': 'system_ext', 'product': 'product'}
FLAGS = ['-m', '-M', 'true', '-G', '-c', '30']


def manifest(name):
    return json.loads((ROOT / 'manifests' / (name + '.json')).read_text())


def record(path):
    if not path.is_file():
        raise ValueError(f'Expected a regular file: {path}')
    with path.open('rb') as stream:
        return {'bytes': path.stat().st_size, 'sha256': hashlib.file_digest(stream, 'sha256').hexdigest()}


def policy_path(tree, key):
    part, rel = key.split('/', 1)
    return tree / POLICY_DIRS[part] / rel


def readback_record(tree, relative):
    path = tree / relative
    if path.resolve() != tree.resolve() / relative or path.is_symlink() or not path.is_file():
        raise ValueError(f'Missing or linked policy path in readback: {relative}')
    return record(path)


def verify_policy_inputs(tree):
    for key in OPTIONAL_INPUTS:
        path = policy_path(tree, key)
        if path.exists() or path.is_symlink():
            raise ValueError(f'Unexpected optional policy input: {key}')
    mapping = policy_path(tree, 'vendor/plat_sepolicy_vers.txt')
    readback_record(tree, mapping.relative_to(tree))
    if mapping.read_bytes().splitlines() != [b'34.0']:
        raise ValueError('Unexpected vendor policy mapping version')
    security = manifest('148a63d-static-security')['policy']
    replay = manifest('148a63d-native-user-strict-replay')
    rehearsal = manifest('148a63d-strict-policy-image-rehearsal')
    expected = dict(security['split_inputs'])
    for key, patch in replay['strict_replay']['control_patches'].items():
        expected[key] = patch['controlled']

    inputs = {}
    for key in POLICY_INPUTS:
        inputs[key] = readback_record(tree, policy_path(tree, key).relative_to(tree))
        if inputs[key] != expected[key]:
            raise ValueError(f'Policy bytes differ from the reviewed input: {key}')

    odm = policy_path(tree, 'odm/precompiled_sepolicy')
    odm_hash = readback_record(tree, odm.relative_to(tree))['sha256']
    if odm_hash != replay['archived_init_input_check']['stock_odm_precompiled_policy_sha256']:
        raise ValueError('Unexpected ODM precompiled policy')
    for part, basename in STAMPS.items():
        stamp = basename + '_sepolicy_and_mapping.sha256'
        candidate = policy_path(tree, f'{part}/{stamp}').relative_to(tree)
        changes = rehearsal['rebuild'][part]['changed_paths']
        expected_sha = next(digest for path, digest in changes.items() if Path(path).name == stamp)
        if readback_record(tree, candidate)['sha256'] != expected_sha:
            raise ValueError(f'Unexpected released policy stamp: {part}')
        stock = policy_path(tree, 'odm/precompiled_sepolicy.' + stamp).relative_to(tree)
        readback_record(tree, stock)
        if (tree / stock).read_bytes() == (tree / candidate).read_bytes():
            raise ValueError(f'ODM precompiled policy stamp unexpectedly matched: {part}')
    return inputs


def verify(images, stock_odm, tools, fsck):
    image_paths = {part: (images / (part + '.img')).resolve(strict=True)
                   for part in POLICY_DIRS if part != 'odm'}
    image_paths['odm'] = stock_odm.resolve(strict=True)
    original = {name: record(path) for name, path in image_paths.items()}
    stock_pins = {name: digest for digest, name in
                  (line.split() for line in (ROOT / 'stock-inputs.sha256').read_text().splitlines())}
    if original['odm']['sha256'] != stock_pins['odm.img']:
        raise ValueError('ODM differs from the reviewed stock input')

    pins = manifest('148a63d-static-security')['policy']['tools']
    compiler = tools / 'secilc'
    decoder = tools / 'checkpolicy'
    for name, path in (('secilc', compiler), ('checkpolicy', decoder), ('libcxx', tools / 'lib64/libc++.so')):
        if record(path) != pins[name]:
            raise ValueError(f'Policy tool differs from the reviewed input: {name}')
    env = {'LC_ALL': 'C', 'LD_LIBRARY_PATH': str(tools / 'lib64')}
    target = manifest('148a63d-strict-policy-image-rehearsal')['compiled_policy']

    with tempfile.TemporaryDirectory(prefix='jarvis2-policy-readback-') as temporary:
        tree = Path(temporary)
        for part, image in image_paths.items():
            subprocess.run([fsck, '--no-preserve', f'--extract={tree / part}', image],
                           stdout=subprocess.DEVNULL, check=True)
        inputs = verify_policy_inputs(tree)
        cil = [policy_path(tree, key) for key in POLICY_INPUTS]
        for mode, flags in (('strict', FLAGS), ('init', FLAGS + ['-N'])):
            output = tree / (mode + '.policy')
            subprocess.run([compiler, *flags, '-o', output, '-f', '/dev/null', *cil],
                           env=env, stdout=subprocess.DEVNULL, check=True)
            if record(output) != {'sha256': target['sha256'], 'bytes': target['bytes']}:
                raise ValueError(f'{mode} policy differs from the reviewed compiled policy')
        decoded = tree / 'decoded.cil'
        subprocess.run([decoder, '-b', '-M', '-C', '-o', decoded, tree / 'strict.policy'],
                       env=env, stdout=subprocess.DEVNULL, check=True)
        if re.search(r'(?m)^\s*\(typepermissive\s', decoded.read_text()):
            raise ValueError('A permissive domain is present in the compiled policy')

    if {name: record(path) for name, path in image_paths.items()} != original:
        raise ValueError('Image input changed during verification')
    return {
        'format': 1,
        'images': original,
        'policy_inputs': inputs,
        'strict_policy_sha256': target['sha256'],
        'strict_policy_bytes': target['bytes'],
        'init_mode_binary_matches': True,
        'stock_odm_stamp_matches': 0,
        'permissive_domains': 0,
        'hardware_boot_verified': False,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('images', 'stock-odm', 'tool-dir', 'fsck-erofs'):
        parser.add_argument('--' + name, required=True, type=Path)
    args = parser.parse_args()
    try:
        report = verify(args.images, args.stock_odm, args.tool_dir.resolve(), args.fsck_erofs.resolve())
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        parser.exit(1, f'{error}\n')
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
