#!/usr/bin/env python3
"""Check first-boot OTA services in a final Jarvis2 EROFS system image."""
import argparse
import subprocess
import sys

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("system_image")
image = parser.parse_args().system_image


def read_entry(path):
    return subprocess.check_output(
        ["dump.erofs", "--cat", f"--path={path}", image]
    )


try:
    for service in ("update_engine", "update_verifier"):
        binary = f"/system/bin/{service}"
        if not read_entry(binary).startswith(b"\x7fELF"):
            sys.exit(f"Invalid executable: {binary}")
        lines = read_entry(f"/system/etc/init/{service}.rc").decode().splitlines()
        if not any(line.split()[:3] == ["service", service, binary] for line in lines):
            sys.exit(f"Missing init declaration for {service}")
except subprocess.CalledProcessError as error:
    sys.exit(f"Could not read required EROFS entry: {error.cmd[2]}")

print("Found both OTA service binaries and their init declarations.")
