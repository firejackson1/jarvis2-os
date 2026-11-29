#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Check the pinned Jarvis2 stock module CRCs from extracted firmware."""

import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import struct


MANIFESTS = Path(__file__).resolve().parents[1] / "manifests"
SCOPES = ("system_dlkm", "vendor_boot_platform_ramdisk", "vendor_dlkm")
FEATURES = "SMP preempt mod_unload modversions aarch64"


def read_pinned(path, digest):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"Checksum mismatch for {path}")
    return data


def parse_module(data):
    if data[:7] != b"\x7fELF\x02\x01\x01":
        raise ValueError("Expected little-endian ELF64")
    header = struct.unpack_from("<HHIQQQIHHHHHH", data, 16)
    offset = header[5]
    entry_size, count, name_index = header[10:13]
    if (header[:3] != (1, 183, 1) or entry_size != 64
            or not 0 < name_index < count or not 0 < offset <= len(data) - 64 * count):
        raise ValueError("Invalid ARM64 relocatable ELF section table")
    table = [struct.unpack_from("<IIQQQQIIQQ", data, offset + 64 * i) for i in range(count)]

    def section(index):
        start, length = table[index][4:6]
        if start + length > len(data):
            raise ValueError("Truncated ELF section")
        return data[start:start + length]

    def name(strings, start):
        return strings[start:strings.index(0, start)].decode("ascii")

    section_names = section(name_index)
    names = [name(section_names, row[0]) for row in table]
    imports = {}
    for crc, raw in struct.iter_unpack("<Q56s", section(names.index("__versions"))):
        symbol = raw.partition(b"\0")[0].decode("ascii")
        if not symbol or symbol in imports or crc > 0xffffffff:
            raise ValueError("Invalid module import CRC")
        imports[symbol] = crc
    if not imports:
        raise ValueError("Empty module version table")
    vermagic = next(
        field[9:].decode("ascii")
        for field in section(names.index(".modinfo")).split(b"\0")
        if field.startswith(b"vermagic=")
    )

    exports = {}
    undefined = []
    symbol_tables = {}
    for index, row in enumerate(table):
        if row[1] != 4 or not names[row[7]].startswith("__kcrctab"):
            continue
        link = row[6]
        if link not in symbol_tables:
            if table[link][1] != 2 or table[link][9] != 24:
                raise ValueError("Invalid CRC relocation symbol table")
            symbol_tables[link] = list(struct.iter_unpack("<IBBHQQ", section(link)))
        pool = section(table[link][6])
        for _, info, addend in struct.iter_unpack("<QQq", section(index)):
            start, _, _, section_index, crc, _ = symbol_tables[link][info >> 32]
            symbol = name(pool, start)
            if (info & 0xffffffff) != 258 or addend or not symbol.startswith("__crc_"):
                raise ValueError(f"Unexpected export CRC relocation for {symbol}")
            symbol = symbol.removeprefix("__crc_")
            if section_index == 0:
                undefined.append(symbol)
            elif section_index != 0xfff1 or crc > 0xffffffff or symbol in exports:
                raise ValueError(f"Invalid export CRC symbol {symbol}")
            else:
                exports[symbol] = crc
    return imports, exports, undefined, vermagic


