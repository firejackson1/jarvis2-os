#!/usr/bin/env python3
"""Finalize a staged Jarvis2 OTA with the pinned Android releasetools on PYTHONPATH."""
import argparse
import os
import shutil
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZIP_STORED, ZipFile

import common
import ota_utils
from ota_metadata_pb2 import OtaMetadata

class DeterministicMetadata:
    """Keep the pinned writer and request stable protobuf map ordering."""

    def __init__(self, message):
        self.message = message

    def __getattr__(self, name):
        return getattr(self.message, name)

    def SerializeToString(self):
        return self.message.SerializeToString(deterministic=True)


parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("staging_zip", type=Path, help="Payload, properties and care map, without metadata")
parser.add_argument("metadata_pb", type=Path)
parser.add_argument("key_prefix", help="Android signing key basename without its suffix")
parser.add_argument("host_tools", type=Path, help="Host directory containing framework and lib64")
parser.add_argument("output", type=Path)
args = parser.parse_args()
metadata = OtaMetadata.FromString(args.metadata_pb.read_bytes())
if metadata.type != OtaMetadata.AB or list(metadata.precondition.device) != ["jarvis2"]:
    parser.error("Expected A/B OTA metadata for Jarvis2")
with ZipFile(args.staging_zip) as archive:
    names = archive.namelist()
    if len(set(names)) != len(names) or any(n.startswith("META-INF/") for n in names):
        parser.error("Expected a fresh staging ZIP without signatures or metadata entries")
    for name in ("payload.bin", "payload_properties.txt", "care_map.pb"):
        entry = archive.getinfo(name)
        if entry.compress_type != ZIP_STORED or not entry.file_size:
            parser.error(f"Expected a nonempty stored entry for {name}")

host_tools = args.host_tools.resolve()
zip2zip = host_tools / "bin" / "zip2zip"
if not zip2zip.is_file() or not os.access(zip2zip, os.X_OK):
    parser.error(f"Missing executable {zip2zip}")
os.environ["PATH"] = str(zip2zip.parent) + os.pathsep + os.environ.get("PATH", os.defpath)
ota_utils.OPTIONS.search_path = str(host_tools)
with TemporaryDirectory(dir=args.output.parent) as tmp:
    staged = str(Path(tmp) / "stage.zip")
    final = str(Path(tmp) / "final.zip")
    shutil.copyfile(args.staging_zip, staged)
    try:
        ota_utils.FinalizeMetadata(DeterministicMetadata(metadata), staged, final, package_key=args.key_prefix)
    finally:
        common.Cleanup()
    with ZipFile(final) as archive:
        actual = OtaMetadata.FromString(archive.read(ota_utils.METADATA_PROTO_NAME))
        for table in (ota_utils.AbOtaPropertyFiles(), ota_utils.StreamingPropertyFiles()):
            table.Verify(archive, actual.property_files[table.name].rstrip())
    os.link(final, args.output)
