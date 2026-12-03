#!/usr/bin/env python3
"""Write full A/B metadata for Jarvis2 from the assembled EROFS partition images."""
import argparse
from pathlib import Path
import subprocess

from ota_metadata_pb2 import OtaMetadata

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("images", type=Path)
parser.add_argument("output", type=Path)
args = parser.parse_args()
metadata = OtaMetadata(type=OtaMetadata.AB)
metadata.precondition.device.append("jarvis2")
post = metadata.postcondition
for name in ("odm", "odm_dlkm", "product", "system", "system_dlkm", "system_ext",
             "vendor", "vendor_dlkm"):
    path = {"system": "/system/build.prop", "vendor": "/build.prop"}.get(name, "/etc/build.prop")
    data = subprocess.check_output(
        ["dump.erofs", "--cat", "--path=" + path, args.images / (name + ".img")], text=True
    )
    props = dict(line.split("=", 1) for line in data.splitlines() if "=" in line and not line.startswith("#"))
    device = props[f"ro.product.{name}.device"]
    fingerprint = props[f"ro.{name}.build.fingerprint"]
    timestamp = props[f"ro.{name}.build.date.utc"]
    if device != "jarvis2" or not fingerprint or not timestamp.isdecimal():
        parser.error(f"Invalid build identity in {name}")
    state = post.partition_state.add(partition_name=name, version=timestamp)
    state.device.append(device)
    state.build.append(fingerprint)
    if name == "system":
        post.device.append(device)
        post.build.append(fingerprint)
        post.build_incremental = props["ro.system.build.version.incremental"]
        post.timestamp = int(timestamp)
        post.sdk_level = props["ro.build.version.sdk"]
        post.security_patch_level = props["ro.build.version.security_patch"]
with args.output.open("xb") as stream:
    stream.write(metadata.SerializeToString(deterministic=True))
