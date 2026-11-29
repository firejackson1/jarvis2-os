#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Compare pinned target-files ZIPs or summarize one ZIP without extracting it."""

import argparse
import hashlib
import json
from pathlib import Path
import re
import zipfile
import zlib


def inventory(path, expected):
    if not re.fullmatch(r"[0-9a-f]{64}", expected):
        raise ValueError("Expected a lowercase SHA-256 pin")
    if path.is_symlink() or not path.is_file():
        raise ValueError("Expected a regular archive file")

    entries = {}
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != expected:
            raise ValueError("Archive SHA-256 differs from the supplied pin")
        stream.seek(0)
        with zipfile.ZipFile(stream) as archive:
            for member in archive.infolist():
                name = member.filename
                if name in entries:
                    raise ValueError(f"Duplicate archive member: {name}")
                with archive.open(member) as data:
                    digest = hashlib.file_digest(data, "sha256").hexdigest()
                entries[name] = {
                    "payload": (member.file_size, digest),
                    "attributes": (member.create_system, member.external_attr),
                    "metadata": (member.date_time, member.compress_type),
                }
        stream.seek(0)
        if hashlib.file_digest(stream, "sha256").hexdigest() != expected:
            raise ValueError("Archive changed during the comparison")
    return entries



def summarize(path, pin):
    entries = inventory(path, pin)
    groups = {}
    for name in sorted(entries):
        parent, separator, _ = name.partition("/")
        groups.setdefault(parent if separator else ".", []).append(name)

    summary = {}
    for parent, names in groups.items():
        record = {"members": len(names)}
        for field in ("payload", "attributes", "metadata"):
            rows = [(name, entries[name][field]) for name in names]
            encoded = json.dumps(rows, ensure_ascii=True, separators=(",", ":")).encode("ascii")
            record[f"{field}_sha256"] = hashlib.sha256(encoded).hexdigest()
        summary[parent] = record
    return {"format": 1, "archive_sha256": pin, "members": len(entries), "groups": summary}


def compare(reference, reference_pin, rebuilt, rebuilt_pin):
    original = inventory(reference, reference_pin)
    reproduced = inventory(rebuilt, rebuilt_pin)
    common = original.keys() & reproduced.keys()
    added = sorted(reproduced.keys() - original.keys())
    removed = sorted(original.keys() - reproduced.keys())
    changes = {
        key: sorted(name for name in common if original[name][key] != reproduced[name][key])
        for key in ("payload", "attributes", "metadata")
    }
    return {
        "reference": {"sha256": reference_pin, "members": len(original)},
        "rebuilt": {"sha256": rebuilt_pin, "members": len(reproduced)},
        "archive_bytes_identical": reference_pin == rebuilt_pin,
        "uncompressed_payloads_identical": not (added or removed or changes["payload"]),
        "unix_attributes_identical": not (added or removed or changes["attributes"]),
        "zip_order_identical": list(original) == list(reproduced),
        "added": added,
        "removed": removed,
        "changed_payloads": changes["payload"],
        "changed_attributes": changes["attributes"],
        "changed_metadata": changes["metadata"],
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--summary", action="store_true", help="Report group digests for a single ZIP")
    parser.add_argument("--reference", type=Path)
    parser.add_argument("--reference-sha256")
    parser.add_argument("--rebuilt", type=Path, required=True)
    parser.add_argument("--rebuilt-sha256", required=True)
    args = parser.parse_args()
    if args.summary:
        if args.reference is not None or args.reference_sha256 is not None:
            parser.error("--summary does not accept reference arguments")
    elif args.reference is None or args.reference_sha256 is None:
        parser.error("a comparison requires --reference and --reference-sha256")
    try:
        report = (summarize(args.rebuilt, args.rebuilt_sha256) if args.summary else
                  compare(args.reference, args.reference_sha256, args.rebuilt, args.rebuilt_sha256))
    except (OSError, ValueError, RuntimeError, zipfile.BadZipFile, zlib.error) as error:
        parser.exit(1, f"Target-files comparison failed: {error}\n")
    print(json.dumps(report, sort_keys=True, indent=2))
    raise SystemExit(0 if args.summary or report["archive_bytes_identical"] else 2)
