"""Reproduce the OTA-trust recovery fragment from the baseline uncompressed newc archive."""
import argparse
import hashlib
import io
from pathlib import Path
import zipfile

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("baseline_cpio", type=Path)
parser.add_argument("release_certificate", type=Path)
parser.add_argument("output_cpio", type=Path)
args = parser.parse_args()
original = args.baseline_cpio.read_bytes()
i = 0
matches = []
while original[i:i+6] == b"070701":
    size = int(original[i+54:i+62], 16)
    name_size = int(original[i+94:i+102], 16)
    name = original[i+110:i+110+name_size-1]
    start = (i+110+name_size+3) & ~3
    end = (start+size+3) & ~3
    if end > len(original) or not name_size:
        raise ValueError("Malformed recovery ramdisk")
    if name == b"system/etc/security/otacerts.zip":
        matches.append((i, start, size, end))
    if name == b"TRAILER!!!":
        break
    i = end
if len(matches) != 1:
    raise ValueError("Expected exactly one recovery OTA certificate store")
i, start, size, end = matches[0]
store = io.BytesIO(original[start:start+size])
with zipfile.ZipFile(store, "a") as archive:
    entry = "jarvis2/releasekey.x509.pem"
    if entry in archive.namelist():
        raise ValueError("Release certificate already present")
    archive.writestr(zipfile.ZipInfo(entry), args.release_certificate.read_bytes())
data = store.getvalue()
result = original[:i+54] + f"{len(data):08x}".encode() + original[i+62:start] + data + bytes(-len(data)%4) + original[end:]
expected = "0e40189367a9df925cd199f00006c36de9f25a66f310b16d6989a0e3503d4b89"
if hashlib.sha256(result).hexdigest() != expected:
    raise ValueError("Result differs from the qualified offline recovery fragment")
with args.output_cpio.open("xb") as output:
    output.write(result)
