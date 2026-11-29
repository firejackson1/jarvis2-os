# SPDX-License-Identifier: Apache-2.0
import hashlib
import importlib.util
from pathlib import Path
import tempfile
import unittest

TOOL = Path(__file__).resolve().parents[1] / 'tools/stage-strict-userspace-policy.py'
SPEC = importlib.util.spec_from_file_location('strict_userspace_overlay', TOOL)
overlay = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(overlay)


def pin(contents):
    return {'sha256': hashlib.sha256(contents).hexdigest(), 'bytes': len(contents)}


class PolicyOverlayTests(unittest.TestCase):
    def test_exact_replay_validates_inputs_preserves_assertions_and_verifies_output(self):
        original = b'(neverallow a b (file (write)))\n(allow a b (file (read open)))\n'
        controlled = b'(neverallow a b (file (write)))\n(allow a b (file (read)))\n'
        delta = (b'--- before\n+++ after\n@@ -1,2 +1,2 @@\n'
                 b' (neverallow a b (file (write)))\n'
                 b'-(allow a b (file (read open)))\n+(allow a b (file (read)))\n')
        records = {'original': pin(original), 'controlled': pin(controlled),
                   'patch': pin(delta), 'unchanged_neverallow_lines': 1}

        with tempfile.TemporaryDirectory() as directory:
            work = Path(directory)
            source, patch = work / 'original.cil', work / 'control.patch'
            source.write_bytes(original)
            patch.write_bytes(delta)
            self.assertEqual(controlled, overlay.replay(source, patch, work, records))
            self.assertEqual(original, source.read_bytes())
            patch.write_bytes(delta.replace(b'file (write)', b'file (append)', 1))
            with self.assertRaisesRegex(ValueError, 'Patch identity'):
                overlay.replay(source, patch, work, records)
            patch.write_bytes(delta)
            source.write_bytes(original.replace(b'(read open)', b'(read)'))
            with self.assertRaisesRegex(ValueError, 'Source CIL identity'):
                overlay.replay(source, patch, work, records)

    def test_stamp_checks_mapping_bytes_and_includes_trailing_newline(self):
        policy, mapping = b'policy\n', b'\n'
        expected = hashlib.sha256(policy + mapping).hexdigest().encode() + b'\n'
        self.assertEqual(expected, overlay.stamp(policy, mapping, pin(mapping)['sha256']))
        with self.assertRaisesRegex(ValueError, 'Mapping identity'):
            overlay.stamp(policy, b'', pin(mapping)['sha256'])


if __name__ == '__main__':
    unittest.main()