def verify(module_root, symvers, receipt):
    inventory = json.loads(read_pinned(
        MANIFESTS / "15640252-stock-module-provenance.json", receipt["stock_module_inventory_sha256"]
    ))["modules"]
    core = {}
    for line in read_pinned(symvers, receipt["reference"]["vmlinux_symvers_sha256"]).splitlines():
        crc, name, location, _, *_ = line.decode("ascii").split()
        if location != "vmlinux" or name in core:
            raise ValueError(f"Invalid kernel export for {name}")
        core[name] = int(crc, 16)
    if len(core) != receipt["reference"]["vmlinux_export_count"]:
        raise ValueError("Unexpected kernel export count")

    providers = defaultdict(set)
    modules = {}
    module_entries = {}
    for scope in SCOPES:
        expected = {entry["name"]: entry for entry in inventory[scope]}
        files = sorted(p for p in (module_root / scope).rglob("*.ko")
                       if p.is_file() and not p.is_symlink())
        if len(files) != len(expected) or {p.name for p in files} != expected.keys():
            raise ValueError(f"Module names differ in {scope}")
        module_entries[scope] = len(files)
        for path in files:
            entry = expected[path.name]
            data = read_pinned(path, entry["sha256"])
            if entry["sha256"] in modules:
                continue
            imports, exports, undefined, vermagic = parse_module(data)
            if vermagic != entry["vermagic"] or vermagic.partition(" ")[2] != FEATURES:
                raise ValueError(f"Vermagic differs in {path.name}")
            modules[entry["sha256"]] = (path.name, imports, undefined)
            for symbol, crc in exports.items():
                providers[symbol].add((path.name, crc))

    counts = Counter(dict.fromkeys(receipt["deduplicated_import_records"], 0))
    multiple = []
    all_imports = set()
    for module, imports, _ in modules.values():
        all_imports.update(imports)
        for symbol, crc in imports.items():
            if symbol in core:
                counts["matched_core_crc" if core[symbol] == crc else "crc_conflicts"] += 1
                continue
            targets = providers.get(symbol, ())
            matching = sorted(provider for provider, value in targets if value == crc)
            if not targets:
                counts["unresolved"] += 1
            elif not matching:
                counts["crc_conflicts"] += 1
            elif len(targets) == 1:
                counts["matched_single_peer_crc"] += 1
            else:
                counts["matched_multiple_peer_crcs"] += 1
                multiple.append((module, symbol, crc, matching))

    dependency = receipt["multiple_peer_candidates"]
    depfile = read_pinned(
        module_root / "vendor_dlkm/lib/modules/modules.dep", dependency["vendor_modules_dep_sha256"]
    )
    expected_alternative = (dependency["consumer"], dependency["symbol"],
                            int(dependency["crc"], 16), sorted(dependency["providers"]))
    if multiple != [expected_alternative]:
        raise ValueError("Unexpected duplicate CRC provider")
    consumer_path = "/vendor/lib/modules/" + dependency["consumer"] + ":"
    deps = next(line.split()[1:] for line in depfile.decode("ascii").splitlines()
                if line.startswith(consumer_path))
    selected = {Path(path).name for path in deps} & set(dependency["providers"])
    if selected != {dependency["stock_dependency"]}:
        raise ValueError("Stock dependency selects a different CRC provider")

    exception = receipt["export_crc_relocations_with_undefined_crc_symbol"]
    undefined = [(module, names) for module, _, names in modules.values() if names]
    if len(undefined) != 1 or undefined[0][0] != exception["module"]:
        raise ValueError("Unexpected undefined export CRC symbols")
    if len(undefined[0][1]) != exception["count"] or all_imports.intersection(undefined[0][1]):
        raise ValueError("The undefined export CRCs differ or have consumers")
    if (module_entries != receipt["module_entries"] or len(modules) != receipt["distinct_module_files"]
            or dict(counts) != receipt["deduplicated_import_records"]):
        raise ValueError("Module or import counts differ from the release receipt")
    return {"module_entries": module_entries, "distinct_module_files": len(modules),
            "deduplicated_import_records": dict(counts),
            "stock_peer_dependency": dependency["stock_dependency"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("module_root", type=Path, help="directory containing the three extracted module sets")
    parser.add_argument("symvers", type=Path, help="Google build 14657224 vmlinux.symvers")
    args = parser.parse_args()
    try:
        receipt = json.loads((MANIFESTS / "15640252-module-abi.json").read_bytes())
        report = verify(args.module_root, args.symvers, receipt)
    except (OSError, ValueError, KeyError, IndexError, StopIteration, struct.error) as error:
        parser.exit(1, f"Stock module ABI check failed: {error}\n")
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
