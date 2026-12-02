#!/usr/bin/env python3
"""Emit input for Android's care_map_generator from final raw Jarvis2 EROFS images."""
import argparse
from pathlib import Path
import struct
import subprocess

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("image_directory", type=Path)
args = parser.parse_args()
lines = []
for name in ("odm", "odm_dlkm", "product", "system", "system_dlkm", "system_ext",
             "vendor", "vendor_dlkm"):
    image = args.image_directory / (name + ".img")
    with image.open("rb") as stream:
        stream.seek(1024)
        if stream.read(4) != bytes.fromhex("e2e1f5e0"):
            raise ValueError(f"Expected raw EROFS: {image}")
        end = stream.seek(-64, 2)
        footer = stream.read(64)
        size = struct.unpack_from(">Q", footer, 12)[0]
        if footer[:4] != b"AVBf" or not 0 < size <= end or size % 4096:
            raise ValueError(f"Invalid AVB original image size: {image}")
    prop = {"system": "/system/build.prop", "vendor": "/build.prop"}.get(name, "/etc/build.prop")
    data = subprocess.check_output(["dump.erofs", "--cat", "--path=" + prop, image], text=True)
    key = f"ro.{name}.build.fingerprint"
    values = [line[len(key)+1:] for line in data.splitlines() if line.startswith(key+"=")]
    if len(values) != 1 or not values[0]:
        raise ValueError(f"Expected one fingerprint for {name}")
    lines.extend((name, f"2,0,{size // 4096}", key, values[0]))
print("\n".join(lines))
