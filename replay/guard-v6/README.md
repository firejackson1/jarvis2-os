# Guard v6 offline replay

This source fixture reproduces the unsigned RAM image previously used for the
Jarvis2 slot A installer and restore dry runs. The running image guards internal
eMMC read-only before Android init. Use the pinned firmware and verify live device
identity independently before any separately authorized RAM launch. This procedure
performs host-only preparation.

## Build the native inputs

Use the frozen Android 17 checkout and build identity in
[the native recovery checkpoint](../../docs/BUILD_CHECKPOINT.md). Build with
the normal `out` path. Save the native `ramdisk-recovery.cpio`, which must
match SHA-256 `de1c94c471ce1c8ec87ebdcf166e52444d8f6aa260ca18a18ccc776cf027bc4e`.
Use its generated libraries and headers for the UI compile below.

Set `repo` to the absolute path of this checkout and `android` to a disposable
checkout of the pinned Android tree. After saving the native CPIO, stage the
historical UI sources in that disposable checkout and run the four saved
Soong edges from its root.

```bash
set -euo pipefail
fixture="$repo/replay/guard-v6"
cd "$android"
device=device/onn/jarvis2_recovery/recovery
cp "$fixture/recovery/recovery_ui.cpp" "$fixture/recovery/lcars_menu.h" "$device/"
cp "$repo/recovery/button_mapping.h" "$repo/recovery/lcars_layout.h" "$device/"
prebuilts/build-tools/linux-x86/bin/ninja -j1 -f "$fixture/four-edge-ui.ninja" \
  out/jarvis2-recovery-overlay-v6/librecovery_ui_ext.so
printf '%s  %s\n' e13c096a43827bae931c95b883d3d80f5a8327f7e68e4ce2a728d91b770b81fc \
  out/jarvis2-recovery-overlay-v6/librecovery_ui_ext.so | sha256sum -c -
```

## Derive stock inputs

