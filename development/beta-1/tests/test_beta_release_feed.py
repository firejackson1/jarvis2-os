import hashlib
import io
import json
from pathlib import Path
import runpy
import shutil
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile


class BetaReleaseFeedTests(unittest.TestCase):
    def test_beta_updates_only_separate_beta_checkout(self):
        import subprocess
        with tempfile.TemporaryDirectory() as directory:
            stable = Path(directory) / "stable"
            beta = Path(directory) / "beta"
            for root in (stable, beta):
                (root / "updates").mkdir(parents=True)
                (root / "updates/vanilla.json").write_text('{"response":[]}')
            (stable / "tools").mkdir()
            tool = stable / "tools/update-release-feed.py"
            shutil.copyfile(Path(__file__).resolve().parents[1] / "tools" / tool.name, tool)
            subprocess.run(["git", "init", "-q", str(beta)], check=True)
            subprocess.run(["git", "-C", str(beta), "remote", "add", "origin",
                            "https://github.com/firejackson1/jarvis2-os-beta.git"], check=True)
            name = "jarvis2-03-12-2026-vanilla-first.zip"
            package = stable / name
            with ZipFile(package, "w") as z:
                z.writestr("META-INF/com/android/metadata",
                           "pre-device=jarvis2\nota-type=AB\npost-build-incremental=first\npost-timestamp=1")
            asset = dict(name=name, digest="sha256:" + hashlib.sha256(package.read_bytes()).hexdigest(),
                         size=package.stat().st_size, browser_download_url=
                         "https://github.com/firejackson1/jarvis2-os-beta/releases/download/v1.0.0-beta.1/" + name)
            release = dict(body="## Changes\nRemote pairing improvements.\n\n## Verification\nTest receipt.", draft=False, prerelease=True, published_at="2026-12-03T15:00:00Z", assets=[asset])

            def run(*options, tag="v1.0.0-beta.1"):
                with patch("sys.argv", [str(tool), str(package), tag, *map(str, options)]), patch(
                    "urllib.request.urlopen", return_value=io.BytesIO(json.dumps(release).encode())
                ) as get:
                    runpy.run_path(str(tool), run_name="__main__")
                    return get.call_args.args[0]

            with self.assertRaises(SystemExit):
                run()
            with self.assertRaises(SystemExit):
                run("--beta-checkout", stable)
            self.assertIn("/jarvis2-os-beta/releases/", run("--beta-checkout", beta))
            self.assertEqual(json.loads((stable / "updates/vanilla.json").read_text()), {"response": []})
            self.assertEqual(json.loads((beta / "updates/vanilla.json").read_text())["response"][0]["url"],
                             asset["browser_download_url"])
            self.assertEqual(json.loads((beta / "updates/vanilla.json").read_text())["release_notes"],
                             "Jarvis2 OS 1.0.0-beta.1\n\nRemote pairing improvements.")

            for is_beta in (True, False):
                release["prerelease"] = is_beta
                tag = "v1.0.0-beta.1" if is_beta else "v1.0.0"
                repo = "jarvis2-os-beta" if is_beta else "jarvis2-os"
                asset["browser_download_url"] = f"https://github.com/firejackson1/{repo}/releases/download/{tag}/{name}"
                dest = (beta if is_beta else stable) / "updates/vanilla.json"
                previous = dest.read_bytes()
                for missing in (None, "Installation instructions.", "## Changes\n \n## Verification\nPassed."):
                    with self.subTest(tag=tag, body=missing):
                        release["body"] = missing
                        with self.assertRaises(SystemExit):
                            run(*(["--beta-checkout", beta] if is_beta else []), tag=tag)
                        self.assertEqual(dest.read_bytes(), previous)
