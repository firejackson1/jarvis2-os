#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Stage the reviewed native-user policy replacements for an offline Android build."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]
PATCHES = ROOT / 'manifests/strict-userspace-patches'
POLICIES = {
    'system': 'plat_sepolicy.cil',
    'system_ext': 'system_ext_sepolicy.cil',
    'product': 'product_sepolicy.cil',
}


def identity(data):
    return {'bytes': len(data), 'sha256': hashlib.sha256(data).hexdigest()}


def neverallow_lines(data):
    return [line.strip() for line in data.splitlines() if line.lstrip().startswith(b'(neverallow')]


def replay(source, patch, work, records):
    original = source.read_bytes()
    if identity(original) != records['original']:
        raise ValueError(f'Source CIL identity differs for {source.name}')
    delta = patch.read_bytes()
    if identity(delta) != records['patch']:
        raise ValueError(f'Patch identity differs for {patch.name}')
    with tempfile.TemporaryDirectory(prefix='cil-', dir=work) as directory:
        before = Path(directory) / 'before.cil'
        before.write_bytes(original)
        pinned_patch = Path(directory) / 'control.patch'
        pinned_patch.write_bytes(delta)
        after = Path(directory) / 'after.cil'
        subprocess.run(['patch', '--batch', '--fuzz=0', '--no-backup-if-mismatch',
                        '-o', after, '-i', pinned_patch, before], check=True, capture_output=True)
        controlled = after.read_bytes()
    original_assertions = neverallow_lines(original)
    if (len(original_assertions) != records['unchanged_neverallow_lines'] or
            original_assertions != neverallow_lines(controlled)):
        raise ValueError(f'Neverallow assertions differ for {source.name}')
    if identity(controlled) != records['controlled']:
        raise ValueError(f'Controlled CIL identity differs for {source.name}')
    return controlled


def stamp(policy, mapping, expected_mapping):
    if identity(mapping)['sha256'] != expected_mapping:
        raise ValueError('Mapping identity differs from the reviewed 202404 input')
    return hashlib.sha256(policy + mapping).hexdigest().encode() + b'\n'


def stage(product_out, product_mapping, output):
    product_out = product_out.resolve(strict=True)
    product_mapping = product_mapping.resolve(strict=True)
    output = output.parent.resolve(strict=True) / output.name
    if any(output == root or root in output.parents for root in (ROOT, product_out)):
        raise ValueError('Output must be outside the source and product trees')
    if os.path.lexists(output):
        raise FileExistsError('Output already exists')

    pin = json.loads((ROOT / 'manifests/148a63d-native-user-strict-replay.json').read_text())
    records = pin['strict_replay']['control_patches']
    assembly = json.loads((ROOT / 'manifests/148a63d-strict-policy-image-rehearsal.json').read_text())

    with tempfile.TemporaryDirectory(prefix='.jarvis2-policy-', dir=output.parent) as directory:
        work = Path(directory)
        files = {}
        for part, policy_name in POLICIES.items():
            selinux = product_out / part / 'etc/selinux'
            archive_root = f'{part.upper()}/etc/selinux/'
            changes = [policy_name, 'mapping/34.0.cil'] if part == 'system' else [policy_name]
            for relative in changes:
                key = f'{part}/{relative}'
                assigned = PATCHES / (key.replace('/', '_') + '.patch')
                files[archive_root + relative] = replay(selinux / relative, assigned, work, records[key])
            mapping_path = product_mapping if part == 'product' else selinux / 'mapping/202404.cil'
            stamp_name = policy_name.removesuffix('.cil') + '_and_mapping.sha256'
            checksum = stamp(files[archive_root + policy_name], mapping_path.read_bytes(),
                             assembly['rebuild'][part]['stamp_mapping_sha256'])
            files[archive_root + stamp_name] = checksum

        archive = work / 'policy-overlay.zip'
        with zipfile.ZipFile(archive, 'x') as package:
            for path, contents in sorted(files.items()):
                info = zipfile.ZipInfo(path, (2009, 1, 1, 0, 0, 0))
                info.create_system = 3
                info.external_attr = 0o100644 << 16
                package.writestr(info, contents, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
        os.link(archive, output)
    return {path: identity(contents) for path, contents in sorted(files.items())}


def main():
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--product-out', type=Path, required=True)
    parser.add_argument('--product-mapping', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    try:
        print(json.dumps(stage(args.product_out, args.product_mapping, args.output), indent=2))
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        parser.exit(1, f'{error}\n')


if __name__ == '__main__':
    main()
