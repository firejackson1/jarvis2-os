# SPDX-License-Identifier: Apache-2.0
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import warnings
import zipfile


TOOL = Path(__file__).resolve().parents[1] / "tools/compare-target-files.py"


class CompareTargetFilesTests(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.reference = Path(work.name) / "reference.zip"
        self.rebuilt = Path(work.name) / "rebuilt.zip"

    def make_zip(self, path, members, *, timestamp=(2026, 11, 24, 0, 0, 0),
                 mode=0o100644, compression=zipfile.ZIP_STORED):
        with zipfile.ZipFile(path, "w") as archive:
            for name, data in members:
                info = zipfile.ZipInfo(name, timestamp)
                info.create_system = 3
                info.external_attr = mode << 16
                archive.writestr(info, data, compress_type=compression)
        return hashlib.sha256(path.read_bytes()).hexdigest()

    def run_tool(self, reference_pin, rebuilt_pin):
        return subprocess.run([
            sys.executable, TOOL, "--reference", self.reference,
            "--reference-sha256", reference_pin, "--rebuilt", self.rebuilt,
            "--rebuilt-sha256", rebuilt_pin,
        ], capture_output=True, text=True)

    def test_exact_archives_are_the_only_success(self):
        members = [("META/misc_info.txt", b"fixed metadata"), ("IMAGES/product.img", b"fixed image")]
        reference_pin = self.make_zip(self.reference, members)
        rebuilt_pin = self.make_zip(self.rebuilt, members)
        result = self.run_tool(reference_pin, rebuilt_pin)
        self.assertEqual(result.returncode, 0, result.stderr)
        report = json.loads(result.stdout)
        self.assertTrue(report["archive_bytes_identical"])
        self.assertTrue(report["uncompressed_payloads_identical"])
        self.assertEqual(report["reference"]["members"], 2)

    def test_orders_timestamps_compression_and_modes_do_not_count_as_payload_changes(self):
        members = [("META/misc_info.txt", b"fixed metadata"), ("IMAGES/product.img", b"fixed image")]
        reference_pin = self.make_zip(self.reference, members)
        rebuilt_pin = self.make_zip(
            self.rebuilt, reversed(members), timestamp=(2026, 11, 25, 0, 0, 0),
            mode=0o100755, compression=zipfile.ZIP_DEFLATED,
        )
        result = self.run_tool(reference_pin, rebuilt_pin)
        self.assertEqual(result.returncode, 2, result.stderr)
        report = json.loads(result.stdout)
        self.assertFalse(report["archive_bytes_identical"])
        self.assertTrue(report["uncompressed_payloads_identical"])
        self.assertFalse(report["zip_order_identical"])
        self.assertEqual(report["changed_attributes"], ["IMAGES/product.img", "META/misc_info.txt"])
        self.assertEqual(report["changed_metadata"], ["IMAGES/product.img", "META/misc_info.txt"])

    def test_equal_length_payload_change_and_added_or_removed_members_are_reported(self):
        reference_pin = self.make_zip(self.reference, [("image", b"AAA"), ("removed", b"old")])
        rebuilt_pin = self.make_zip(self.rebuilt, [("image", b"BBB"), ("added", b"new")])
        result = self.run_tool(reference_pin, rebuilt_pin)
        self.assertEqual(result.returncode, 2, result.stderr)
        report = json.loads(result.stdout)
        self.assertFalse(report["uncompressed_payloads_identical"])
        self.assertEqual(report["changed_payloads"], ["image"])
        self.assertEqual(report["added"], ["added"])
        self.assertEqual(report["removed"], ["removed"])

    def test_wrong_pin_and_duplicate_names_fail_before_reporting(self):
        reference_pin = self.make_zip(self.reference, [("image", b"good")])
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", UserWarning)
            duplicate_pin = self.make_zip(self.rebuilt, [("image", b"good"), ("image", b"bad")])
        for pin, error in (("0" * 64, "SHA-256"), (duplicate_pin, "Duplicate")):
            with self.subTest(error=error):
                result = self.run_tool(reference_pin, pin)
                self.assertEqual(result.returncode, 1)
                self.assertEqual(result.stdout, "")
                self.assertIn(error, result.stderr)
