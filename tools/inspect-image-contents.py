#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Extract offline EROFS images and inspect packaging; does not certify AVB or boot."""
import argparse,base64,binascii,hashlib,importlib.util,io,json,re,stat,subprocess,sys,zipfile
import xml.etree.ElementTree as ET
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
PARTS=('system','system_ext','product')
PARTITION_ROOTS = {'SYSTEM': 'system/system', 'SYSTEM_EXT': 'system_ext', 'PRODUCT': 'product'}
PACKAGE_SUFFIXES = {'.apk', '.apex', '.capex'}
REQUIRED=('Jarvis2RemoteSettings.apk','Jarvis2TvControlsOverlay.apk',
          'TvSettingsTwoPanel.apk','Jarvis2LtvLauncher.apk','com.android.btservices.apex')
FORBIDDEN={'Updater.apk':'unsupported official OTA client',
           'TVLauncherNoGMS.apk':'unlicensed Google launcher',
           'TVRecommendationsNoGMS.apk':'unlicensed Google recommendations',
           'Settings.apk':'handset Settings','SystemUI.apk':'handset SystemUI'}
def sha(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        while chunk:=f.read(1024*1024):h.update(chunk)
    return h.hexdigest()


def prefix_sha256(stream, size):
    digest = hashlib.sha256()
    while size:
        block = stream.read(min(size, 1048576))
        if not block:
            raise ValueError('Truncated EROFS filesystem prefix')
        digest.update(block)
        size -= len(block)
    return digest.hexdigest()



def unique_archive_members(archive):
    entries = archive.infolist()
    members = {entry.filename: entry for entry in entries}
    if len(members) != len(entries):
        raise ValueError('Duplicate signed target-files archive member')
    return members


def verify_tree_members(work, archive, members, names, kind):
    verified = {}
    for name in sorted(names):
        partition, separator, relative = name.partition('/')
        if (not separator or partition not in PARTITION_ROOTS or
                any(part in ('', '.', '..') for part in relative.split('/'))):
            raise ValueError(f'Invalid {kind} path: {name}')
        entry = members.get(name)
        path = work / PARTITION_ROOTS[partition] / relative
        if (entry is None or entry.flag_bits & 1 or
                stat.S_IFMT(entry.external_attr >> 16) not in (0, stat.S_IFREG) or
                entry.file_size <= 0 or path.resolve() != path or not path.is_file() or
                path.stat().st_size != entry.file_size):
            raise ValueError(f'Missing or invalid {kind}: {name}')
        with archive.open(entry) as stream:
            digest = hashlib.file_digest(stream, 'sha256').hexdigest()
        if sha(path) != digest:
            raise ValueError(f'{kind.capitalize()} differs from the signed archive: {name}')
        verified[name] = {'bytes': entry.file_size, 'sha256': digest}
    return verified


def verify_release_features(work, target_files):
    """Compare tracked files from the authenticated archive with the extracted EROFS."""
    manifest = json.loads((ROOT / 'manifests/current-cb9334-inclusion.json').read_text())
    with zipfile.ZipFile(target_files) as archive:
        return verify_tree_members(work.resolve(), archive, unique_archive_members(archive),
                                   manifest['matching_feature_members'], 'tracked release feature')


def verify_installed_packages(work, target_files):
    """Bind the signed archive's standalone package entries to the final EROFS trees."""
    work = work.resolve()
    installed = set()
    for part in PARTS:
        partition = part.upper()
        expected_root = work / PARTITION_ROOTS[partition]
        for path in (work / part).rglob('*'):
            if path.suffix not in PACKAGE_SUFFIXES:
                continue
            if not path.is_relative_to(expected_root):
                raise ValueError('Unexpected installed package: ' + path.relative_to(work).as_posix())
            installed.add(partition + '/' + path.relative_to(expected_root).as_posix())
    with zipfile.ZipFile(target_files) as archive:
        members = unique_archive_members(archive)
        expected = {name for name in members if Path(name).suffix in PACKAGE_SUFFIXES}
        if not expected:
            raise ValueError('Signed archive has no installed package entries')
        if missing := expected - installed:
            raise ValueError('Missing installed package: ' + min(missing))
        if extra := installed - expected:
            raise ValueError('Unexpected installed package: ' + min(extra))
        return verify_tree_members(work, archive, members, expected, 'installed package')


def verify_archive_filesystems(images, target_files, target_files_sha256):
    if (target_files.is_symlink() or not target_files.is_file() or
        not re.fullmatch('[0-9a-f]{64}', target_files_sha256) or sha(target_files) != target_files_sha256):
        raise ValueError('Signed target-files archive SHA-256 or path differs from the reviewed input')

    spec = importlib.util.spec_from_file_location('image_contents_erofs', ROOT/'tools/gapps-profile.py')
    profiles = importlib.util.module_from_spec(spec)
    previous_setting = sys.dont_write_bytecode
    sys.dont_write_bytecode = True
    try:
        spec.loader.exec_module(profiles)
    finally:
        sys.dont_write_bytecode = previous_setting
    filesystems = {}
    with zipfile.ZipFile(target_files) as archive:
        members = unique_archive_members(archive)
        for partition in PARTS:
            name = partition + '.img'
            member = 'IMAGES/' + name
            entry = members.get(member)
            if (entry is None or entry.flag_bits & 1 or
                stat.S_IFMT(entry.external_attr >> 16) not in (0, stat.S_IFREG)):
                raise ValueError('Missing or invalid signed target-files image member: ' + member)
            with profiles.ErofsMetadata(images/name) as erofs:
                size = erofs.geometry['filesystem_bytes']
                erofs.file.seek(0)
                inspected = prefix_sha256(erofs.file, size)
            if entry.file_size < size:
                raise ValueError(name + ' is shorter than the final filesystem in the signed archive')
            with archive.open(entry) as source:
                if prefix_sha256(source, size) != inspected:
                    raise ValueError(name + ' filesystem bytes differ from the signed target-files archive')
            filesystems[name] = {'member': member, 'filesystem_bytes': size,
                                 'filesystem_sha256': inspected}
    if sha(target_files) != target_files_sha256:
        raise ValueError('Signed target-files archive changed during filesystem inspection')
    return {'target_files_sha256': target_files_sha256, 'filesystems': filesystems}


def verify_system_ota_trust(work, expected_sha256, *, target_files=None):
    """Verify the userspace trust archive in the supported Jarvis2 layout."""
    work = work.resolve()
    path = work / 'system/system/etc/security/otacerts.zip'
    matches = {entry for part in PARTS for entry in (work / part).rglob('otacerts.zip')}
    if matches != {path} or path.resolve() != path or not path.is_file():
        raise ValueError('Expected exactly one system OTA trust archive in userspace')
    limit = 65536
    with path.open('rb') as stream:
        contents = stream.read(limit + 1)
    if len(contents) > limit:
        raise ValueError('System OTA trust archive exceeds the size limit')

    member = 'releasekey.x509.pem'
    with zipfile.ZipFile(io.BytesIO(contents)) as certs:
        if certs.namelist() != [member]:
            raise ValueError('System OTA trust archive must contain only releasekey.x509.pem')
        info = certs.getinfo(member)
        if (info.flag_bits & 1 or stat.S_IFMT(info.external_attr >> 16) not in (0, stat.S_IFREG) or
                not 0 < info.file_size <= 16384):
            raise ValueError('Invalid system OTA certificate archive entry')
        lines = certs.read(info).splitlines()
    if (len(lines) < 3 or lines[0] != b'-----BEGIN CERTIFICATE-----' or
            lines[-1] != b'-----END CERTIFICATE-----'):
        raise ValueError('Expected one PEM-encoded system OTA certificate')
    try:
        der = base64.b64decode(b''.join(lines[1:-1]), validate=True)
    except binascii.Error as error:
        raise ValueError('Expected one PEM-encoded system OTA certificate') from error
    certificate = hashlib.sha256(der).hexdigest()
    if certificate != expected_sha256:
        raise ValueError('Expected system OTA certificate fingerprint differs from the pinned SHA-256')
    result = subprocess.run(['openssl', 'x509', '-inform', 'DER', '-outform', 'DER'],
                            input=der, capture_output=True, check=False)
    if result.returncode or result.stdout != der:
        raise ValueError('System OTA entry must be exactly one valid X.509 certificate')
    record = {'path': str(path.relative_to(work)), 'certificate_member': member,
              'certificate_sha256': certificate, 'archive_sha256': hashlib.sha256(contents).hexdigest()}
    if target_files is not None:
        archive_member = 'SYSTEM/etc/security/otacerts.zip'
        with zipfile.ZipFile(target_files) as signed:
            members = unique_archive_members(signed)
            userspace = {name for name in members
                         if name.partition('/')[0].lower() in PARTS and name.endswith('/otacerts.zip')}
            if userspace != {archive_member}:
                raise ValueError('Expected exactly one system OTA trust archive in the signed userspace')
            entry = members[archive_member]
            if (entry.flag_bits & 1 or stat.S_IFMT(entry.external_attr >> 16) not in (0, stat.S_IFREG) or
                    entry.file_size != len(contents) or signed.read(entry) != contents):
                raise ValueError('System OTA trust archive differs from the signed archive')
        record['signed_archive_member'] = archive_member
    return record


def inspect_build_identity(work, build_number, build_epoch, build_variant=None):
    errors = []
    variant = r'[^:/\s]+' if build_variant is None else re.escape(build_variant)
    expected_fingerprint = re.compile(
        r'[^:/\s]+/[^:/\s]+/[^:/\s]+:[^:/\s]+/[^:/\s]+/'
        + re.escape(build_number) + ':' + variant + r'/[^:/\s]+'
    )
    for part in PARTS:
        relative = Path(part) / ('system' if part == 'system' else 'etc') / 'build.prop'
        path = work / relative
        prefix = f'ro.{part}.build'
        expected_properties = {f'{prefix}.version.incremental': build_number,
                               f'{prefix}.date.utc': build_epoch}
        if build_variant is not None:
            expected_properties[f'{prefix}.type'] = build_variant
            if part == 'system':
                expected_properties['ro.build.type'] = build_variant
        fingerprint_key = f'{prefix}.fingerprint'
        properties = {key: [] for key in (*expected_properties, fingerprint_key)}
        try:
            if path.resolve() != work.resolve() / relative or not path.is_file():
                raise ValueError('missing or linked canonical build.prop')
            for line in path.read_text(encoding='utf-8').splitlines():
                key, _, value = line.partition('=')
                if key.strip() in properties:
                    properties[key.strip()].append(value)
        except (OSError, ValueError):
            errors.append(f'Missing or invalid canonical build properties: {relative}')
            continue
        for key, expected in expected_properties.items():
            if properties[key] != [expected]:
                errors.append(f'{relative}: {key} differs from expected {expected} or is missing or repeated')
        fingerprints = properties[fingerprint_key]
        if len(fingerprints) != 1 or not expected_fingerprint.fullmatch(fingerprints[0]):
            identity = build_number if build_variant is None else f'{build_number} ({build_variant})'
            errors.append(f'{relative}: {fingerprint_key} does not identify build {identity} exactly once')
    return errors


def inspect_trees(work,policy):
    errors=[];found={name:[] for name in REQUIRED}
    for part in PARTS:
        tree=work/part
        if not tree.is_dir():errors.append('Missing extracted tree: '+part);continue
        for path in tree.rglob('*'):
            # Do not follow filesystem symlinks outside the extracted partition.
            if path.is_symlink():continue
            name=path.name
            if name in {'adb_keys','default_adb_keys','adbkey','adbkey.pub'}:
                errors.append('Pre-authorized debug trust: '+str(path.relative_to(work)))
            if not path.is_file():continue
            if name in FORBIDDEN:errors.append(FORBIDDEN[name]+': '+str(path.relative_to(work)))
            if name in found:found[name].append(path)
    for name,paths in found.items():
        if not paths:errors.append('Missing required package: '+name)
        elif len(paths)!=1:errors.append('Duplicate required package: '+name)
    for path in found['Jarvis2LtvLauncher.apk']:
        if sha(path)!=policy['launcher_sha256']:errors.append('Pinned launcher checksum mismatch')
    allowlist=work/'system_ext/etc/permissions/privapp-permissions-jarvis2-remote.xml'
    try:
        if allowlist.is_symlink():raise ValueError('symlink')
        xml=ET.parse(allowlist).getroot()
        grants={p.get('name') for entry in xml.findall('privapp-permissions')
                if entry.get('package')=='app.jarvis2.remote' for p in entry.findall('permission')}
        required={'android.permission.BLUETOOTH_PRIVILEGED',
                  'android.permission.MODIFY_AUDIO_ROUTING','android.permission.MEDIA_CONTENT_CONTROL'}
        if xml.tag!='permissions' or not required<=grants:raise ValueError('missing grants')
    except (OSError,ET.ParseError,ValueError):
        errors.append('Missing or invalid remote privilege allowlist XML')
    if 'expected_build_number' in policy:
        errors.extend(inspect_build_identity(work, policy['expected_build_number'],
                                             policy['expected_build_epoch'], policy.get('expected_build_variant')))
    return errors

def inspect_images(images,work,fsck,*,target_files=None,target_files_sha256=None,
                   expected_build_number=None,expected_build_epoch=None,expected_build_variant=None,
                   check_release_features=False, expected_system_ota_cert_sha256=None):
    images=images.resolve();work=work.resolve()
    if any(work==base or base in work.parents for base in (images,ROOT.resolve())):
        raise ValueError('Extraction output must be outside input directories')
    if work.exists():raise ValueError('Extraction output must be fresh')
    if (target_files is None) != (target_files_sha256 is None):
        raise ValueError('Both signed target-files archive and its SHA-256 pin are required')
    if check_release_features and target_files is None:
        raise ValueError('Release feature review requires a pinned signed target-files archive')
    if (expected_system_ota_cert_sha256 is not None and
            not re.fullmatch(r'[0-9a-f]{64}', expected_system_ota_cert_sha256)):
        raise ValueError('Expected a lowercase SHA-256 for the system OTA certificate')
    if (expected_build_number is None) != (expected_build_epoch is None):
        raise ValueError('Both the expected build number and UTC epoch are required')
    if expected_build_variant is not None:
        if expected_build_number is None:
            raise ValueError('A build variant pin requires the expected build number and UTC epoch')
        if expected_build_variant not in ('user', 'userdebug', 'eng'):
            raise ValueError('Invalid expected build variant')
    if expected_build_number is not None and (
        not re.fullmatch(r'[A-Za-z0-9._-]+', expected_build_number)
        or not re.fullmatch(r'[1-9][0-9]*', expected_build_epoch)
    ):
        raise ValueError('Invalid expected build number or UTC epoch')
    files={}
    for part in PARTS:
        image=images/(part+'.img')
        if not image.is_file():raise FileNotFoundError(image.name)
        files[image.name]={'sha256':sha(image),'bytes':image.stat().st_size}
    binding = None
    if target_files is not None:
        binding = verify_archive_filesystems(images, target_files, target_files_sha256)
    manifest=json.loads((ROOT/'manifests/launcher-inputs.json').read_text())
    expected=next(a['sha256'] for a in manifest['artifacts'] if a['name']=='LTvLauncher.apk')
    work.mkdir(parents=True)
    for part in PARTS:
        image=images/(part+'.img')
        with (work/(part+'-fsck.log')).open('w') as log:
            subprocess.run([str(fsck),'--no-preserve','--extract='+str(work/part),str(image)],
                           stdout=log,stderr=subprocess.STDOUT,check=True)
    for name, record in files.items():
        image=images/name
        if image.stat().st_size!=record['bytes'] or sha(image)!=record['sha256']:
            raise ValueError('Input image changed during inspection: '+name)
    features = verify_release_features(work, target_files) if check_release_features else None
    packages = verify_installed_packages(work, target_files) if check_release_features else None
    ota_trust = (verify_system_ota_trust(work, expected_system_ota_cert_sha256, target_files=target_files)
                 if expected_system_ota_cert_sha256 is not None else None)
    if binding is not None and sha(target_files) != target_files_sha256:
        raise ValueError('Signed target-files archive changed during image inspection')
    policy = {'launcher_sha256': expected}
    if expected_build_number is not None:
        policy.update(expected_build_number=expected_build_number, expected_build_epoch=expected_build_epoch)
    if expected_build_variant is not None:
        policy['expected_build_variant'] = expected_build_variant
    errors=inspect_trees(work,policy)
    report={'format':1,'unofficial':True,'image_files':files,'errors':errors,
            'scope':'EROFS integrity, required/forbidden package filenames, launcher payload hash, debug trust filenames, remote privilege allowlist XML',
            'avb_chain_verified':False,'boot_tested':False,'complete_privacy_audit':False,'flashed':False}
    if binding is not None:
        report['signed_target_files_filesystem_binding'] = binding
    if features is not None:
        report['matching_feature_members'] = features
        report['installed_release_packages'] = packages
    if ota_trust is not None:
        report['system_ota_trust'] = ota_trust
    if expected_build_number is not None:
        report['expected_userspace_build'] = {'number': expected_build_number, 'epoch_utc': expected_build_epoch,
                                              'partitions_checked': list(PARTS)}
    if expected_build_variant is not None:
        report['expected_userspace_build']['variant'] = expected_build_variant
    (work/'image-content-report.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))
    if errors:raise SystemExit(1)
    print('Scoped extracted-image checks passed; complete privacy, AVB and hardware validation remain required.')
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('images',type=Path);p.add_argument('output',type=Path);p.add_argument('fsck_erofs',type=Path)
    p.add_argument('--signed-target-files',type=Path)
    p.add_argument('--signed-target-files-sha256')
    p.add_argument('--verify-release-features', action='store_true',
                   help='Compare tracked files and every installed APK/APEX with the pinned signed archive')
    p.add_argument('--expected-system-ota-cert-sha256',
                   help='Verify the pinned public X.509 fingerprint in userspace OTA trust')
    p.add_argument('--expected-build-number')
    p.add_argument('--expected-build-epoch')
    p.add_argument('--expected-build-variant', choices=('user', 'userdebug', 'eng'))
    a=p.parse_args()
    inspect_images(a.images,a.output,a.fsck_erofs.resolve(),target_files=a.signed_target_files,
                   target_files_sha256=a.signed_target_files_sha256,
                   expected_build_number=a.expected_build_number,expected_build_epoch=a.expected_build_epoch,
                   expected_build_variant=a.expected_build_variant,
                   check_release_features=a.verify_release_features,
                   expected_system_ota_cert_sha256=a.expected_system_ota_cert_sha256)
