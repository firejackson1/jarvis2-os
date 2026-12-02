# SPDX-License-Identifier: Apache-2.0
import json
import tempfile
import unittest
from pathlib import Path

import test_candidate_install as fixture


class PreviewRestore(unittest.TestCase):
    def test_eight_target_restore_after_partial_vendor_write(self):
        harness = fixture.InstallerTests()
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            args, adb, views = harness.fixture(root)
            initial = {path: data.read_bytes() for path, data in adb.devices.items()}
            candidate = json.loads(args.candidate_proof.read_text())
            transition_files = {}
            args.transition_images = root / "transition"
            args.transition_images.mkdir()
            for part in ("vendor", "init_boot", "vendor_boot"):
                logical = part == "vendor"
                old = fixture.payload(("logical:" if logical else "physical:") + part + "_a")
                new = fixture.payload("preview:" + part)
                name = part + ".img"
                folder = args.images if logical else args.transition_images
                (folder / name).write_bytes(new)
                (args.old_images / name).write_bytes(old)
                adb.capture["old_files"][name] = {"bytes": len(old), "sha256": fixture.sha(old)}
                records = candidate["files"] if logical else transition_files
                records[name] = {"bytes": len(new), "sha256": fixture.sha(new)}

            args.capture.write_text(json.dumps(adb.capture))
            args.capture_sha256 = fixture.m.digest(args.capture)
            shared = dict(capture_sha256=args.capture_sha256, preflight_sha256="1"*64,
                          transition_review_sha256="2"*64)
            candidate.update(shared, vendor_policy_reconstructed=True)
            args.candidate_proof.write_text(json.dumps(candidate))
            args.candidate_proof_sha256 = fixture.m.digest(args.candidate_proof)
            args.transition_proof = root / "transition.json"
            args.transition_proof.write_text(json.dumps(dict(shared, passed=True,
                foundation_compatible=True, recovery_transition_reviewed=True,
                target_slot="a", candidate_proof_sha256=args.candidate_proof_sha256,
                files=transition_files)))
            args.transition_proof_sha256 = fixture.m.digest(args.transition_proof)
            self.assertEqual(len(harness.invoke(args, adb, views)["classifications"]), 8)
            args.journal = root / "install.jsonl"
            args.execute = True
            adb.fail_part = "vendor_a"
            adb.partial = True
            with self.assertRaisesRegex(RuntimeError, "injected disconnect"):
                harness.invoke(args, adb, views)
            args.resume = args.restore = True
            restored = harness.invoke(args, adb, views)
            self.assertEqual(restored["final_set"], "old")
            self.assertEqual(initial, {p: data.read_bytes() for p, data in adb.devices.items()})
