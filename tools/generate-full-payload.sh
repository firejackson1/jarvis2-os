#!/usr/bin/env bash
# Generate an unsigned full Jarvis2 OTA payload from an audited AVB image tree.
set -euo pipefail
if [[ $# != 4 ]]; then
    echo "Usage: bash $0 DELTA_GENERATOR IMAGES DYNAMIC_PARTITION_INFO NEW_OUTPUT_DIR" >&2
    exit 2
fi
generator=$(realpath -e "$1")
images=$(realpath -e "$2")
dynamic_info=$(realpath -e "$3")
tools=$(dirname "$(realpath "$0")")
partitions=(boot dtbo init_boot odm_dlkm odm_ext odm oem product system_dlkm system_ext system vbmeta vbmeta_system vendor_boot vendor_dlkm vendor)
paths=()
for name in "${partitions[@]}"; do
    path="$images/$name.img"
    [[ -s "$path" ]] || { echo "Missing $path" >&2; exit 1; }
    paths+=("$path")
done
mkdir -- "$4"
cd -- "$4"
python3 "$tools/make-ota-metadata.py" "$images" metadata.pb --print-delta-flags > version.flags
mapfile -t flags < version.flags
spl=$(python3 -c 'from pathlib import Path; from ota_metadata_pb2 import OtaMetadata; print(OtaMetadata.FromString(Path("metadata.pb").read_bytes()).postcondition.security_patch_level)')
IFS=:
"$generator" --major_version=2 --max_threads=2 --partition_names="${partitions[*]}" \
    --new_partitions="${paths[*]}" --dynamic_partition_info_file="$dynamic_info" \
    "${flags[@]}" --security_patch_level="$spl" --out_file=unsigned.partial
mv -- unsigned.partial unsigned.bin
