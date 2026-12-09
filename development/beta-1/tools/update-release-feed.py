#!/usr/bin/env python3
"""Promote a published and verified GitHub release asset into its Jarvis2 feed."""
import argparse
import hashlib
import json
import re
import subprocess
from datetime import datetime
from pathlib import Path
from urllib.parse import quote
from urllib.request import urlopen
from zipfile import ZipFile
from zoneinfo import ZoneInfo

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("zip", type=Path)
parser.add_argument("tag")
parser.add_argument("--beta-checkout", type=Path,
                    help="Write a prerelease feed in a checkout of firejackson1/jarvis2-os-beta")
args = parser.parse_args()
repo = "firejackson1/jarvis2-os"
checkout = Path(__file__).resolve().parents[1]
if checkout.parent.name == "development":
    checkout = checkout.parent.parent
if args.beta_checkout is not None:
    repo += "-beta"
    checkout = args.beta_checkout.resolve()
    origin = subprocess.run(["git", "-C", str(checkout), "remote", "get-url", "origin"],
                            capture_output=True, text=True)
    urls = {f"https://github.com/{repo}", f"git@github.com:{repo}",
            f"ssh://git@github.com/{repo}"}
    if (checkout == Path(__file__).resolve().parents[1] or origin.returncode
            or origin.stdout.strip().removesuffix(".git") not in urls):
        parser.error("Beta feed requires a separate checkout of the beta repository")
tag_pattern = r"v?[0-9]+[.][0-9]+[.][0-9]+"
if args.beta_checkout is not None:
    tag_pattern += r"-beta[.][1-9][0-9]*"
if not re.fullmatch(tag_pattern, args.tag):
    parser.error("Use a versioned release tag, such as v1.0.0 or v1.0.0-beta.1 for beta")
name = args.zip.name
match = re.fullmatch(r"jarvis2-(\d{2}-\d{2}-\d{4})-(vanilla|gapps)-([\w.-]+)\.zip", name)
if not match:
    parser.error("Expected a Jarvis2 release-dated ZIP")
with ZipFile(args.zip) as archive:
    metadata = dict(line.split("=", 1) for line in archive.read("META-INF/com/android/metadata")
                    .decode().splitlines() if "=" in line)
if (metadata.get("pre-device"), metadata.get("ota-type"), metadata.get("post-build-incremental")) != (
        "jarvis2", "AB", match[3]):
    parser.error("Wrong device, OTA type or build ID")
timestamp = int(metadata["post-timestamp"])
with urlopen(f"https://api.github.com/repos/{repo}/releases/tags/{quote(args.tag, safe='')}", timeout=30) as r:
    release = json.load(r)
if release["draft"] or release["prerelease"] != (args.beta_checkout is not None):
    parser.error("Release must be published and match the selected stable or beta channel")
day = datetime.fromisoformat(release["published_at"].replace("Z", "+00:00")).astimezone(ZoneInfo("America/Detroit"))
if day.strftime("%d-%m-%Y") != match[1]:
    parser.error("Filename date differs from GitHub publication date")
with args.zip.open("rb") as stream:
    digest = hashlib.file_digest(stream, "sha256").hexdigest()
asset = next((a for a in release["assets"] if a["name"] == name), None)
if not asset or asset.get("digest") != "sha256:" + digest or asset["size"] != args.zip.stat().st_size:
    parser.error("GitHub asset and local ZIP must have the same size and SHA-256")
expected_url = f"https://github.com/{repo}/releases/download/{quote(args.tag, safe='')}/{quote(name)}"
if asset["browser_download_url"] != expected_url:
    parser.error("Asset URL does not match the selected repository, tag and filename")
feed = checkout / "updates" / (match[2] + ".json")
rows = json.loads(feed.read_text())["response"]
if any(row["datetime"] >= timestamp and row["id"] != digest for row in rows):
    parser.error("New OTA must have a newer signed build timestamp")
row = dict(datetime=timestamp, filename=name, id=digest, romtype="UNOFFICIAL", size=asset["size"],
           url=asset["browser_download_url"], version="21.0")
if "pre-build-incremental" in metadata or "pre-build" in metadata:
    for field in ("pre-build-incremental", "pre-build"):
        if not metadata.get(field) or "|" in metadata[field]:
            parser.error("Expected one exact source fingerprint and incremental build ID")
        row[field] = metadata[field]
# Keep the TV copy concise. Installation links and test receipts stay on GitHub.
output = {"response": [row]}
section = re.search(r"^#{2,3} Changes[ \t]*\r?\n(.*?)(?=^#{1,3} |\Z)",
                    release.get("body") or "", re.MULTILINE | re.DOTALL)
if not section or not section[1].strip():
    parser.error("Add a nonempty ## Changes section to this GitHub release before promoting it")
output["release_notes"] = f"Jarvis2 OS {args.tag.removeprefix('v')}\n\n{section[1].strip()}"
feed.write_text(json.dumps(output, indent=2, ensure_ascii=False) + "\n")
