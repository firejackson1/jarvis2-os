#!/usr/bin/env bash
# Rebuild the offline Jarvis2 candidate vendor_boot image.
# Arguments: Android tree, recovery source tree, previous LCARS image, fresh work directory.
set -euo pipefail
umask 077
recipe=$(cd "$(dirname "$0")" && pwd)
android=$(realpath "${1:?Android tree}")
recovery=$(realpath "${2:?LCARS recovery source}")
image=$(realpath "${3:?previous LCARS vendor_boot.img}")
mkdir "${4:?fresh work directory}"
cd "$4"
bin="$android/out/host/linux-x86/bin"
echo "7df1bbf2fb35570354c88203c8e3f7d874d2fa313f0c2fe201f29d1cfd08c341  $image" | sha256sum -c -
"$bin/unpack_bootimg" --boot_img "$image" --out unpacked >/dev/null
lz4 -dc unpacked/vendor-ramdisk-by-name/ramdisk_recovery > baseline.cpio
python3 "$recipe/build-recovery-trust.py" baseline.cpio "$recipe/../sideload-verification/release-cert.pem" candidate.cpio
lz4 -l -12 -q candidate.cpio recovery.lz4
python3 "$recovery/tools/repack.py" --android-tree "$android" --stock-vendor-boot "$image" --recovery-ramdisk recovery.lz4 --output repacked
cp repacked/vendor_boot-unsigned.img vendor_boot.img
"$bin/avbtool" add_hash_footer --image vendor_boot.img --partition_name vendor_boot \
  --partition_size 67108864 --hash_algorithm sha256 \
  --salt 9c36d1cb9303ad93fda0f340d31b24ccf8892ee3a1d9198bb6b94acf0772d625 \
  --internal_release_string "avbtool 1.2.0" \
  --prop com.android.build.vendor_boot.fingerprint:onn/jarvis2/jarvis2:14/URO3.260203.035.A1/15640252:user/release-keys
"$bin/avbtool" verify_image --image vendor_boot.img
echo 'c188e956c813c042ba9c9ce1eaa6a49f4e1fa6933a2ba1492214f8e41956066e  vendor_boot.img' | sha256sum -c -
