import hashlib,importlib.util,io,json,struct,subprocess,tempfile,unittest,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('image_contents',ROOT/'tools/inspect-image-contents.py')
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
class ImageContentsTests(unittest.TestCase):
 def fixture(self,root):
  required=[
   ('system','system/apex/com.android.btservices.apex'),
   ('system_ext','priv-app/Jarvis2RemoteSettings/Jarvis2RemoteSettings.apk'),
   ('system_ext','app/Jarvis2TvControlsOverlay/Jarvis2TvControlsOverlay.apk'),
   ('system_ext','priv-app/TvSettingsTwoPanel/TvSettingsTwoPanel.apk'),
   ('product','app/Jarvis2LtvLauncher/Jarvis2LtvLauncher.apk')]
  for part,path in required:
   p=root/part/path;p.parent.mkdir(parents=True);p.write_bytes(b'fixture apk')
  allowlist=root/'system_ext/etc/permissions/privapp-permissions-jarvis2-remote.xml'
  allowlist.parent.mkdir(parents=True)
  allowlist.write_text('<permissions><privapp-permissions package="app.jarvis2.remote"><permission name="android.permission.BLUETOOTH_PRIVILEGED"/><permission name="android.permission.MODIFY_AUDIO_ROUTING"/><permission name="android.permission.MEDIA_CONTENT_CONTROL"/></privapp-permissions></permissions>')
  return required
 def test_extensionless_allowlist_is_not_a_loadable_permission_file(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);self.fixture(root)
   xml=root/'system_ext/etc/permissions/privapp-permissions-jarvis2-remote.xml'
   xml.rename(xml.with_name('jarvis2_remote_privapp_permissions'))
   errors=module.inspect_trees(root,{'launcher_sha256':hashlib.sha256(b'fixture apk').hexdigest()})
   self.assertTrue(any('remote privilege allowlist' in e for e in errors))
 def test_allowlist_must_grant_remote_routing_permission(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);self.fixture(root)
   xml=root/'system_ext/etc/permissions/privapp-permissions-jarvis2-remote.xml'
   xml.write_text('<permissions><privapp-permissions package="another.app"><permission name="android.permission.MODIFY_AUDIO_ROUTING"/></privapp-permissions></permissions>')
   errors=module.inspect_trees(root,{'launcher_sha256':hashlib.sha256(b'fixture apk').hexdigest()})
   self.assertTrue(any('remote privilege allowlist' in e for e in errors))
 def test_missing_required_apps_rejected(self):
  with tempfile.TemporaryDirectory() as d:
   errors=module.inspect_trees(Path(d),{'launcher_sha256':hashlib.sha256(b'fixture apk').hexdigest()})
   self.assertTrue(any('Missing required package' in e for e in errors))
 def test_actual_tree_debug_trust_and_phone_packages_rejected(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);self.fixture(root)
   key=root/'system/system/etc/security/adb_keys';key.parent.mkdir(parents=True);key.write_text('public trust fixture')
   phone=root/'system_ext/priv-app/Settings/Settings.apk';phone.parent.mkdir(parents=True);phone.write_bytes(b'fixture')
   errors=module.inspect_trees(root,{'launcher_sha256':hashlib.sha256(b'fixture apk').hexdigest()})
   self.assertTrue(any('debug trust' in e for e in errors));self.assertTrue(any('handset' in e for e in errors))
 def test_launcher_payload_must_match_verified_upstream(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);self.fixture(root)
   errors=module.inspect_trees(root,{'launcher_sha256':'0'*64})
   self.assertTrue(any('launcher checksum' in e for e in errors))
 def test_complete_fixture_passes_only_scoped_content_checks(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);self.fixture(root)
   self.assertEqual([],module.inspect_trees(root,{'launcher_sha256':hashlib.sha256(b'fixture apk').hexdigest()}))

 def test_official_updater_is_forbidden_in_release_image(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);self.fixture(root)
   path=root/'system_ext/priv-app/Updater/Updater.apk'
   path.parent.mkdir(parents=True);path.write_bytes(b'updater fixture')
   errors=module.inspect_trees(root,{'launcher_sha256':hashlib.sha256(b'fixture apk').hexdigest()})
   self.assertTrue(any('official OTA client' in error for error in errors))

 def test_expected_release_identity_checks_every_partition(self):
  with tempfile.TemporaryDirectory() as directory:
   root = Path(directory)
   self.fixture(root)
   policy = {'launcher_sha256': hashlib.sha256(b'fixture apk').hexdigest(),
             'expected_build_number': 'jarvis2.current', 'expected_build_epoch': '1795575971'}
   paths = {'system': root/'system/system/build.prop',
            'system_ext': root/'system_ext/etc/build.prop',
            'product': root/'product/etc/build.prop'}
   for part, path in paths.items():
    path.parent.mkdir(parents=True, exist_ok=True)
    prefix = f'ro.{part}.build'
    path.write_text(f'{prefix}.version.incremental=jarvis2.current\n'
                    f'{prefix}.date.utc=1795575971\n'
                    f'{prefix}.fingerprint=onn/lineage_jarvis2/jarvis2:14/AP2A.240905.003/'
                    'jarvis2.current:userdebug/release-keys\n')
   self.assertEqual([], module.inspect_trees(root, policy))

   for part in ('system_ext', 'product'):
    path = paths[part]
    path.write_text(path.read_text().replace('jarvis2.current', 'jarvis2.old')
                                    .replace('1795575971', '1795517392'))
   errors = module.inspect_trees(root, policy)
   for part in ('system_ext', 'product'):
    self.assertTrue(any(f'ro.{part}.build.version.incremental' in error for error in errors), errors)
    self.assertTrue(any(f'ro.{part}.build.date.utc' in error for error in errors), errors)
    self.assertTrue(any(f'ro.{part}.build.fingerprint' in error for error in errors), errors)

   system = paths['system']
   system.write_text(system.read_text() + 'ro.system.build.date.utc=1795575971\n')
   self.assertTrue(any('ro.system.build.date.utc' in error for error in module.inspect_trees(root, policy)))

 def test_explicit_user_variant_rejects_mixed_partition_identity(self):
  with tempfile.TemporaryDirectory() as directory:
   root = Path(directory)
   self.fixture(root)
   policy = {'launcher_sha256': hashlib.sha256(b'fixture apk').hexdigest(),
             'expected_build_number': 'jarvis2.current', 'expected_build_epoch': '1795575971',
             'expected_build_variant': 'user'}
   paths = {'system': root/'system/system/build.prop',
            'system_ext': root/'system_ext/etc/build.prop',
            'product': root/'product/etc/build.prop'}
   for part, path in paths.items():
    path.parent.mkdir(parents=True, exist_ok=True)
    prefix = f'ro.{part}.build'
    path.write_text(f'{prefix}.version.incremental=jarvis2.current\n'
                    f'{prefix}.date.utc=1795575971\n'
                    f'{prefix}.type=user\n'
                    f'{prefix}.fingerprint=onn/lineage_jarvis2/jarvis2:14/AP2A.240905.003/'
                    'jarvis2.current:user/release-keys\n'
                    + ('ro.build.type=user\n' if part == 'system' else ''))
   self.assertEqual([], module.inspect_trees(root, policy))
   product, system_ext, system = paths['product'], paths['system_ext'], paths['system']
   product.write_text(product.read_text().replace('ro.product.build.type=user', 'ro.product.build.type=userdebug'))
   system_ext.write_text(system_ext.read_text().replace(':user/', ':userdebug/'))
   system.write_text(system.read_text() + 'ro.build.type=user\n')
   errors = module.inspect_trees(root, policy)
   for key in ('ro.product.build.type', 'ro.system_ext.build.fingerprint', 'ro.build.type'):
    self.assertTrue(any(key in error for error in errors), errors)

 def test_variant_pin_requires_complete_build_identity_before_extraction(self):
  with tempfile.TemporaryDirectory() as directory:
   root = Path(directory)
   output = root/'fresh'
   with self.assertRaisesRegex(ValueError, 'variant.*requires'):
    module.inspect_images(root/'images', output, Path('/unused'), expected_build_variant='user')
   self.assertFalse(output.exists())

 def test_release_features_match_exact_archive_tree_bytes(self):
  with tempfile.TemporaryDirectory() as temporary:
   work = Path(temporary)
   target = work / 'archive.zip'
   manifest = json.loads((ROOT / 'manifests/current-cb9334-inclusion.json').read_text())
   paths = manifest['matching_feature_members']
   expected = {}
   with zipfile.ZipFile(target, 'w') as archive:
    for name in paths:
     partition, relative = name.split('/', 1)
     prefix = 'system/system' if partition == 'SYSTEM' else partition.lower()
     output = work / prefix / relative
     output.parent.mkdir(parents=True, exist_ok=True)
     data = name.encode()
     output.write_bytes(data)
     archive.writestr(name, data)
     expected[name] = {'bytes': len(data), 'sha256': hashlib.sha256(data).hexdigest()}

   self.assertEqual(21, len(paths))
   self.assertEqual(expected, module.verify_release_features(work, target))
   overlay = work / 'system_ext/overlay/Jarvis2TvControlsOverlay.apk'
   original = overlay.read_bytes()
   overlay.write_bytes(b'altered' + original[7:])
   with self.assertRaisesRegex(ValueError, 'Jarvis2TvControlsOverlay.apk'):
    module.verify_release_features(work, target)
   outside = work / 'external.apk'
   outside.write_bytes(original)
   overlay.unlink()
   overlay.symlink_to(outside)
   with self.assertRaisesRegex(ValueError, 'Jarvis2TvControlsOverlay.apk'):
    module.verify_release_features(work, target)

 def test_installed_package_readback_checks_complete_inventory_and_bytes(self):
  with tempfile.TemporaryDirectory() as temporary:
   work = Path(temporary)
   target = work / 'target-files.zip'
   packages = {
    'SYSTEM/app/Home/Home.apk': work / 'system/system/app/Home/Home.apk',
    'SYSTEM_EXT/apex/com.example.apex': work / 'system_ext/apex/com.example.apex',
    'PRODUCT/apex/com.example.compressed.capex': work / 'product/apex/com.example.compressed.capex',
   }
   data = b'expected signed package'
   with zipfile.ZipFile(target, 'w') as archive:
    for name, path in packages.items():
     path.parent.mkdir(parents=True, exist_ok=True)
     path.write_bytes(data)
     archive.writestr(name, data)
   identity = {'bytes': len(data), 'sha256': hashlib.sha256(data).hexdigest()}
   self.assertEqual(dict.fromkeys(packages, identity), module.verify_installed_packages(work, target))

   path = packages['SYSTEM_EXT/apex/com.example.apex']
   path.write_bytes(b'X' + data[1:])
   with self.assertRaisesRegex(ValueError, 'com.example.apex'):
    module.verify_installed_packages(work, target)
   path.unlink()
   with self.assertRaisesRegex(ValueError, 'Missing installed package.*com.example.apex'):
    module.verify_installed_packages(work, target)

   path.write_bytes(data)
   extra = work / 'system/Unlisted.apk'
   extra.write_bytes(data)
   with self.assertRaisesRegex(ValueError, 'Unexpected installed package.*Unlisted.apk'):
    module.verify_installed_packages(work, target)
   extra.unlink()

   path.unlink()
   outside = work / 'external.apex'
   outside.write_bytes(data)
   path.symlink_to(outside)
   with self.assertRaisesRegex(ValueError, 'com.example.apex'):
    module.verify_installed_packages(work, target)

 def test_system_ota_trust_matches_pinned_public_certificate_and_archive(self):
  with tempfile.TemporaryDirectory() as directory:
   work = Path(directory)
   cert = work / 'cert.pem'
   subprocess.run(['openssl', 'req', '-x509', '-newkey', 'ec', '-pkeyopt',
                   'ec_paramgen_curve:P-256', '-nodes', '-subj', '/CN=Jarvis2 test fixture',
                   '-keyout', '/dev/null', '-out', cert], check=True, capture_output=True)
   pem = cert.read_bytes()
   der = subprocess.check_output(['openssl', 'x509', '-in', cert, '-outform', 'DER'])
   expected = hashlib.sha256(der).hexdigest()
   trust = work / 'system/system/etc/security/otacerts.zip'
   trust.parent.mkdir(parents=True)
   inner_member = 'releasekey.x509.pem'
   outer_member = 'SYSTEM/etc/security/otacerts.zip'
   archive = work / 'signed.zip'

   def pack(path, members):
    with zipfile.ZipFile(path, 'w') as zipped:
     for name, data in members.items():
      zipped.writestr(name, data)

   pack(trust, {inner_member: pem})
   pack(archive, {outer_member: trust.read_bytes()})
   result = module.verify_system_ota_trust(work, expected, target_files=archive)
   self.assertEqual(expected, result['certificate_sha256'])
   self.assertEqual(outer_member, result['signed_archive_member'])
   with self.assertRaisesRegex(ValueError, 'Expected system OTA certificate'):
    module.verify_system_ota_trust(work, '0' * 64, target_files=archive)

   mismatched_archive = io.BytesIO()
   pack(mismatched_archive, {inner_member: pem, 'other.x509.pem': pem})
   pack(archive, {outer_member: mismatched_archive.getvalue()})
   with self.assertRaisesRegex(ValueError, 'differs from the signed archive'):
    module.verify_system_ota_trust(work, expected, target_files=archive)
   for members in [
    {'/builder/private/releasekey.x509.pem': pem},
    {inner_member: pem, 'other.x509.pem': pem},
    {inner_member: pem + pem},
   ]:
    pack(trust, members)
    with self.assertRaises(ValueError):
     module.verify_system_ota_trust(work, expected)
   pack(trust, {inner_member: pem})
   another = work / 'product/otacerts.zip'
   another.parent.mkdir()
   another.write_bytes(trust.read_bytes())
   with self.assertRaisesRegex(ValueError, 'exactly one system OTA'):
    module.verify_system_ota_trust(work, expected)

 def test_release_feature_review_requires_authenticated_archive_before_extraction(self):
  with tempfile.TemporaryDirectory() as directory:
   root = Path(directory)
   output = root / 'fresh'
   with self.assertRaisesRegex(ValueError, 'feature review requires a pinned'):
    module.inspect_images(root/'images', output, Path('/unused'), check_release_features=True)
   self.assertFalse(output.exists())

 def test_signed_archive_binding_covers_all_three_complete_filesystems(self):
  with tempfile.TemporaryDirectory() as temporary:
   root = Path(temporary)
   images = root/'images'
   images.mkdir()
   archive = root/'target-files.zip'
   expected = {}
   with zipfile.ZipFile(archive, 'w') as out:
    for partition in ('system', 'system_ext', 'product'):
     payload = bytearray(8192)
     struct.pack_into('<I', payload, 1024, 0xe0f5e1e2)
     payload[1036] = 12
     struct.pack_into('<I', payload, 1060, 2)
     payload[4096:4096+len(partition)] = partition.encode()
     name = partition+'.img'
     (images/name).write_bytes(payload + b'new release AVB footer')
     member = 'IMAGES/'+name
     out.writestr(member, payload + b'original AVB footer')
     expected[name] = {'member': member, 'filesystem_bytes': 8192,
                       'filesystem_sha256': hashlib.sha256(payload).hexdigest()}
   pin = hashlib.sha256(archive.read_bytes()).hexdigest()
   report = module.verify_archive_filesystems(images, archive, pin)
   self.assertEqual(report, {'target_files_sha256': pin, 'filesystems': expected})
   with self.assertRaisesRegex(ValueError, 'archive SHA-256'):
    module.verify_archive_filesystems(images, archive, '0'*64)
   with (images/'product.img').open('r+b') as product:
    product.seek(7000)
    product.write(b'X')
   with self.assertRaisesRegex(ValueError, 'product.img.*filesystem bytes'):
    module.verify_archive_filesystems(images, archive, pin)
