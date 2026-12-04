#!/usr/bin/env python3
"""Build the Jarvis2 vendor EROFS with the stock dm-N overrides removed."""
import argparse
import importlib.util
import json
import shutil
from pathlib import Path
import subprocess
import tarfile
import tempfile

def load(name):
    spec = importlib.util.spec_from_file_location("vendor_recipe", Path(__file__).with_name(name))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

def corrected(data):
    remove = {b"/dev/block/dm-[0-9]", b"/dev/block/by-name/dm-[0-9]"}
    output = []
    for line in data.splitlines(keepends=True):
        fields = line.split()
        if fields and fields[0] in remove:
            if fields[1:] != [b"u:object_r:super_block_device:s0"]:
                raise ValueError("Unexpected vendor label")
            remove.remove(fields[0])
        else:
            output.append(line)
    if remove:
        raise ValueError("Missing vendor dm-N overrides")
    return b"".join(output)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    recipe = load("rebuild-vendor-policy-image.py")
    profile = recipe.PROFILE
    recipe.pinned_file(args.original, recipe.PIN["filesystem"]["rebuilt_payload_sha256"], "Original vendor")
    out = recipe.fresh_output(args.output)
    fsck, mkfs = recipe.reviewed_erofs_tools(Path(shutil.which("fsck.erofs")), Path(shutil.which("mkfs.erofs")))
    name = "etc/selinux/vendor_file_contexts"
    with profile.ErofsMetadata(args.original) as reader:
        entries, geometry = reader.snapshot(), reader.geometry
    with tempfile.TemporaryDirectory(dir=out.parent) as td:
        tmp = Path(td)
        def extract(img, directory):
            directory.mkdir()
            subprocess.run([fsck, "--extract="+str(directory), "--no-xattrs", "--no-preserve-owner", "--preserve-perms", img], check=True)
        before, after = tmp/"before", tmp/"after"
        extract(args.original, before)
        fixed = corrected((before/name).read_bytes())
        with tarfile.open(tmp/"input.tar", "x", format=tarfile.PAX_FORMAT) as archive:
            # Reuse the reproducible metadata-preserving tar writer for a single replacement.
            recipe.write_input_tar(archive, before, entries, fixed, target=name)
        new = tmp/"vendor.erofs"
        subprocess.run([mkfs,"-d1","-b4096","-zlz4hc,9","--workers=1",f"-T{geometry['build_epoch']}",
                        "--mkfs-time","--preserve-mtime",f"-U{geometry['uuid']}","--tar=f","--sort=path",new,tmp/"input.tar"],check=True)
        extract(new, after)
        entries[name]["size"] = len(fixed)
        with profile.ErofsMetadata(new) as reader:
            if reader.snapshot() != entries:
                raise ValueError("Vendor filesystem metadata changed")
        for path, entry in entries.items():
            if entry["type"] == "file":
                expected = fixed if path == name else (before/path).read_bytes()
                if (after/path).read_bytes() != expected:
                    raise ValueError("Vendor contents differ: "+path)
        pin = json.loads((recipe.ROOT/"manifests/snapshot-dm-labels.json").read_text())
        recipe.pinned_file(new, pin["payload_sha256"], "Corrected vendor filesystem")
        out.hardlink_to(new)
if __name__ == "__main__":
    main()