Set `stock` to the raw extraction of the pinned 15640252 full stock OTA,
`android_tools` to the pinned AOSP host tools directory, and `work` to an
empty, private host workspace. Use the [stock extraction process](https://github.com/firejackson1/jarvis2-os/blob/1b28bf1861773e3f1c43f4c81f959d4d47676094/docs/STOCK_FOUNDATION.md)
to obtain the official inputs. The template contains only a placeholder as its
ramdisk. Keep it as an offline reference for the packer.

```bash
set -euo pipefail
cd "$work"
printf '%s  %s\n' \
  3019140bb97cc167d244b72d9d048a21f5b06876ad2a8f39c755198259bf29f2 "$stock/boot.img" \
  c017791c8e52678595a03b902237dcb15a4e8adeb3d35fdb2232838750e4233a "$stock/vendor_boot.img" \
  | sha256sum -c -
"$android_tools/unpack_bootimg" --boot_img "$stock/boot.img" --out stock-boot
"$android_tools/unpack_bootimg" --boot_img "$stock/vendor_boot.img" --out stock-vendor
sha256sum -c <<'PAYLOADS'
d9ef1096d33fe9f431f4d0cb54f5604a57f5f2fd41b2b86e7c9d499b1571dbae  stock-boot/kernel
1542247558722727962aadeb648c855845cd1f9e5c391c70658650a0c92cca2d  stock-vendor/dtb
PAYLOADS
printf '%s\n' 'Jarvis2 offline header template' > placeholder
"$android_tools/mkbootimg" --header_version 2 --pagesize 2048 --base 0 \
  --kernel_offset 0x02080000 --ramdisk_offset 0x01000000 --second_offset 0 \
  --tags_offset 0x100 --dtb_offset 0x01f00000 --board jarvis2 \
  --cmdline 'rdinit=/ramboot-init panic=5' --kernel stock-boot/kernel \
  --dtb stock-vendor/dtb --ramdisk placeholder --output template.img
printf '%s  %s\n' 9add2ed8bb2a950b60d34ec850e49f02c1e2ce09e8f159ee06bf6c6fb688eec5 template.img \
  | sha256sum -c -

set -euo pipefail
lz4 -dc stock-vendor/vendor_ramdisk00 > platform.cpio
printf '%s  %s\n' 36fda92af1e6f3294c0f3e1ace3fef5c42f1a48b55f71bde8d5304c264218f64 platform.cpio \
  | sha256sum -c -
```

## Extract the utility runtime

Run this in the same private workspace. The pinned packages supply the exact
runtime inputs. The commands extract only the required members.
[BusyBox packaging](https://github.com/alpinelinux/aports/tree/c3ef5d10e6ef6528852c51f0564963e2f8c1be19/main/busybox) · [musl packaging](https://github.com/alpinelinux/aports/tree/8f79d39391b46d6dbf1800fb68b8212a21d5ee2e/main/musl)

```bash
set -euo pipefail
mirror=https://dl-cdn.alpinelinux.org/alpine/v3.24/main/aarch64
curl -fLsS "$mirror/busybox-1.37.0-r31.apk" -o busybox-1.37.0-r31.apk
curl -fLsS "$mirror/musl-1.2.6-r3.apk" -o musl-1.2.6-r3.apk
sha256sum -c <<'PACKAGES'
18e3490a6f024004b2b13dd4b54bd50ccd82894938023b2d4eab389a4edcba70  busybox-1.37.0-r31.apk
2e17864102278d9049c3a56f1bceed9e8cf287065617e579325123443daed8a5  musl-1.2.6-r3.apk
PACKAGES
tar --ignore-zeros -xOzf busybox-1.37.0-r31.apk bin/busybox > busybox
tar --ignore-zeros -xOzf musl-1.2.6-r3.apk lib/ld-musl-aarch64.so.1 > musl_loader
sha256sum -c <<'UTILITIES'
97d52efa149563c8d886e3670e2496d4140d3c54138017afd3a105e0397fae2e  busybox
53282acc2be8a08a9fdcf880334bf35bbfd0a13862b7f3616be3919fcda11793  musl_loader
UTILITIES
```

## Assemble and pack slot A

Set `native_cpio` to the saved native CPIO and `ui` to the rebuilt plug-in.
Use Python 3.13.5 with zlib 1.3.1. The numeric inventory below is the exact
historical layout input for this offline replay. For a live test the
identified device's layout must be verified separately. The slot argument
below recreates the observed slot A image.

```bash
set -euo pipefail
cd "$work"
mkdir -p assembly-source/tools assembly-source/ramboot
for name in assemble_ramdisk.py prepare_ramdisk.py audit-ramdisk.py; do
  cp "$repo/tools/$name" assembly-source/tools/
done
cp "$repo/ramboot/init.hardware.rc" assembly-source/ramboot/
cp "$repo"/replay/guard-v6/ramboot/* assembly-source/ramboot/
seq 1 31 > mmc.partitions
python3 - "$native_cpio" "$ui" <<'PREPARE'
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

def digest(data):
    return hashlib.sha256(data).hexdigest()

def checked(path, expected):
    data = Path(path).read_bytes()
    if digest(data) != expected:
        raise ValueError(f"Unexpected SHA-256 for {path}")
    return data

sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location(
    "prepare", "assembly-source/tools/prepare_ramdisk.py")
tool = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tool)
native = checked(sys.argv[1], "de1c94c471ce1c8ec87ebdcf166e52444d8f6aa260ca18a18ccc776cf027bc4e")
ui = checked(sys.argv[2], "e13c096a43827bae931c95b883d3d80f5a8327f7e68e4ce2a728d91b770b81fc")
name = "system/lib64/librecovery_ui_ext.so"
entries = tool.AUDIT.parse_cpio(native)
start, end = tool.original(entries[name])["record_span"]
updated = native[:start] + tool.replace_payload(native[start:end], ui) + native[end:]
diagnostic, _ = tool.prepare(updated, "654c2e467f2ce12774ff0d6bb4a1dc033c139bdfba354bcbbcb6f0302580d041")
with Path("diagnostic.cpio").open("xb") as out:
    out.write(diagnostic)

inputs = {"kernel_release": "5.15.196-android14-11-g3d26c188ef7e-ab14657224"}
for name, path, pin in [
    ("busybox", "busybox", "97d52efa149563c8d886e3670e2496d4140d3c54138017afd3a105e0397fae2e"),
    ("musl_loader", "musl_loader", "53282acc2be8a08a9fdcf880334bf35bbfd0a13862b7f3616be3919fcda11793"),
    ("platform_cpio", "platform.cpio", "36fda92af1e6f3294c0f3e1ace3fef5c42f1a48b55f71bde8d5304c264218f64"),
    ("mmc_partitions", "mmc.partitions", "df63c2a139e620603fed9fb87b69b4cbcec41f4f0d3c65b7f48f544d86b7bddc"),
]:
    checked(path, pin)
    inputs[name] = {"path": str(Path(path).resolve()), "sha256": pin}
Path("inputs.json").write_text(json.dumps(inputs))
PREPARE
python3 assembly-source/tools/assemble_ramdisk.py --diagnostic-cpio diagnostic.cpio \
  --expected-input-sha256 cdb0b987765a81d0807a1e95a864adab8728b6c2fbb295c34e99e762796c4559 \
  --inputs inputs.json --output guarded
python3 - <<'COMPRESS'
import gzip
from pathlib import Path

with Path("guarded.cpio.gz").open("xb") as out:
    with gzip.GzipFile(filename="", mode="wb", fileobj=out, compresslevel=9, mtime=0) as stream:
        stream.write(Path("guarded/guarded.cpio").read_bytes())
COMPRESS
cat > bindings.json <<'BINDINGS'
{
  "reference_boot": "9add2ed8bb2a950b60d34ec850e49f02c1e2ce09e8f159ee06bf6c6fb688eec5",
  "ramdisk": "16031f0c2271a62a0f7ea90155192ef1fbe5c41f0c04f1b67647c41a396bd7ca",
  "kernel": "d9ef1096d33fe9f431f4d0cb54f5604a57f5f2fd41b2b86e7c9d499b1571dbae",
  "dtb": "1542247558722727962aadeb648c855845cd1f9e5c391c70658650a0c92cca2d"
}
BINDINGS
python3 "$repo/tools/pack_ramboot.py" --android-tools "$android_tools" \
  --reference-boot template.img --ramdisk guarded.cpio.gz --bindings bindings.json \
  --output packed --hdmi-recovery-mode --internal-mmc-aliases --fastboot-current-slot a
printf '%s  %s\n' b5b15daaa93b43e6f5102349ca9099e7b622b99a100cde82825f93a90c24892b \
  packed/ramboot-unsigned.img | sha256sum -c -
```

This reproduces the exact bytes of the read-only RAM fixture. The native
ROM, production-key LCARS vendor boot, and writable install and restore
qualification are separate from this replay.

## Build the ARM64 device-mapper helper

The RAM dry run used a separate ARM64 `dmctl` linked against the same
recovery output. Set `out` to that absolute output directory and `work` to
an empty private directory. Run the following from the pinned Android source
root. The resulting file is a helper input for the dry run.

```bash
set -euo pipefail
clang=prebuilts/clang/host/linux-x86/clang-r584948b/bin/clang++
fs=system/fs/fs_mgr
lib="$out/target/product/jarvis2_recovery/recovery/root/system/lib64"
crt="$out/soong/.intermediates/bionic/libc"
"$clang" --target=aarch64-linux-android36 -std=gnu++20 -O2 -fPIE \
  -nostdlibinc -nostdinc++ \
  -isystem external/libcxx/include -isystem bionic/libc/include \
  -isystem bionic/libc/kernel/uapi -isystem bionic/libc/kernel/uapi/asm-arm64 \
  -isystem bionic/libc/kernel/android/uapi \
  -Isystem/libbase/include -Isystem/logging/liblog/include \
  -I"$fs/include" -I"$fs/libdm/include" -I"$fs/liblp/include" -I"$fs/libfstab/include" \
  -c "$fs/tools/dmctl.cpp" -o "$work/dmctl.o"
"$clang" --target=aarch64-linux-android36 -fuse-ld=lld -nostdlib -pie \
  -Wl,--dynamic-linker=/system/bin/linker64,-z,relro,-z,now,-z,max-page-size=16384 \
  "$crt/crtbegin_dynamic/android_recovery_arm64_armv8-a/crtbegin_dynamic.o" \
  "$work/dmctl.o" -L"$lib" -Wl,-rpath-link,"$lib" \
  -lfs_mgr -llp -lcrypto_utils -lbase -llog -lc++ -lc -lm -ldl \
  "$crt/crtend_android/android_recovery_arm64_armv8-a/crtend_android.o" \
  -o "$work/dmctl"
printf '%s  %s\n' 9f19336e3c34683bf8bb67703976289212a4940183d0e92850f523371b8a4251 \
  "$work/dmctl" | sha256sum -c -
```
