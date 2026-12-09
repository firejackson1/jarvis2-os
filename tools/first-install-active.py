#!/usr/bin/env python3
"""Install a pinned full OTA on a Jarvis2 slot restored to stock build 15640252 using fastbootd."""
import argparse
import hashlib
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import zipfile

RELEASE_PINS = {
    "7adc709a0d76e08010769c62a2006c94748d23487b76f8d837afe2f79677b67f": "ota20-first-install.sha256",
    "c227ccc59c41bc71b37105cd2d86dc24e088a19062a49fa12c31cbed6e9a5dfe": "ota17-first-install.sha256",
    "40670b7c2c32758a83f65507ed6ace79d06bba1b756c1e968cdf07764696a7b0": "ota18-first-install.sha256",
    "064764a724a229025cc0f693028661d6e60e4ce0b8e375be46c4deb25f4e7233": "ota19-first-install.sha256",
}
PARTITIONS = ("system", "product", "system_ext", "vendor", "odm", "vendor_dlkm",
              "odm_dlkm", "system_dlkm", "odm_ext", "oem", "dtbo", "boot",
              "init_boot", "vendor_boot", "vbmeta_system", "vbmeta")


# These eight payload images differ from the required stock firmware.
ROM_PARTITIONS = ("system", "product", "system_ext", "vendor", "dtbo",
                  "vendor_boot", "vbmeta_system", "vbmeta")


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("zip", type=Path)
    ap.add_argument("--serial", required=True)
    ap.add_argument("--fastboot", default="fastboot")
    ap.add_argument("--dumper", default="payload-dumper-go")
    ap.add_argument("--execute", action="store_true", help="write the verified images")
    args = ap.parse_args()
    fb = [args.fastboot, "-s", args.serial]

    def var(name):
        result = subprocess.run(fb + ["getvar", name], stdout=subprocess.PIPE,
                                stderr=subprocess.STDOUT, text=True, check=True, timeout=10)
        match = re.search(r"^" + re.escape(name) + r": (\S+)$", result.stdout, re.M)
        if not match:
            raise ValueError(f"Cannot read {name}")
        return match[1]

    def device_slot():
        for name, expected in (("product", "jarvis2"), ("is-userspace", "yes"),
                               ("unlocked", "yes"), ("snapshot-update-status", "none")):
            if var(name) != expected:
                raise ValueError(f"Expected {name}={expected}")
        slot = var("current-slot")
        if slot not in ("a", "b"):
            raise ValueError("Unknown active slot")
        return slot

    pin_file = RELEASE_PINS.get(digest(args.zip))
    if pin_file is None:
        raise ValueError("Unknown OTA ZIP hash")
    pins = dict(line.split() for line in Path(__file__).with_name(pin_file).read_text().splitlines())
    slot = device_slot()
    if set(pins) != set(PARTITIONS):
        raise ValueError("Release verification failed")
    with tempfile.TemporaryDirectory(prefix="jarvis2-first-install-") as tmp:
        folder = Path(tmp)
        with zipfile.ZipFile(args.zip) as archive, archive.open("payload.bin") as src:
            with (folder / "payload.bin").open("wb") as dst:
                shutil.copyfileobj(src, dst)
        subprocess.run([args.dumper, "-o", str(folder), str(folder / "payload.bin")], check=True)
        for name in PARTITIONS:
            image = folder / (name + ".img")
            if digest(image) != pins[name]:
                raise ValueError(f"Image hash mismatch for {name}")
        for name in ROM_PARTITIONS:
            size = int(var(f"partition-size:{name}_{slot}"), 16)
            if (folder / (name + ".img")).stat().st_size != size:
                raise ValueError(f"Size or SHA-256 mismatch for {name}_{slot}")
        print(f"Verified all {len(PARTITIONS)} images for slot {slot}", flush=True)
        if args.execute:
            if device_slot() != slot:
                raise ValueError("Active slot changed during preflight")
            for name in ROM_PARTITIONS:
                subprocess.run(fb + ["flash", f"{name}_{slot}", str(folder / (name + ".img"))],
                               check=True, timeout=240)
            print(f"Finished flashing slot {slot}. Device remains in fastbootd.")


if __name__ == "__main__":
    main()
