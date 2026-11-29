#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Verify an LCARS archive and prepare local image sets for installation review."""

import argparse
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import sys
import tarfile
from tempfile import TemporaryDirectory
import zipfile


ROOT = Path(__file__).resolve().parents[1]
PROFILE = 'manifests/avb-stock-15640252-profile.json'
RECIPE_FILES = (
    'fixture-tool-pins.json', 'tools/audit-ramdisk.py', 'tools/build_stock_lcars.py',
    'tools/materialize_stock_lcars.py', 'tools/prepare_ramdisk.py', 'tools/repack.py',
)


def load_tool(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


PACK = load_tool('lcars_package', ROOT / 'tools/package-candidate.py')
AUDIT = load_tool('lcars_chain_audit', ROOT / 'tools/audit-avb-chain.py')


def read_manifest(archive, allow_rehearsal):
    infos = archive.infolist()
    members = {info.filename: info for info in infos}
    expected = {*PACK.METADATA_NAMES, PACK.RECOVERY_PLUGIN, 'manifest.json',
                *('images/' + name for name in PACK.IMAGE_NAMES)}
    has_notices = PACK.RECOVERY_NOTICES in members
    if has_notices:
        expected.add(PACK.RECOVERY_NOTICES)
    if len(infos) != len(expected) or set(members) != expected:
        raise ValueError('Unexpected, duplicate or missing LCARS ZIP entries')
    for info in infos:
        if not stat.S_ISREG(info.external_attr >> 16) or info.flag_bits & 1:
            raise ValueError(f'Archive entry must be an unencrypted regular file: {info.filename}')
    if members['manifest.json'].file_size > 1048576:
        raise ValueError('Archive manifest exceeds its size limit')
    manifest = json.loads(archive.read('manifest.json'), object_pairs_hook=PACK.unique_object)
    if not isinstance(manifest, dict) or type(manifest.get('format')) is not int:
        raise ValueError('Expected an LCARS manifest')
    expected_format = 3 if has_notices else 2
    if 'vendor_policy' in manifest:
        vendor = manifest['vendor_policy']
        if (not has_notices or vendor != PACK.vendor_policy_record() or
            type(vendor['image']['bytes']) is not int):
            raise ValueError('Invalid reviewed Vendor reconstruction binding')
        expected_format = 4
    if manifest['format'] != expected_format:
        raise ValueError('Expected an LCARS manifest matching its contents')
    if (manifest.get('kind') != 'unofficial-offline-developer-preview' or
        any(manifest.get(key) is not False for key in ('google_payload_included',
            'stock_firmware_included', 'installable_ota', 'installer_included'))):
        raise ValueError('Archive cannot be used as a vanilla LCARS candidate')
    if type(manifest.get('rehearsal_only')) is not bool:
        raise ValueError('Missing or invalid rehearsal class')
    if manifest['rehearsal_only'] and not allow_rehearsal:
        raise ValueError('Temporary-key archive is limited to offline rehearsal')
    revision = manifest.get('source_revision')
    if not isinstance(revision, str) or not re.fullmatch('[0-9a-f]{40}', revision):
        raise ValueError('Missing or invalid ROM source revision')
    recovery = manifest.get('recovery')
    if not isinstance(recovery, dict) or recovery.get('plugin_member') != PACK.RECOVERY_PLUGIN:
        raise ValueError('Missing LCARS plug-in binding')
    PACK.reviewed_recovery({'recovery': {key: value for key, value in recovery.items()
                                        if key != 'plugin_member'}})
    if has_notices != ('notices_sha256' in recovery):
        raise ValueError('Missing or unexpected Recovery notice archive binding')
    PACK.sha256_value(manifest.get('image_proof_sha256'))
    records = manifest.get('files')
    if not isinstance(records, dict) or set(records) != expected - {'manifest.json'}:
        raise ValueError('Missing or unexpected manifest file records')
    for name, record in records.items():
        if (not isinstance(record, dict) or set(record) != {'bytes', 'sha256'} or
            type(record['bytes']) is not int or record['bytes'] <= 0 or
            record['bytes'] != members[name].file_size or
            (not name.startswith('images/') and record['bytes'] > 8 * 1024 * 1024)):
            raise ValueError(f'Invalid manifest size or record: {name}')
        PACK.sha256_value(record['sha256'])
    if records[PACK.RECOVERY_PLUGIN]['sha256'] != recovery['plugin_sha256']:
        raise ValueError('Plug-in record disagrees with the Recovery manifest')
    if has_notices and records[PACK.RECOVERY_NOTICES]['sha256'] != recovery['notices_sha256']:
        raise ValueError('Notice archive record disagrees with the Recovery manifest')
    return manifest


def process_members(archive, manifest, work):
    keep = {PACK.RECOVERY_PLUGIN, PACK.RECOVERY_NOTICES, PROFILE,
            *('images/' + name for name in PACK.IMAGE_NAMES)}
    for name, record in manifest['files'].items():
        hasher = hashlib.sha256()
        with archive.open(name) as source:
            if name in keep:
                destination = work / name
                destination.parent.mkdir(parents=True, exist_ok=True)
                with destination.open('xb') as target:
                    for chunk in iter(lambda: source.read(1048576), b''):
                        hasher.update(chunk)
                        target.write(chunk)
            else:
                for chunk in iter(lambda: source.read(1048576), b''):
                    hasher.update(chunk)
        if hasher.hexdigest() != record['sha256']:
            raise ValueError(f'ZIP member differs from the reviewed manifest: {name}')


def export_recipe(checkout, revision, output):
    data = subprocess.check_output(['git', '-C', checkout, 'archive', revision, *RECIPE_FILES])
    with tarfile.open(fileobj=io.BytesIO(data)) as snapshot:
        files = [member for member in snapshot if not member.isdir()]
        if len(files) != len(RECIPE_FILES) or {member.name for member in files} != set(RECIPE_FILES):
            raise ValueError('Recovery commit lacks the exact recipe files')
        for member in files:
            if not member.isfile() or member.size > 1048576:
                raise ValueError('Recovery recipe must consist of regular source files')
            target = output / member.name
            target.parent.mkdir(parents=True, exist_ok=True)
            with snapshot.extractfile(member) as source, target.open('xb') as destination:
                shutil.copyfileobj(source, destination)


def materialize_recovery(work, tool_kit, stock_vendor_boot, recovery):
    recipe = work / 'recovery-source'
    command = [sys.executable, recipe / 'tools/materialize_stock_lcars.py']
    if recovery['vendor_boot_sha256'] == PACK.RECOVERY_SHELL_TRIAL_SHA256:
        command = [sys.executable, ROOT / 'tools/materialize-recovery-shell-trial.py',
                   '--recipe', recipe]
    subprocess.run([*command, '--tool-kit', tool_kit, '--stock-vendor-boot', stock_vendor_boot,
                    '--plugin', work / PACK.RECOVERY_PLUGIN,
                    '--plugin-sha256', recovery['plugin_sha256'],
                    '--expected-image-sha256', recovery['vendor_boot_sha256'],
                    '--output', work / 'materialized'], check=True, stdout=subprocess.DEVNULL)


def checked_stock_files(directory, profile):
    files = {}
    for partition, record in profile['references'].items():
        path = PACK.regular(directory / (partition + '.img'))
        if path.stat().st_size != record['bytes'] or PACK.digest(path) != record['sha256']:
            raise ValueError(f'Stock input differs from the supported profile: {partition}')
        files[partition] = path
    return files


def require_stock_bindings(avbtool, images, chain, profile):
    expected_nodes = {'vbmeta': {'boot', 'oem', 'vbmeta_system'},
                      'boot': set(), 'oem': set(), 'vbmeta_system': set()}
    nodes = chain['nodes']
    if set(nodes) != set(expected_nodes) or any(
            node['flags'] != 0 or set(node['children']) != expected_nodes[name]
            for name, node in nodes.items()):
        raise ValueError('AVB flags or parent and child layout differ from the stock profile')

    avb = avbtool.Avb()
    bindings = []
    root_has_recovery = False
    for node in nodes:
        image = avbtool.ImageHandler(str(images / (node + '.img')), read_only=True)
        try:
            _, _, descriptors, _ = avb._parse_image(image)
        finally:
            image._image.close()
        for descriptor in descriptors:
            if isinstance(descriptor, (avbtool.AvbHashDescriptor, avbtool.AvbHashtreeDescriptor)):
                bindings.append(descriptor.partition_name)
                if (node == 'vbmeta' and descriptor.partition_name == 'vendor_boot' and
                    isinstance(descriptor, avbtool.AvbHashDescriptor)):
                    root_has_recovery = True
    expected = (set(profile['references']) - set(profile['unbound_references']) |
                {'system', 'system_ext', 'product'})
    if set(bindings) != expected or len(bindings) != len(expected) or not root_has_recovery:
        raise ValueError('AVB image coverage or the root Recovery binding is incomplete')
    return sorted(bindings)


def verify_chain(work, tool_kit, stock, root_pin, profile):
    avb_pin = json.loads((ROOT / 'manifests/avb-test-tool.json').read_text())
    avbtool = PACK.regular(tool_kit / 'external/avb/avbtool.py')
    if PACK.digest(avbtool) != avb_pin['sha256']:
        raise ValueError('Tool kit AVB script differs from its pin')
    tools = work / 'audit-tools'
    for relative in ('external/avb/avbtool.py', 'out/host/linux-x86/bin/avbtool'):
        path = tools / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(avbtool, path)
        path.chmod(0o755)

    images = work / 'chain-images'
    images.mkdir()
    references = {**stock, **{name: work / 'transition-images' / (name + '.img')
                             for name in ('init_boot', 'vendor_boot')}}
    vendor = work / 'images/vendor.img'
    if vendor.exists():
        references['vendor'] = vendor
    for name, path in references.items():
        (images / (name + '.img')).symlink_to(path)
    for name in PACK.IMAGE_NAMES:
        (images / name).symlink_to(work / 'images' / name)
    chain = AUDIT.audit(images, tools, work / 'avb-audit', root_pin)
    tool = load_tool('lcars_avb', tools / 'external/avb/avbtool.py')
    bindings = require_stock_bindings(tool, images, chain, profile)
    return {**chain, 'verified_image_bindings': bindings}


def review_fit(slot, candidate, capture, views, profile):
    planner = load_tool('lcars_slot_plan', ROOT / 'tools/slot-install-plan.py')
    has_vendor = 'images/vendor.img' in candidate
    if has_vendor and slot != 'a':
        raise ValueError('Vendor policy fit is supported for slot A only')
    rom = {name: candidate['images/' + name] for name in PACK.IMAGE_NAMES}
    bootstrap = {name: candidate['transition-images/' + name]
                 for name in ('init_boot.img', 'vendor_boot.img')}
    plan = planner.plan(slot, {'avb_offline_verified': True, 'files': rom}, views)
    layout = views[0]['layout']
    if layout['block_devices'][0]['size'] != capture['super']['bytes']:
        raise ValueError('Native super capacity differs from the saved capture')
    suffix = '_' + slot
    prefix_bytes = capture['metadata_prefix']['bytes']

    def captured_record(partition):
        physical = capture['physical'].get(partition)
        if physical is not None:
            return {key: physical[key] for key in ('bytes', 'sha256')}
        return {'bytes': views[0]['sizes'].get(partition),
                'sha256': capture['logical_sha256'].get(partition)}

    images = {**rom, **bootstrap}
    if has_vendor:
        images['vendor.img'] = candidate['images/vendor.img']
    old = capture['old_files']
    if set(old) != set(images):
        raise ValueError(f'The saved capture must provide all {len(images)} restore files')
    for name, image in images.items():
        partition = name[:-4] + suffix
        if old[name] != captured_record(partition) or old[name]['bytes'] != image['bytes']:
            raise ValueError(partition + ' restore image differs from the captured hash or exact size')
        if any(extent['target_data'] * planner.SECTOR_SIZE < prefix_bytes
               for extent in layout['partitions'].get(partition, ())):
            raise ValueError(partition + ' extent overlaps the captured metadata prefix')

    untouched = []
    for part, expected in profile['references'].items():
        if part + '.img' in images:
            continue
        partition = part + suffix
        if captured_record(partition) != expected:
            raise ValueError(partition + ' differs from the pinned stock foundation')
        untouched.append(part)
    return {'target_slot': slot, 'matched_shared_metadata_views': True,
            'restore_images_verified': len(old), 'candidate_images_fit': len(images),
            'untargeted_stock_references_verified': sorted(untouched),
            'other_slot_foundation_allocated': plan['other_slot_foundation_allocated'],
            'live_device_verified': False, 'installation_authorized': False}


def verify_saved_fit(candidate, profile, *, slot, inputs, capture_sha256, lpdump, lpdump_sha256):
    writer = load_tool('lcars_restore_checks', ROOT / 'tools/install-candidate.py')
    capture_path = PACK.regular(inputs / 'capture.json')
    metadata = PACK.regular(inputs / 'super-prefix.img')
    lpdump = PACK.regular(lpdump)
    PACK.sha256_value(lpdump_sha256)
    if PACK.digest(lpdump) != lpdump_sha256:
        raise ValueError('Native lpdump differs from its reviewed SHA-256')
    capture = writer.pinned(capture_path, capture_sha256)
    if (not isinstance(capture, dict) or type(capture.get('format')) is not int or
        capture['format'] != 1 or any(not isinstance(capture.get(key), dict) for key in
        ('physical', 'logical_sha256', 'metadata_prefix', 'old_files', 'super')) or
        set(capture['physical']) != set(writer.REQUIRED_PHYSICAL)):
        raise ValueError('Invalid saved capture or incomplete physical inventory')
    writer.device(capture['super'], hashed=False)
    for item in capture['physical'].values():
        writer.device(item)
    prefix = capture['metadata_prefix']
    writer.record(prefix)
    if (prefix['bytes'] % writer.PLAN.SECTOR_SIZE or prefix['bytes'] > 16 * 1024 * 1024 or
        prefix['bytes'] > capture['super']['bytes'] or metadata.stat().st_size != prefix['bytes'] or
        PACK.digest(metadata) != prefix['sha256']):
        raise ValueError('Saved super metadata prefix differs from the pinned capture')
    sizes = {name: capture['physical'][name]['bytes'] for name in writer.PLAN.PHYSICAL}
    views = writer.PLAN.load_views(str(lpdump), str(metadata), sizes)
    report = review_fit(slot, candidate, capture, views, profile)
    allocated = {name for name, extents in views[0]['layout']['partitions'].items() if extents}
    if set(capture['logical_sha256']) != allocated:
        raise ValueError('Saved capture must hash every allocated logical partition')
    for digest in capture['logical_sha256'].values():
        writer.pin(digest)
    old_files = capture['old_files']
    if 'images/vendor.img' in candidate:
        PACK.inventory(inputs / 'old-images', old_files)
        for info in old_files.values():
            writer.record(info)
        writer.PLAN.validate_images(inputs / 'old-images', {
            'writes': [{'file': name, **info} for name, info in old_files.items()]
        })
    else:
        writer.image_files(inputs / 'old-images', old_files)
    if (PACK.digest(lpdump) != lpdump_sha256 or PACK.digest(metadata) != prefix['sha256'] or
        PACK.digest(capture_path) != capture_sha256):
        raise ValueError('Saved fit inputs changed during inspection')
    return {**report, 'capture_sha256': capture_sha256, 'super_prefix_sha256': prefix['sha256'],
            'lpdump_sha256': lpdump_sha256}


def prepare(archive, archive_sha256, stock_images, recovery_source, tool_kit, root_pin,
            output, *, allow_rehearsal=False, fit=None, vendor_tools=None):
    PACK.sha256_value(archive_sha256)
    PACK.sha256_value(root_pin)
    archive = PACK.regular(archive)
    output = Path(os.path.abspath(output))
    input_directories = (ROOT, stock_images, recovery_source, tool_kit)
    if vendor_tools is not None:
        input_directories += (vendor_tools,)
    if (output.exists() or any(path.is_symlink() for path in (output, *output.parents)) or
        any(output.is_relative_to(path.resolve()) for path in input_directories)):
        raise ValueError('Choose a fresh output directory outside the inputs and source tree')
    if PACK.digest(archive) != archive_sha256:
        raise ValueError('Archive SHA-256 differs from the reviewed pin')

    with TemporaryDirectory(prefix='jarvis2-lcars-preflight-', dir=output.parent) as staging:
        work = Path(staging)
        with zipfile.ZipFile(archive) as package:
            manifest = read_manifest(package, allow_rehearsal)
            if 'vendor_policy' in manifest and vendor_tools is None:
                raise ValueError('Vendor policy preflight requires --vendor-tools')
            profile_bytes = (ROOT / PROFILE).read_bytes()
            profile = json.loads(profile_bytes)
            for name in PACK.IMAGE_NAMES:
                if manifest['files']['images/' + name]['bytes'] != profile['output_bytes'][name[:-4]]:
                    raise ValueError(f'Image length differs from the supported profile: {name}')
            process_members(package, manifest, work)
        if (work / PROFILE).read_bytes() != profile_bytes:
            raise ValueError('Archived stock profile differs from the supported profile')
        stock = checked_stock_files(stock_images, profile)
        recovery = manifest['recovery']
        if recovery['stock_vendor_boot_sha256'] != profile['references']['vendor_boot']['sha256']:
            raise ValueError('Manifest Recovery and stock profile disagree')
        recipe = work / 'recovery-source'
        export_recipe(recovery_source, recovery['source_revision'], recipe)
        materialized = work / 'materialized'
        materialize_recovery(work, tool_kit, stock['vendor_boot'], recovery)
        transition = work / 'transition-images'
        transition.mkdir()
        shutil.copyfile(stock['init_boot'], transition / 'init_boot.img')
        (materialized / 'vendor_boot.img').rename(transition / 'vendor_boot.img')
        if 'vendor_policy' in manifest:
            vendor = load_tool('lcars_vendor_reconstruction', ROOT / 'tools/rebuild-vendor-policy-image.py')
            rebuilt = vendor.materialize(stock['vendor'], vendor_tools / 'fsck.erofs',
                                         vendor_tools / 'mkfs.erofs', work / 'images/vendor.img',
                                         vendor_tools)
            if rebuilt != manifest['vendor_policy']['image']:
                raise ValueError('Rebuilt Vendor differs from the manifest')
        chain = verify_chain(work, tool_kit, stock, root_pin, profile)
        checked_stock_files(stock_images, profile)
        if PACK.digest(archive) != archive_sha256:
            raise ValueError('Archive changed during preflight')
        receipt = {
            'format': 1, 'archive_sha256': archive_sha256,
            'root_public_key_sha256': root_pin, 'source_revision': manifest['source_revision'],
            'recovery_source_revision': recovery['source_revision'],
            'rehearsal_only': manifest['rehearsal_only'], 'avb_chain_verified': True,
            'stock_profile_sha256': hashlib.sha256(profile_bytes).hexdigest(),
            'stock_reference_bytes_verified': True, 'device_contacted': False,
            'installation_authorized': False,
            'files': {str(path.relative_to(work)): {'bytes': path.stat().st_size,
                       'sha256': PACK.digest(path)} for directory in (work / 'images', transition)
                       for path in sorted(directory.iterdir())},
        }
        if 'vendor_policy' in manifest:
            receipt['vendor_policy_reconstructed'] = True
        if fit is not None:
            receipt['saved_capture_fit'] = verify_saved_fit(receipt['files'], profile, **fit)
        output.mkdir(mode=0o700)
        for name in ('images', 'transition-images'):
            (work / name).rename(output / name)
        if 'notices_sha256' in recovery:
            notice = Path(PACK.RECOVERY_NOTICES).name
            (work / PACK.RECOVERY_NOTICES).rename(output / notice)
            receipt['recovery_notices_sha256'] = recovery['notices_sha256']
        (output / 'avb-chain-report.json').write_text(json.dumps(chain, indent=2) + '\n')
        (output / 'verification.json').write_text(json.dumps(receipt, indent=2) + '\n')
    return receipt


if __name__ == '__main__':
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    for option in ('archive', 'stock-images', 'recovery-source', 'tool-kit', 'output'):
        parser.add_argument('--' + option, type=Path, required=True)
    parser.add_argument('--archive-sha256', required=True)
    parser.add_argument('--root-public-key-sha256', required=True)
    parser.add_argument('--allow-offline-rehearsal', action='store_true')
    parser.add_argument('--vendor-tools', type=Path)
    parser.add_argument('--fit-slot', choices=('a', 'b'))
    parser.add_argument('--fit-inputs', type=Path)
    parser.add_argument('--fit-capture-sha256')
    parser.add_argument('--fit-lpdump', type=Path)
    parser.add_argument('--fit-lpdump-sha256')
    args = parser.parse_args()
    fit = {'slot': args.fit_slot, 'inputs': args.fit_inputs, 'capture_sha256': args.fit_capture_sha256,
           'lpdump': args.fit_lpdump, 'lpdump_sha256': args.fit_lpdump_sha256}
    if any(value is not None for value in fit.values()) and any(value is None for value in fit.values()):
        parser.error('The saved capture fit check requires all five --fit options')
    try:
        result = prepare(args.archive, args.archive_sha256, args.stock_images, args.recovery_source,
                         args.tool_kit, args.root_public_key_sha256, args.output,
                         allow_rehearsal=args.allow_offline_rehearsal,
                         fit=fit if args.fit_inputs is not None else None,
                         vendor_tools=args.vendor_tools)
    except (OSError, ValueError, subprocess.CalledProcessError, tarfile.TarError, zipfile.BadZipFile) as error:
        parser.exit(1, f'LCARS preflight failed: {error}\n')
    print(json.dumps(result, indent=2))
