# Reproduce the vanilla A/B payload

Use Bash, Python 3.11+ and the LineageOS 21 host `delta_generator` on Linux. Start in `sideload-packaging` on this branch. Set `IMAGES` to the directory containing the sixteen locally assembled candidate images and `GENERATOR` to the built executable. The commands below reconstruct the exact vanilla developer candidate with its published signatures.

```bash
set -euo pipefail
umask 077
recipe=$PWD
images=$(realpath "$IMAGES")
generator=$(realpath "$GENERATOR")
work=$(mktemp -d)
cd "$work"
python3 - "$recipe/partition-hashes.json" "$images" <<'PY'
import hashlib, json, sys
from pathlib import Path
records = json.loads(Path(sys.argv[1]).read_text())
for name, record in records.items():
    image = Path(sys.argv[2]) / name
    with image.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    if image.stat().st_size != record["bytes"] or digest != record["sha256"]:
        raise SystemExit(f"Input mismatch: {name}")
PY
parts=(boot dtbo init_boot odm_dlkm odm_ext odm oem product system_dlkm system_ext system vbmeta vbmeta_system vendor_boot vendor_dlkm vendor)
paths=()
for name in "${parts[@]}"; do paths+=("$images/$name.img"); done
join_colons() { local IFS=:; printf '%s' "$*"; }
"$generator" --major_version=2 --is_partial_update=false --security_patch_level=2026-11-01 --max_timestamp=1795601128 \
  --partition_names="$(join_colons "${parts[@]}")" --new_partitions="$(join_colons "${paths[@]}")" \
  --max_threads=2 --compressor_types=bz2 --dynamic_partition_info_file="$recipe/dynamic-partitions.txt" \
  --out_file=unsigned.bin
python3 "$recipe/../tools/reconstruct-vanilla-sideload.py" "$generator" unsigned.bin jarvis2-vanilla-sideload.zip
echo '5060d8b8338c3e1ec53f97837ed20e8a8bb84b2c5bbeb7fe2cdb36d326b26d3d  jarvis2-vanilla-sideload.zip' | sha256sum -c -
printf 'Verified ZIP: %s/jarvis2-vanilla-sideload.zip\n' "$work"
```

The signature data applies only to the exact pinned image set. Changed images require a separate signing and recovery trust configuration. Hardware installation and rollback qualification of this candidate remain pending.
