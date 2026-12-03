#!/usr/bin/env python3
"""Compare a fully extracted Jarvis2 OTA payload with its audited assembly."""
import argparse
import hashlib
from pathlib import Path

PARTITIONS = {
    "boot", "dtbo", "init_boot", "odm", "odm_dlkm", "odm_ext", "oem",
    "product", "system", "system_dlkm", "system_ext", "vbmeta", "vbmeta_system",
    "vendor", "vendor_boot", "vendor_dlkm",
}


def image_set(directory):
    images = {p.stem: p for p in directory.glob("*.img")}
    missing = sorted(PARTITIONS - images.keys())
    extra = sorted(images.keys() - PARTITIONS)
    if missing or extra:
        raise SystemExit(f"{directory}: missing={missing}, unexpected={extra}")
    return images


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").digest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("assembly", type=Path, help="Audited final-reference-tree directory")
    parser.add_argument("extracted", type=Path, help="Independent payload extraction directory")
    args = parser.parse_args()
    reference = image_set(args.assembly)
    extracted = image_set(args.extracted)
    for name in sorted(PARTITIONS):
        src, dst = reference[name], extracted[name]
        if src.samefile(dst):
            raise SystemExit(f"{name}: expected an independent extraction")
        if src.stat().st_size != dst.stat().st_size or digest(src) != digest(dst):
            raise SystemExit(f"{name}: image mismatch")
    print(f"All {len(PARTITIONS)} extracted images match the assembly.")


if __name__ == "__main__":
    main()
