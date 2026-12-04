import importlib.util
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location("vendor_labels", Path(__file__).resolve().parents[1]/"tools/fix-snapshot-vendor-labels.py")
labels = importlib.util.module_from_spec(spec)
spec.loader.exec_module(labels)

class SnapshotLabelsTest(unittest.TestCase):
    def test_removes_only_the_two_device_mapper_overrides(self):
        ctx = b" u:object_r:super_block_device:s0\n"
        physical = b"/dev/block/by-name/super" + ctx
        raw = b"/dev/block/dm-[0-9]" + ctx + physical + b"/dev/block/by-name/dm-[0-9]" + ctx
        self.assertEqual(labels.corrected(raw), physical)

    def test_rejects_changed_source(self):
        with self.assertRaises(ValueError):
            labels.corrected(b"/dev/block/dm-[0-9] u:object_r:dm_device:s0\n")
