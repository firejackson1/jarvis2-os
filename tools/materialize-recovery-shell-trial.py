#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Recreate the exact offline LCARS shell trial from its pinned stock inputs."""
import argparse
import hashlib
import importlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory


LCARS_CPIO_SHA256 = '5ef76de7a03b8eae1eac4af169dbd383d01e44a67ba00e7000f4348c556c1118'
TRIAL_CPIO_SHA256 = '4b307e5a6ba1b135d36354035b3e38313b9276b7a4df3e5465162feedc34e19b'
# This bit is the process setcurrent permission in the existing adbd self grant.
# The offset is valid only for the exact archived input pinned above.
SETCURRENT_OFFSET = 1656537


def apply_policy_control(cpio):
    if hashlib.sha256(cpio).hexdigest() != LCARS_CPIO_SHA256:
        raise ValueError('LCARS recovery archive differs from the reviewed shell-trial input')
    if cpio[SETCURRENT_OFFSET] != 0:
        raise ValueError('Expected the reviewed policy bit to be clear')
    updated = cpio[:SETCURRENT_OFFSET] + b'\x01' + cpio[SETCURRENT_OFFSET + 1:]
    if hashlib.sha256(updated).hexdigest() != TRIAL_CPIO_SHA256:
        raise ValueError('Patched recovery archive differs from the reviewed shell trial')
    return updated


def materialize(args):
    recipe, kit, stock, plugin, output = (path.resolve() for path in (
        args.recipe, args.tool_kit, args.stock_vendor_boot, args.plugin, args.output))
    if output.exists() or output.is_relative_to(recipe) or output.is_relative_to(kit):
        raise ValueError('Choose a fresh output outside the recipe and tool kit')
    sys.path.insert(0, str(recipe / 'tools'))
    try:
        lcars = importlib.import_module('materialize_stock_lcars')
        builder = importlib.import_module('build_stock_lcars')
    finally:
        sys.path.pop(0)
    host = kit / 'out/host/linux-x86/bin'
    pins = json.loads((recipe / 'fixture-tool-pins.json').read_text())['files']
    for pin in pins.values():
        lcars.require_digest(host / pin['destination'], pin['sha256'])
    avbtool = kit / 'external/avb/avbtool.py'
    lcars.require_digest(avbtool, lcars.AVBTOOL_SHA256)
    lcars.require_digest(stock, lcars.STOCK_VENDOR_BOOT)
    lcars.require_digest(plugin, args.plugin_sha256)
    lz4 = shutil.which('lz4')
    if not lz4:
        raise ValueError('An installed lz4 command is required')

    with TemporaryDirectory(prefix='jarvis2-shell-trial-', dir=output.parent) as directory:
        work = Path(directory)
        stock_cpio = lcars.unpack_stock_recovery(host, stock, work, lz4)
        baseline, _ = builder.add_extension(stock_cpio, plugin.read_bytes())
        archive = work / 'trial.cpio'
        archive.write_bytes(apply_policy_control(baseline))
        fragment = work / 'trial.cpio.lz4'
        subprocess.run([lz4, '-q', '-l', '-12', archive, fragment], check=True)
        lcars.repack(kit, stock, fragment, work / 'unsigned', lcars.VENDOR_BOOT_BYTES)
        image = work / 'vendor_boot.img'
        (work / 'unsigned/vendor_boot-unsigned.img').rename(image)
        tool = [sys.executable, avbtool]
        subprocess.run([
            *tool, 'add_hash_footer', '--image', image, '--partition_name', 'vendor_boot',
            '--partition_size', str(lcars.VENDOR_BOOT_BYTES), '--algorithm', 'NONE',
            '--hash_algorithm', 'sha256', '--salt', lcars.VENDOR_BOOT_SALT,
            '--internal_release_string', 'avbtool 1.2.0', '--prop',
            'com.android.build.vendor_boot.fingerprint:' + lcars.VENDOR_BOOT_FINGERPRINT,
        ], check=True)
        subprocess.run([*tool, 'verify_image', '--image', image], check=True)
        lcars.require_digest(image, args.expected_image_sha256)
        lcars.require_digest(stock, lcars.STOCK_VENDOR_BOOT)
        lcars.require_digest(plugin, args.plugin_sha256)
        output.mkdir(mode=0o700)
        image.rename(output / 'vendor_boot.img')


if __name__ == '__main__':
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('recipe', 'tool-kit', 'stock-vendor-boot', 'plugin', 'output'):
        parser.add_argument('--' + name, type=Path, required=True)
    parser.add_argument('--plugin-sha256', required=True)
    parser.add_argument('--expected-image-sha256', required=True)
    materialize(parser.parse_args())
