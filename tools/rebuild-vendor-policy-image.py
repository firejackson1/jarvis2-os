#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Reproduce the reviewed Jarvis2 vendor policy payload from local stock."""

import argparse
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    'jarvis2_vendor_erofs', Path(__file__).with_name('gapps-profile.py')
)
PROFILE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(PROFILE)
PIN = json.loads((ROOT / 'manifests/148a63d-vendor-policy-image-rehearsal.json').read_text())
TARGET = PIN['changed_file']
# libc++ from the same pinned GKI kernel-build-tools checkout as fec.
FEC_LIBCXX_SHA256 = '51e403f6b471dc79c548f9d8f8d09d999b3857c55f21800efab52cf77187653d'


def replay_policy(stock):
    if hashlib.sha256(stock).hexdigest() != PIN['stock_cil_sha256']:
        raise ValueError('Stock vendor CIL differs from the reviewed input')

    # The line numbers refer to the authenticated vendor CIL above.
    lines = stock.splitlines(keepends=True)
    renames = {
        5560: (b'vendor_configs_file_34_0', b'jarvis2_vendor_configs_nonmeta_diagnostic'),
        9548: (b'netdomain', b'jarvis2_non_tuner_for_ip_socket_control'),
        9549: (b'netdomain', b'jarvis2_non_tuner_for_ip_socket_control'),
        9550: (b'netdomain', b'jarvis2_non_tuner_for_ip_socket_control'),
        10970: (b'base_typeattr_564_34_0', b'jarvis2_metadata_diagnostic_564'),
        10976: (b'base_typeattr_565_34_0', b'jarvis2_metadata_diagnostic_565'),
        10981: (b'base_typeattr_568_34_0', b'jarvis2_metadata_diagnostic_568'),
    }
    for number, (old, new) in renames.items():
        lines[number - 1] = lines[number - 1].replace(old, new, 1)
    for number in (9547, 9755, 9756, 10257, 10259):
        lines[number - 1] = b'\n'
    for number, subject in ((9757, b'ppp_34_0'), (10258, b'racoon_34_0')):
        lines[number - 1] = (
            b'(allow ' + subject + b' vpn_data_file_34_0 (file (append getattr ioctl map read write)))\n'
        )
    result = b''.join(lines) + b"""
(typeattribute jarvis2_metadata_diagnostic_564)
(typeattributeset jarvis2_metadata_diagnostic_564 (and (base_typeattr_564_34_0) (not (aconfig_storage_metadata_file aconfig_storage_flags_metadata_file))))
(typeattribute jarvis2_metadata_diagnostic_565)
(typeattributeset jarvis2_metadata_diagnostic_565 (and (base_typeattr_565_34_0) (not (aconfig_storage_metadata_file aconfig_storage_flags_metadata_file))))
(typeattribute jarvis2_metadata_diagnostic_568)
(typeattributeset jarvis2_metadata_diagnostic_568 (and (base_typeattr_568_34_0) (not (aconfig_storage_metadata_file aconfig_storage_flags_metadata_file))))

(typeattribute jarvis2_vendor_configs_nonmeta_diagnostic)
(typeattributeset jarvis2_vendor_configs_nonmeta_diagnostic (and (vendor_configs_file_34_0) (not (vendor_apex_metadata_file))))
(typeattribute jarvis2_non_crosvm_diagnostic)
(typeattributeset jarvis2_non_crosvm_diagnostic (and (domain) (not (crosvm))))
(allow jarvis2_non_crosvm_diagnostic vendor_apex_metadata_file (file (read getattr map open)))


"""
    if hashlib.sha256(result).hexdigest() != PIN['replayed_cil_sha256']:
        raise ValueError('Replayed vendor CIL differs from the reviewed output')
    return result


def write_input_tar(archive, extracted, entries, policy):
    for relative, metadata in entries.items():
        item = extracted / relative
        info = archive.gettarinfo(str(item), relative or '.')
        info.mode = metadata['mode']
        info.uid = metadata['uid']
        info.gid = metadata['gid']
        info.uname = info.gname = ''
        # Linux extraction normalizes symlink modes and can drop security xattrs.
        # Take those values from the source image and pass them in PAX metadata.
        info.pax_headers = {
            'SCHILY.xattr.' + name: bytes.fromhex(value).decode('ascii')
            for name, value in metadata['xattrs'].items()
        }
        if not info.isfile():
            archive.addfile(info)
        elif relative == TARGET:
            info.size = len(policy)
            archive.addfile(info, io.BytesIO(policy))
        else:
            with item.open('rb') as stream:
                archive.addfile(info, stream)


def pinned_file(path, sha256, description):
    path = path.resolve(strict=True)
    if PROFILE.digest(path) != sha256:
        raise ValueError(f'{description} differs from the reviewed SHA256')
    return path


def fresh_output(output):
    output = output.parent.resolve(strict=True) / output.name
    if output == ROOT or ROOT in output.parents:
        raise ValueError('Output must be outside the source repository')
    if os.path.lexists(output):
        raise FileExistsError('Output already exists')
    return output


def reviewed_erofs_tools(fsck, mkfs):
    fsck = fsck.resolve(strict=True)
    mkfs = mkfs.resolve(strict=True)
    actual = (PROFILE.digest(fsck), PROFILE.digest(mkfs))
    builds = PIN['filesystem']
    if not any(actual == (pair['fsck_sha256'], pair['mkfs_sha256'])
               for pair in (builds, builds['debian12'])):
        raise ValueError('EROFS tools do not match a reviewed fsck/mkfs pair')
    return fsck, mkfs


