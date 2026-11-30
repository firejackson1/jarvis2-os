# SPDX-License-Identifier: Apache-2.0
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest


TOOL = Path(__file__).resolve().parents[1] / 'tools/verify-native-signing-handoff.py'
PARTITIONS = ('system', 'system_ext', 'product')


class NativeSigningHandoffTests(unittest.TestCase):
    def setUp(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.arguments = {}
        files = {}
        for name in ('native-target-files', 'prepared-target-files', 'host-signer'):
            path = self.root / name
            data = name.encode()
            path.write_bytes(data)
            self.arguments[name] = path
            files[name] = {'bytes': len(data), 'sha256': hashlib.sha256(data).hexdigest()}
        native = files['native-target-files']
        prepared = files['prepared-target-files']
        self.reports = {
            'build-review': {'format': 1, 'archive_sha256': native['sha256'],
                             'archive_bytes': native['bytes'], 'archive_integrity_validated': True,
                             'signed': False, 'properties': {p: {f'ro.{p}.build.type': 'user'} for p in PARTITIONS}},
            'preparation-review': {'format': 1, 'native_variant': 'user',
                                   'native_target_files': native, 'prepared_target_files': prepared,
                                   'signing_performed': False, 'device_contacted': False,
                                   'generated_entries_omitted': 7,
                                   'preparation': {'image_regeneration_required': True,
                                                   'package_bytes_changed': False, 'signed': False}},
            'image-review': {'native_archive_sha256': native['sha256'], 'variant': 'user',
                             'signing_performed': False, 'device_contacted': False,
                             'image_inspection': {'errors': [], 'image_files': {
                                 p + '.img': {'bytes': 4096, 'sha256': '1' * 64} for p in PARTITIONS}}},
            'fit-review': {'format': 1, 'variant': 'user', 'input_archive': native,
                           'all_fit_supported_budgets': True, 'signed_images_checked': False,
                           'device_contacted': False, 'image_readback_sha256': None,
                           'checked_images': {p: {'generated_image': {'bytes': 4096, 'sha256': '1' * 64},
                                                  'fits_supported_budget': True} for p in PARTITIONS}},
            'policy-review': {'format': 1, 'mode': 'production',
                              'prepared_archive': prepared, 'native_input_archive': native,
                              'init_mode_binary_matches': True, 'permissive_domains': 0,
                              'release_signing_performed': False, 'final_signed_images_verified': False,
                              'device_contacted': False},
            'public-signer-review': {'format': 1, 'mode': 'production',
                                     'prepared_target_files': prepared,
                                     'host_signer_binary': files['host-signer'],
                                     'canonical_single_system_certificate_verified': True,
                                     'package_signatures_generated': False,
                                     'private_keys_accessed': False, 'device_contacted': False},
        }
        self.output = self.root / 'handoff.json'

    def invoke(self, *, bind_image=True):
        if bind_image:
            self.reports['fit-review']['image_readback_sha256'] = hashlib.sha256(
                json.dumps(self.reports['image-review']).encode()).hexdigest()
        for name, review in self.reports.items():
            path = self.root / (name + '.json')
            path.write_text(json.dumps(review))
            self.arguments[name] = path
        args = [value for name, path in self.arguments.items() for value in ('--' + name, str(path))]
        return subprocess.run([sys.executable, TOOL, *args, '--output', self.output],
                              capture_output=True, text=True)

    def test_binds_exact_archives_signer_and_all_reviews(self):
        result = self.invoke()
        self.assertEqual(result.returncode, 0, result.stderr)
        receipt = json.loads(self.output.read_bytes())
        self.assertEqual(set(receipt['reviews']), set(self.reports))
        self.assertEqual(receipt['prepared_target_files'], self.reports['policy-review']['prepared_archive'])
        self.assertEqual(receipt['native_target_files'], self.reports['fit-review']['input_archive'])
        self.assertEqual(receipt['host_signer_binary'], self.reports['public-signer-review']['host_signer_binary'])
        self.assertIs(receipt['release_signing_performed'], False)
        self.assertIs(receipt['device_contacted'], False)

    def test_refuses_old_image_review_binding_or_mixed_archive(self):
        invalid = self.invoke(bind_image=False)
        self.assertIn('fit', invalid.stderr)
        self.assertNotEqual(invalid.returncode, 0)
        self.assertFalse(self.output.exists())
        self.reports['policy-review']['prepared_archive'] = {'bytes': 21, 'sha256': '2' * 64}
        invalid = self.invoke()
        self.assertIn('policy', invalid.stderr)
        self.assertNotEqual(invalid.returncode, 0)
        self.assertFalse(self.output.exists())

    def test_refuses_rehearsal_or_changed_signer_bytes(self):
        self.reports['public-signer-review']['mode'] = 'fixture'
        invalid = self.invoke()
        self.assertIn('signer', invalid.stderr)
        self.assertNotEqual(invalid.returncode, 0)
        self.assertFalse(self.output.exists())
        self.reports['public-signer-review']['mode'] = 'production'
        self.arguments['host-signer'].write_bytes(b'host-signeR')
        invalid = self.invoke()
        self.assertIn('signer', invalid.stderr)
        self.assertNotEqual(invalid.returncode, 0)
        self.assertFalse(self.output.exists())


if __name__ == '__main__':
    unittest.main()
