#!/usr/bin/env python3
"""Compare OTA metadata against the system image extracted from that OTA."""
import argparse
import subprocess
import sys
import zipfile

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("ota_zip")
parser.add_argument("extracted_system_image")
parser.add_argument("expected_incremental")
args = parser.parse_args()


def properties(data):
    return dict(line.split("=", 1) for line in data.splitlines()
                if line and not line.startswith("#") and "=" in line)


with zipfile.ZipFile(args.ota_zip) as archive:
    metadata = properties(archive.read("META-INF/com/android/metadata").decode())
system = properties(subprocess.check_output(
    ["dump.erofs", "--cat", "--path=/system/build.prop", args.extracted_system_image],
    text=True,
))
for ota_key, property_key in (
    ("pre-device", "ro.product.system.device"),
    ("post-sdk-level", "ro.build.version.sdk"),
    ("post-security-patch-level", "ro.build.version.security_patch"),
    ("post-timestamp", "ro.system.build.date.utc"),
    ("post-build", "ro.system.build.fingerprint"),
    ("post-build-incremental", "ro.system.build.version.incremental"),
):
    if not metadata.get(ota_key) or metadata[ota_key] != system.get(property_key):
        sys.exit(f"Mismatch between {ota_key} and {property_key}")
if metadata["post-build-incremental"] != args.expected_incremental:
    sys.exit("Unexpected build number: " + metadata["post-build-incremental"])
print(metadata["post-build"])