def rebuild(stock, fsck, mkfs, output):
    stock = pinned_file(stock, PIN['stock_vendor_sha256'], 'Stock vendor image')
    image = PIN['filesystem']
    fsck, mkfs = reviewed_erofs_tools(fsck, mkfs)
    output = fresh_output(output)

    with PROFILE.ErofsMetadata(stock) as reader:
        geometry = reader.geometry
        entries = reader.snapshot()
    with tempfile.TemporaryDirectory(prefix='.jarvis2-vendor-', dir=output.parent) as directory:
        workspace = Path(directory)
        extracted = workspace / 'extracted'
        extracted.mkdir()
        subprocess.run([
            fsck, f'--extract={extracted}', '--no-xattrs', '--no-preserve-owner',
            '--preserve-perms', stock,
        ], stdout=sys.stderr, check=True)
        policy = replay_policy((extracted / TARGET).read_bytes())
        archive_path = workspace / 'vendor.tar'
        with tarfile.open(archive_path, 'x', format=tarfile.PAX_FORMAT) as archive:
            write_input_tar(archive, extracted, entries, policy)
        payload = workspace / 'vendor.erofs'
        subprocess.run([
            mkfs, '-d1', '-b4096', '-zlz4hc,9', '--workers=1',
            f"-T{geometry['build_epoch']}", '--mkfs-time', '--preserve-mtime',
            f"-U{geometry['uuid']}", '--tar=f', '--sort=path', payload, archive_path,
        ], stdout=sys.stderr, check=True)
        if payload.stat().st_size != image['rebuilt_payload_bytes']:
            raise ValueError('Rebuilt vendor payload has an unexpected length')
        pinned_file(payload, image['rebuilt_payload_sha256'], 'Rebuilt vendor payload')
        pinned_file(stock, PIN['stock_vendor_sha256'], 'Stock vendor image')
        os.link(payload, output)  # Publish only the verified bytes, without clobbering any path.
    return {'sha256': image['rebuilt_payload_sha256'], 'bytes': image['rebuilt_payload_bytes']}


def materialize(stock, fsck, mkfs, output, avb_tool_tree):
    output = fresh_output(output)
    avb_pin = json.loads((ROOT / 'manifests/avb-test-tool.json').read_text())
    avb_tool = pinned_file(avb_tool_tree / 'external/avb/avbtool.py', avb_pin['sha256'], 'AVB tool')
    footer = PIN['avb']
    fec = pinned_file(avb_tool_tree / 'out/host/linux-x86/bin/fec', footer['fec_tool_sha256'], 'FEC tool')
    runtime = pinned_file(fec.parent.parent / 'lib64/libc++.so', FEC_LIBCXX_SHA256, 'FEC libc++')
    stock = pinned_file(stock, PIN['stock_vendor_sha256'], 'Stock vendor image')

    spec = importlib.util.spec_from_file_location('vendor_footer_assembly', ROOT / 'tools/assemble-avb-images.py')
    assembler = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(assembler)
    avbtool = assembler.C.load_module('vendor_footer_avb', avb_tool)
    source = avbtool.ImageHandler(str(stock), read_only=True)
    try:
        _, header, descriptors, _ = avbtool.Avb()._parse_image(source)
    finally:
        source._image.close()
    trees = [entry for entry in descriptors if isinstance(entry, avbtool.AvbHashtreeDescriptor)]
    if len(trees) != 1 or trees[0].partition_name != 'vendor' or header.algorithm_type != 0:
        raise ValueError('Unexpected stock Vendor leaf footer')
    assembler.C.require_tree_geometry(trees[0])

    with tempfile.TemporaryDirectory(prefix='.jarvis2-vendor-footer-', dir=output.parent) as directory:
        assembled = Path(directory) / 'vendor.img'
        rebuild(stock, fsck, mkfs, assembled)
        command = assembler.footer_command(avb_tool, assembled, 'vendor', footer['footer_output_bytes'],
                                           header, trees[0], descriptors, avbtool)
        env = {'PATH': str(fec.parent) + os.pathsep + '/usr/bin:/bin',
               'LD_LIBRARY_PATH': str(runtime.parent), 'LC_ALL': 'C', 'TMPDIR': directory}
        subprocess.run([sys.executable, *command], env=env, stdout=sys.stderr, check=True)
        if assembled.stat().st_size != footer['footer_output_bytes']:
            raise ValueError('Rebuilt Vendor image has an unexpected length')
        pinned_file(assembled, footer['footer_output_sha256'], 'Rebuilt Vendor image')
        pinned_file(stock, PIN['stock_vendor_sha256'], 'Stock vendor image')
        os.link(assembled, output)
    return {'sha256': footer['footer_output_sha256'], 'bytes': footer['footer_output_bytes']}


def main():
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('stock-vendor', 'fsck-erofs', 'mkfs-erofs', 'output'):
        parser.add_argument('--' + name, type=Path, required=True)
    parser.add_argument('--avb-tool-tree', type=Path,
                        help='Build the complete Vendor image with the reviewed AVB hashtree and FEC')
    args = parser.parse_args()
    inputs = (args.stock_vendor, args.fsck_erofs, args.mkfs_erofs, args.output)
    try:
        result = rebuild(*inputs) if args.avb_tool_tree is None else materialize(*inputs, args.avb_tool_tree)
        print(json.dumps(result))
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        parser.exit(1, f'{error}\n')


if __name__ == '__main__':
    main()
