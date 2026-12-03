# Packaging an unofficial Jarvis2 full OTA

This host-side procedure starts with the audited final 16-image assembly. The native target-files archive alone lacks the custom recovery and final AVB images. Keep build and install qualification results with the exact ZIP hash.

Use Bash, OpenSSL, dump.erofs, the pinned Android host tools, and a Python environment containing protobuf and the generated ota_metadata_pb2 module. Set PYTHONPATH to include that module and the pinned build/make/tools/releasetools directory. The Android checkout's prebuilts/build-tools/linux-x86/bin/py3-cmd runs the finalizer with Python 3.11. Put the checkout's JDK bin directory on PATH.

From the pinned Android checkout, after selecting the Jarvis2 lunch target, build the packaging tools and locate their output. Keep the same build environment and `OUT_DIR` used for the ROM.

```bash
m sign_target_files_apks ota_from_target_files care_map_generator zip2zip delta_generator
HOST=$(realpath -e "$(get_build_var HOST_OUT)")
DELTA="$HOST/bin/delta_generator"
test -x "$DELTA" && test -x "$HOST/bin/zip2zip" && test -x "$HOST/bin/care_map_generator"
test -s "$HOST/framework/signapk.jar" && test -s "$HOST/lib64/libconscrypt_openjdk_jni.so"
```

Set these shell variables to absolute paths first.

- REPO points to this repository.
- IMAGES points to the audited final-reference-tree directory.
- HOST points to the Android host output containing bin, framework and lib64. DELTA points to its delta_generator executable. Configure its shared-library search path if needed.
- WORK names a new output directory.
- PAYLOAD_KEY points to the protected RSA signing key in PEM format. OTA_KEY is the basename of the SignApk key pair with .pk8 and .x509.pem suffixes. Use the keys expected by the installed update engine and recovery respectively.
- PY_ANDROID points to py3-cmd.

Run the following in a shell that stops on failure.

```bash
set -euo pipefail
umask 077
bash "$REPO/tools/generate-full-payload.sh" "$DELTA" "$IMAGES" \
    "$REPO/manifests/stock-15640252-dynamic-partitions.txt" "$WORK"
cd "$WORK"
"$DELTA" --private_key="$PAYLOAD_KEY" --out_maximum_signature_size_file=sigsize
size=$(cat sigsize)
"$DELTA" --in_file=unsigned.bin --signature_size="$size" \
    --out_hash_file=payload.hash --out_metadata_hash_file=metadata.hash
for part in payload metadata; do
    openssl pkeyutl -sign -inkey "$PAYLOAD_KEY" -pkeyopt digest:sha256 \
        -in "$part.hash" -out "$part.sig"
done
"$DELTA" --in_file=unsigned.bin --signature_size="$size" \
    --payload_signature_file=payload.sig --metadata_signature_file=metadata.sig \
    --out_file=payload.bin
openssl pkey -in "$PAYLOAD_KEY" -pubout -out payload-public.pem
"$DELTA" --in_file=payload.bin --public_key=payload-public.pem
"$DELTA" --in_file=payload.bin --properties_file=payload_properties.txt
python3 "$REPO/tools/care-map-inputs.py" "$IMAGES" > care_map.txt
"$HOST/bin/care_map_generator" care_map.txt care_map.pb
python3 - <<'PY'
from zipfile import ZipFile
import shutil
with ZipFile("stage.zip", "x") as archive:
    for name in ("payload.bin", "payload_properties.txt", "care_map.pb"):
        with open(name, "rb") as source, archive.open(name, "w") as target:
            shutil.copyfileobj(source, target, 1024 * 1024)
PY
"$PY_ANDROID" "$REPO/tools/finalize-ab-ota.py" stage.zip metadata.pb \
    "$OTA_KEY" "$HOST" jarvis2-full-ota.zip
sha256sum jarvis2-full-ota.zip
```

Verify the outer signature against the recovery trust store and the payload public key against the one in the system image. Extract the final ZIP's payload into a fresh directory and run:

```bash
python3 "$REPO/tools/check-ota-images.py" "$IMAGES" "$EXTRACTED"
python3 "$REPO/tools/check-ota-services.py" "$EXTRACTED/system.img"
python3 "$REPO/tools/check-ota-build-identity.py" "$WORK/jarvis2-full-ota.zip" \
    "$EXTRACTED/system.img" "$EXPECTED_INCREMENTAL"
```

EXTRACTED is the independent extraction directory and EXPECTED_INCREMENTAL is the intended release build number. Repeat the care-map calculation on the extracted images and compare it to the ZIP entry. Finish the first-boot, snapshot merge and rollback checks on hardware before publishing an installation result. [Release checklist](RELEASE_CHECKLIST.md)
