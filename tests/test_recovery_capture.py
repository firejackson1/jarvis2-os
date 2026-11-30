# SPDX-License-Identifier: Apache-2.0
import copy
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import test_candidate_install as fixtures
import test_recovery_inspection as inspection_fixtures


ROOT = Path(__file__).resolve().parents[1]


class CaptureFixture(inspection_fixtures.RecoveryFixture):
    truncate_payload = False
    change_on_readback = False
    range_reads = 0
    overlap_physical = False

    def run(self, *args, binary=False):
        if args[0] == 'exec-out' and 'iflag=skip_bytes,count_bytes' in args:
            self.commands.append(args)
            options = dict(arg.split('=', 1) for arg in args[2:])
            self.range_reads += 1
            self.assert_read_only(options)
            start = int(options['skip'])
            end = start + int(options['count'])
            data = self.data(options['if'])[start:end]
            if self.truncate_payload:
                return data[:-1]
            allocated = sum(bool(extents) for extents in self.views[0]['layout']['partitions'].values())
            if self.change_on_readback and self.range_reads > allocated + 4:
                return b'!' + data[1:]
            return data
        if self.overlap_physical and args[0] == 'shell' and args[1].endswith('/start'):
            return '2048\n'
        return super().run(*args, binary=binary)

    @staticmethod
    def assert_read_only(options):
        if set(options) != {'if', 'iflag', 'bs', 'skip', 'count', 'status'}:
            raise AssertionError('Unexpected block capture operation')


class RecoveryCaptureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        spec = importlib.util.spec_from_file_location(
            'recovery_capture', ROOT / 'tools/capture-recovery.py')
        cls.tool = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.tool)

    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name)
        _, original, self.views = fixtures.InstallerTests().fixture(self.root)
        device = self.root / 'fixture'
        device.mkdir()
        self.adb = CaptureFixture(device, original.capture, self.views)
        self.adb_path = self.root / 'adb'
        self.lpdump = self.root / 'lpdump'
        self.output = self.root / 'capture'
        for path in (self.adb_path, self.lpdump):
            path.write_bytes(path.name.encode())

    def capture(self, slot='a', dmctl_pin='d' * 64, **options):
        return self.tool.capture(
            self.adb.serial, slot, self.adb_path, self.tool.WRITER.digest(self.adb_path),
            self.lpdump, self.tool.WRITER.digest(self.lpdump),
            self.adb.capture['dmctl']['path'], dmctl_pin, self.output,
            transport=self.adb, view_loader=lambda *args: copy.deepcopy(self.views), **options,
        )

    def test_seven_restore_files_match_current_partitions_and_writer_contract(self):
        receipt = self.capture()
        self.assertFalse(receipt['installation_authorized'])
        capture = json.loads((self.output / 'capture.json').read_text())
        self.assertEqual(receipt['capture_sha256'], self.tool.WRITER.digest(self.output / 'capture.json'))
        self.assertEqual(set(self.tool.WRITER.REQUIRED_PHYSICAL), set(capture['physical']))
        self.assertEqual(self.adb.capture['logical_sha256'], capture['logical_sha256'])
        self.assertEqual(7, len(capture['old_files']))
        self.tool.WRITER.image_files(self.output / 'old-images', capture['old_files'])
        for name in ('system', 'system_ext', 'product'):
            self.assertEqual(fixtures.payload('logical:' + name + '_a'),
                             (self.output / 'old-images' / (name + '.img')).read_bytes())
        self.assertTrue(all(p.stat().st_mode & 0o777 == 0o600
                            for p in self.output.rglob('*') if p.is_file()))
        self.assertFalse(self.adb.writes or self.adb.maps)
        self.assertFalse(any(cmd[0] == 'push' for cmd in self.adb.commands))

    def test_vendor_backup_adds_one_file_without_extra_device_reads(self):
        self.capture()
        standard_reads = self.adb.range_reads
        self.adb.range_reads = 0
        self.output = self.root / 'capture-with-vendor'

        receipt = self.capture(include_vendor=True)

        self.assertEqual(standard_reads, self.adb.range_reads)
        self.assertEqual(8, receipt['restore_files'])
        self.assertFalse(receipt['installation_authorized'])
        capture = json.loads((self.output / 'capture.json').read_text())
        saved = self.output / 'old-images'
        vendor = saved / 'vendor.img'
        self.assertEqual(fixtures.payload('logical:vendor_a'), vendor.read_bytes())
        self.assertEqual({'bytes': vendor.stat().st_size, 'sha256': capture['logical_sha256']['vendor_a']},
                         capture['old_files']['vendor.img'])
        self.assertEqual(set(capture['old_files']), {path.name for path in saved.iterdir()})
        with self.assertRaises(ValueError):
            self.tool.WRITER.image_files(saved, capture['old_files'])
        self.assertFalse(self.adb.writes or self.adb.maps)

    def test_saved_fit_requires_hashes_for_every_allocated_other_slot_partition(self):
        self.capture(include_vendor=True)
        capture_path = self.output / 'capture.json'
        capture = json.loads(capture_path.read_text())
        spec = importlib.util.spec_from_file_location(
            'lcars_capture_fit', ROOT / 'tools/prepare-lcars-install.py')
        preflight = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(preflight)
        candidate = {
            ('transition-images/' if name in ('init_boot.img', 'vendor_boot.img') else 'images/') + name: info
            for name, info in capture['old_files'].items()
        }
        profile = {'references': {}}
        original_load = preflight.load_tool

        def load_tool(name, path):
            writer = original_load(name, path)
            if name == 'lcars_restore_checks':
                writer.PLAN.load_views = lambda *args: copy.deepcopy(self.views)
            return writer

        def review(data):
            capture_path.write_text(json.dumps(data))
            return preflight.verify_saved_fit(
                candidate, profile, slot='a', inputs=self.output,
                capture_sha256=self.tool.WRITER.digest(capture_path), lpdump=self.lpdump,
                lpdump_sha256=self.tool.WRITER.digest(self.lpdump),
            )

        with patch.object(preflight, 'load_tool', side_effect=load_tool):
            self.assertTrue(review(capture)['other_slot_foundation_allocated'])
            self.assertIn('vendor_b', capture['logical_sha256'])
            missing = copy.deepcopy(capture)
            del missing['logical_sha256']['vendor_b']
            with self.assertRaisesRegex(ValueError, 'every allocated logical partition'):
                review(missing)
            invalid = copy.deepcopy(capture)
            invalid['logical_sha256']['vendor_b'] = 'bad'
            with self.assertRaisesRegex(ValueError, 'SHA256 pin'):
                review(invalid)

    def test_vendor_backup_refuses_slot_b_before_device_access(self):
        with self.assertRaisesRegex(ValueError, 'slot A'):
            self.capture(slot='b', include_vendor=True)
        self.assertFalse(self.adb.commands)
        self.assertFalse(self.output.exists())

    def verify_backup(self, capture_sha256, slot='a'):
        return subprocess.run(
            [sys.executable, str(ROOT / 'tools/capture-recovery.py'), 'verify',
             '--backup', str(self.output), '--capture-sha256', capture_sha256, '--slot', slot],
            capture_output=True, text=True,
        )

    def test_verify_saved_backup_without_device_or_candidate(self):
        receipt = self.capture()
        result = self.verify_backup(receipt['capture_sha256'])
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertEqual({'target_slot': 'a', 'restore_files_verified': 7,
                          'super_prefix_verified': True}, json.loads(result.stdout))

        self.output = self.root / 'capture-with-vendor'
        receipt = self.capture(include_vendor=True)
        result = self.verify_backup(receipt['capture_sha256'])
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertEqual(8, json.loads(result.stdout)['restore_files_verified'])

    def test_verify_saved_backup_supports_legacy_five_image_capture(self):
        self.capture()
        capture_path = self.output / 'capture.json'
        data = json.loads(capture_path.read_text())
        for name in ('init_boot.img', 'vendor_boot.img'):
            (self.output / 'old-images' / name).unlink()
            del data['old_files'][name]
        capture_path.write_text(json.dumps(data))

        result = self.verify_backup(self.tool.WRITER.digest(capture_path))
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertEqual(5, json.loads(result.stdout)['restore_files_verified'])

    def test_verify_saved_backup_refuses_wrong_slot_pin_or_changed_bytes(self):
        receipt = self.capture()
        capture_sha256 = receipt['capture_sha256']
        for pin, slot in (('0' * 64, 'a'), (capture_sha256, 'b')):
            result = self.verify_backup(pin, slot)
            self.assertEqual(1, result.returncode, result.stderr)
            self.assertEqual('', result.stdout)

        for path in (self.output / 'super-prefix.img', self.output / 'old-images/product.img'):
            original = path.read_bytes()
            path.write_bytes(bytes([original[0] ^ 1]) + original[1:])
            result = self.verify_backup(capture_sha256)
            self.assertEqual(1, result.returncode, result.stderr)
            self.assertEqual('', result.stdout)
            path.write_bytes(original)

        product = self.output / 'old-images/product.img'
        outside = self.root / 'product.img'
        product.rename(outside)
        product.symlink_to(outside)
        result = self.verify_backup(capture_sha256)
        self.assertEqual(1, result.returncode, result.stderr)
        self.assertIn('Unsafe local file path', result.stderr)

    def test_snapshot_or_device_geometry_failure_prevents_partition_payload_reads(self):
        self.adb.snapshot = True
        with self.assertRaisesRegex(ValueError, 'snapshot'):
            self.capture()
        self.adb.snapshot = False
        self.adb.overlap_physical = True
        with self.assertRaisesRegex(ValueError, 'overlap'):
            self.capture()
        self.assertEqual(0, self.adb.range_reads)
        self.assertFalse(self.output.exists())

    def test_truncated_and_changed_full_payload_leave_no_result(self):
        self.adb.truncate_payload = True
        with self.assertRaisesRegex(ValueError, 'Short'):
            self.capture()
        self.adb.truncate_payload = False
        self.adb.range_reads = 0
        self.adb.change_on_readback = True
        with self.assertRaisesRegex(ValueError, 'changed'):
            self.capture()
        self.assertFalse(self.output.exists())

    def test_extent_order_is_logical_order_even_when_physical_offsets_reverse(self):
        name = 'product_a'
        extent = self.views[0]['layout']['partitions'][name][0]
        head = {**extent, 'target_data': 4000}
        tail = {**extent, 'logical_sector': 8}
        for view in self.views:
            view['layout']['partitions'][name] = [head, tail]
            view['sizes'][name] = 8192
        super_path = self.adb.capture['super']['path']
        with self.adb.devices[super_path].open('r+b') as stream:
            stream.seek(extent['target_data'] * 512)
            stream.write(b'b' * 4096)
            stream.seek(head['target_data'] * 512)
            stream.write(b'a' * 4096)
        self.capture()
        self.assertEqual(b'a' * 4096 + b'b' * 4096,
                         (self.output / 'old-images/product.img').read_bytes())

    def test_dmctl_mismatch_prevents_payload_reads(self):
        with self.assertRaisesRegex(ValueError, 'dmctl'):
            self.capture(dmctl_pin='e' * 64)
        self.assertEqual(0, self.adb.range_reads)
        self.assertFalse(self.output.exists())
