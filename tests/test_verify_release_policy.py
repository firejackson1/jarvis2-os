import importlib.util
from pathlib import Path
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location('release_policy_readback', ROOT / 'tools/verify-release-policy.py')
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class FinalPolicyTests(unittest.TestCase):
    def test_refuses_an_unreviewed_optional_init_input(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            mapping = root / 'product/etc/selinux/mapping/34.0.cil'
            mapping.parent.mkdir(parents=True)
            mapping.symlink_to('/absent')
            with self.assertRaisesRegex(ValueError, 'Unexpected optional policy input.*product'):
                MODULE.verify_policy_inputs(root)

    def test_refuses_a_symlink_in_a_policy_path(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            folder = root / 'elsewhere'
            folder.mkdir()
            (folder / 'policy.cil').write_bytes(b'not from the extracted image')
            (root / 'linked').symlink_to(folder)
            with self.assertRaisesRegex(ValueError, 'Missing or linked'):
                MODULE.readback_record(root, 'linked/policy.cil')
