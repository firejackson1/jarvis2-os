# Reproduce the vanilla A/B payload

Run on the Linux signing host using Bash, OpenSSL, Python 3.11+, and the LineageOS 21 host delta_generator. Start in the sideload-packaging directory of this branch. Set IMAGES to the directory containing the sixteen candidate images, GENERATOR to the built delta_generator executable, and SIGNING_KEY to the release PKCS#8 DER key on the signing host. Keep the key on that host. Exact reproduction uses the original signing key.

```bash
set -euo pipefail
umask 077
recipe=$PWD
images=$(realpath "$IMAGES")
generator=$(realpath "$GENERATOR")
key=$(realpath "$SIGNING_KEY")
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
parts=(boot dtbo init_boot odm odm_dlkm odm_ext oem product system system_dlkm system_ext vbmeta vbmeta_system vendor vendor_boot vendor_dlkm)
paths=()
for name in "${parts[@]}"; do paths+=("$images/$name.img"); done
join_colons() { local IFS=:; printf '%s' "$*"; }
"$generator" --major_version=2 --is_partial_update=false --max_timestamp=1795601128 \
  --partition_names="$(join_colons "${parts[@]}")" --new_partitions="$(join_colons "${paths[@]}")" \
  --max_threads=2 --compressor_types=bz2 --dynamic_partition_info_file="$recipe/dynamic-partitions.txt" \
  --out_file=unsigned.bin
"$generator" --in_file=unsigned.bin --signature_size=512 \
  --out_hash_file=payload.hash --out_metadata_hash_file=metadata.hash
for section in metadata payload; do
  openssl pkeyutl -sign -keyform DER -inkey "$key" -pkeyopt digest:sha256 \
    -in "$section.hash" -out "$section.sig"
done
"$generator" --in_file=unsigned.bin --signature_size=512 --payload_signature_file=payload.sig \
  --metadata_signature_file=metadata.sig --out_file=payload.bin
openssl x509 -in "$recipe/../sideload-verification/release-cert.pem" -noout -pubkey > public.pem
"$generator" --in_file=payload.bin --public_key=public.pem
echo 'd5ae29eb00ed9ad92fbf4731c345506e86a37672b914ea5d7c00f82e582a116a  payload.bin' | sha256sum -c -
printf 'Verified payload: %s/payload.bin\n' "$work"
```

Use this payload as the first argument to package.py. The replay covers image-to-payload generation and signing. Hardware installation and rollback qualification remain pending.
