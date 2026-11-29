# GKI kernel source correspondence

The retained compressed kernel payload is byte-identical to Google's certified
Android 14 GKI January 2026 release 1. This establishes a specific core-kernel
origin; it does not establish the origin or redistribution rights of the whole
stock firmware, vendor modules or device tree.

Google's [release table](https://source.android.com/docs/core/architecture/kernel/gki-android14-5_15-release-builds#january-2026-releases)
identifies version 5.15.196 and source revision
`3d26c188ef7e87e52ea1fa0092db760a55e2ae4c`. The
[annotated release tag](https://android.googlesource.com/kernel/common/+/refs/tags/android14-5.15-2026-01_r1)
also identifies build 14657224. The revision matches the embedded version string
in the retained kernel; the binary comparison below is stronger than that
version-string match alone.

## Executed comparison, 2026-11-24

Downloaded the official `gki-certified-boot-android14-5.15-2026-01_r1-lz4.zip`,
read its sole image member without extracting arbitrary paths, and used the
existing AOSP boot-image unpacker. Compared its kernel payload to the retained
input used by the ROM/recovery experiments:

| Input | Bytes | SHA256 |
| --- | ---: | --- |
| Google ZIP | 17,682,064 | `e349b953f0ab5dab0f026323938b1076047eee0e4e14e806829aba00b6947b16` |
| Google certified boot image | 53,477,376 | `cbe0cc3684dd723bf0c13d3ad90f146bf58074d507ea44419ab0e7fb5239e169` |
| Google and retained compressed kernel, independently hashed | 20,749,256 | `d9ef1096d33fe9f431f4d0cb54f5604a57f5f2fd41b2b86e7c9d499b1571dbae` |

The Google boot container is not the onn boot partition image. Only the kernel
payload equality is claimed. No downloaded image was installed or booted.

## Exact source/build pins

[kernel-gki-14657224.xml](../manifests/kernel-gki-14657224.xml) is the unmodified
public CI manifest, SHA256
`5e5ec3a1e82e9883da4e572132bad06114fe221808863f60b312fadde1351339`.
All 20 projects carry full commit revisions. Each commit's public Gitiles
metadata resolved to its expected revision. That is an availability check, not
an executed checkout, complete source delivery or local kernel rebuild.

The initial JDK metadata read was truncated by the local 256 KiB limit. A
bounded retry read the complete 325,826-byte response and verified its commit.
The ordinary branch manifest contains moving revisions; do not substitute it
for this CI manifest. The initial CI URL without `/raw/` returned HTML despite
HTTP 200 and was rejected as a manifest. Config/environment artifact guesses
returned 404; no missing build configuration is claimed recovered from them.

Use Google's [pinned-manifest source workflow](https://source.android.com/docs/core/architecture/kernel/gki-release-builds)
in a separate kernel checkout. Its exact common tree includes the GKI config,
Kbuild/Bazel files and license terms; the manifest also pins kernel/build and
toolchain projects. See [the scoped receipt](../manifests/kernel-gki-14657224-provenance.json)
for URLs and identities. A separate fresh workspace checked out all 20
projects at the pinned detached commits, verified Git object connectivity
and resolved all four manifest linkfiles. The pinned Clang and LLD binaries
report the versions recorded in the embedded configuration. The complete
local image comparison and vendor-module source review remain open.
[Source and configuration receipt](../manifests/kernel-gki-14657224-source-config.json)

The pinned Kleaf wrapper accepted `--config=release` with the CI manifest
and analyzed `//common:kernel_aarch64_dist`. The analysis loaded 56 packages
and configured 87,746 targets with zero build actions. A local build must
still reproduce the compressed and decoded kernel hashes.

## Build and compare the core kernel

Use a clean Git checkout of the pinned manifest. Set `kernel_src` to that
checkout and `preview_src` to the Jarvis2 source repository, both as absolute
paths. The active independent build uses the invocation below.

```bash
set -euo pipefail
umask 077
work=$(mktemp -d)
manifest="$preview_src/manifests/kernel-gki-14657224.xml"
printf '%s  %s\n' 5e5ec3a1e82e9883da4e572132bad06114fe221808863f60b312fadde1351339 \
  "$manifest" | sha256sum -c --strict -
cd "$kernel_src"
test "$(git -C common rev-parse HEAD)" = 3d26c188ef7e87e52ea1fa0092db760a55e2ae4c
test "$(git -C common show -s --format=%ct HEAD)" = 1767477160
export BUILD_NUMBER=14657224 SOURCE_DATE_EPOCH=1767477160 LC_ALL=C TZ=UTC
tools/bazel --batch --output_root="$work/bazel" --host_jvm_args=-Xmx2048m \
  run --config=release --repo_manifest="$manifest" --jobs=2 --make_jobs=2 \
  --local_ram_resources=4096 --loading_phase_threads=2 --symlink_prefix="$work/bazel-" \
  //common:kernel_aarch64_dist -- --dist_dir="$work/dist"
sh common/scripts/extract-ikconfig "$work/dist/Image" >"$work/dist.config"
cd "$work"
sha256sum -c --strict <<'JARVIS2_GKI_EXPECTED'
fa0e41460aee03c8c16ad4e21e94b90587286327f5ed32f35f7597066c279444  dist/Image
d9ef1096d33fe9f431f4d0cb54f5604a57f5f2fd41b2b86e7c9d499b1571dbae  dist/Image.lz4
01f6290d3728b6a034c0cca7102cab710ef4c3f324fe087d2cb108fad496d902  dist.config
JARVIS2_GKI_EXPECTED
```

During the local build, the generated 191,297-byte `.config` matched
the configuration extracted from the pinned stock image. The banner
assembled from `compile.h` and `utsrelease.h` appeared exactly once
in the stock image and had SHA-256
`034badd7849f251f8b2bcd909e176d9dab9853773ffe54245e055f814c5745f0`.
It contains the expected kernel release, compiler identity and UTC
timestamp. The complete `Image` and `Image.lz4` checks require a
finished link.

The `--local_ram_resources` value informs Bazel's scheduler. The full
LTO link in this build reached nearly 11 GiB of resident memory by itself.
Allow enough memory for the linker, the Bazel JVM and any jobs running
on the same host.

### Compare against the Google CI artifacts

[Google CI build 14657224](https://ci.android.com/builds/submitted/14657224/kernel_aarch64/latest)
provides the reference ELF, symbol map and exported symbol versions.
These were downloaded from that build and verified locally.

| Artifact | SHA-256 |
| --- | --- |
| `vmlinux` | `6db29e3e9b09c8f96e4e6654803603f24599b371fabf59a394db5ec249b92101` |
| `System.map` | `23f92dba39e3678b9b549835b87d5acae36572f444be29e86dd7876ee37dc4d1` |
| `vmlinux.symvers` | `831dfa48be042a2ea541cae9549776d827ee0562967c2058556e233a9da7309d` |

Running the pinned Kbuild object-copy and LZ4 commands on the Google
ELF reproduced both the decoded and compressed stock payloads. The
pinned `mksysmap` script also reproduced the complete Google symbol
map using the same ELF.

The reference image's embedded module-signing certificate is 1,357
bytes, with SHA-256
`8ca0310f67330b77b46be1d85a4911f2e96bdac32bec27ab99bc4a8104bfe869`.
The local build generated a different public key and compiled its
certificate into the linker input. The final comparison must account
for this known build-time input and check for any further differences.

Place `Image`, `Image.lz4`, `System.map` and `vmlinux.symvers` in each
directory, then run the comparator from the preview source checkout with
`lz4` installed.

```bash
python3 tools/compare-gki-build.py --reference "$reference_dir" --rebuilt "$rebuilt_dir"
```

The comparator checks the reference hashes and verifies that each LZ4
stream decodes to its accompanying image. It reports the four artifact
hashes and identifies differences within the embedded signing certificate.
A certificate-only result applies to the decoded image. The comparison exits
with 0 for four exact matches, 1 for valid artifacts with differences, or
2 for invalid inputs. The report covers byte comparison. Booting the
rebuilt kernel and loading the stock vendor modules require separate tests.

## Recover the exact embedded kernel configuration

The verified stock OTA's `boot.img` and Google's certified boot image both
yield the same 191,297-byte, 7,035-line configuration. It identifies ARM64,
Clang and LLD 17.0.2 from Android toolchain build 10087095 (`r487747c`),
and full Clang LTO. The embedded kernel banner time also agrees with the
pinned common-kernel commit time, `1767477160` in Unix seconds. These are
observed settings for the GKI core.

Set `kernel_src` to the absolute path of the pinned checkout and
`stock` to the absolute path of the verified [stock OTA extraction](STOCK_FOUNDATION.md).
With Python 3 and LZ4 installed, run:

```bash
set -euo pipefail
umask 077
work=$(mktemp -d)
python3 "$kernel_src/tools/mkbootimg/unpack_bootimg.py" \
  --boot_img "$stock/boot.img" --out "$work"
printf '%s  %s\n' d9ef1096d33fe9f431f4d0cb54f5604a57f5f2fd41b2b86e7c9d499b1571dbae \
  "$work/kernel" | sha256sum -c --strict -
lz4 -d -q "$work/kernel" "$work/Image"
sh "$kernel_src/common/scripts/extract-ikconfig" "$work/Image" > "$work/gki.config"
printf '%s  %s\n' 01f6290d3728b6a034c0cca7102cab710ef4c3f324fe087d2cb108fad496d902 \
  "$work/gki.config" | sha256sum -c --strict -
```

The extracted configuration identifies the settings of the shipped core.
A compiling checkout and a comparison with a locally rebuilt image are
separate verification steps.

## Recreate the core source companion

The private trial delivery includes a source archive with all ten source
projects from the pinned manifest, the matching kernel configuration and
their build scripts and licenses. It keeps the ten prebuilt tool projects
available through the CI manifest. The archive was generated twice with
identical bytes, and every tracked source blob was read back against Git.

Set `kernel_src` to the pinned Git checkout, `preview_src` to this project
checkout, and `gki_config` to the configuration recovered above. Use Git,
GNU tar and gzip, and run the following in Bash. The producing tools were
Git 2.47.3, GNU tar 1.35 and gzip 1.13.

```bash
set -euo pipefail
umask 077
export LC_ALL=C TZ=UTC GIT_OPTIONAL_LOCKS=0
work=$(mktemp -d)
cd "$work"
prefix=gki-14657224
proof=kernel-gki-14657224-source-config.json
mkdir -m 700 "$prefix"
cp "$preview_src/docs/GKI_SOURCE_COMPANION.md" "$prefix/README.md"
cp "$preview_src/manifests/kernel-gki-14657224.xml" "$prefix/"
git -C "$preview_src" show "d9142c345f9349a1f97cfeb3aa775da3770b1d47:manifests/$proof" >"$prefix/$proof"
cp "$gki_config" "$prefix/gki.config"
printf '%s  %s\n' \
  5e5ec3a1e82e9883da4e572132bad06114fe221808863f60b312fadde1351339 "$prefix/kernel-gki-14657224.xml" \
  01f6290d3728b6a034c0cca7102cab710ef4c3f324fe087d2cb108fad496d902 "$prefix/gki.config" \
  | sha256sum -c --strict -
python3 - "$prefix/$proof" <<'JARVIS2_GKI_PROJECTS' >projects.tsv
import json
import sys
with open(sys.argv[1]) as f:
    source = [p for p in json.load(f)["verified_projects"] if not p["path"].startswith("prebuilts/")]
assert len(source) == 10
for p in sorted(source, key=lambda item: item["path"]):
    print(p["path"], p["revision"], p["tree"], sep="\t")
JARVIS2_GKI_PROJECTS
tar --format=ustar --sort=name --mtime=@1767477160 --mode='u=rwX,go=rX' \
  --owner=0 --group=0 --numeric-owner -cf source.tar "$prefix"
while IFS=$'\t' read -r path revision tree; do
  project="$kernel_src/$path"
  test "$(git -C "$project" rev-parse HEAD)" = "$revision"
  test "$(git -C "$project" rev-parse 'HEAD^{tree}')" = "$tree"
  git -C "$project" -c tar.umask=0002 archive --format=tar \
    --prefix="$prefix/$path/" "$revision" >project.tar
  tar -Af source.tar project.tar
done <projects.tsv
gzip -n -5 -c source.tar >gki-14657224-source.tar.gz
printf '%s  %s\n' bd32e56bf00b630e29ac79ec398622781c244375ead25066d2d22f6d5be118ed \
  gki-14657224-source.tar.gz | sha256sum -c --strict -
printf '%s\n' "$work/gki-14657224-source.tar.gz"
```

## Stock kernel modules and vendor source boundary

All 15 signed ARM64 modules in the verified stock `system_dlkm` match
Google's build 14657224 staging archive byte for byte, including their
signatures. The Google archive contains 58 distinct module names in flat
and directory-preserving layouts. These stock modules share the core GKI
release and its pinned source manifest.
[Google GKI module staging archive](https://ci.android.com/builds/submitted/14657224/kernel_aarch64/latest/raw/system_dlkm_staging_archive.tar.gz)
[Module inventory and image pins](../manifests/15640252-stock-module-provenance.json)

The public certificate extracted from the stock GKI verified the
detached signatures on all 15 exact modules. The locally generated
certificate failed all 15 checks, and changing one byte of the signed
content failed with the stock certificate. These are offline signature
checks. Kernel module loading and vendor-module compatibility remain
separate tests.

The same OTA has 108 vendor modules in `vendor_dlkm` and 52 in the
`vendor_boot` platform ramdisk. Two files appear byte-for-byte in both
places, giving 158 distinct vendor-side files. The Google archive has none
of their names. The embedded module declarations include GPL-family strings
on 155 distinct files and Amlogic-specific strings on three. These strings
describe the observed ELF metadata. The vendor corresponding source and
redistribution review remain open.

The exact signed Recovery trial reconstructs the platform ramdisk from the
recipient's verified stock OTA. Preflight preserved that ramdisk byte for
byte, including all 52 modules. The trial ROM ZIP carries no stock boot,
vendor boot or module partition image.
[Local Recovery reconstruction](CANDIDATE_INSTALLATION.md#reproduce-the-private-recovery-shell-trial)

### Stock module symbol versions

Re-extracted the three stock module sets and verified every module hash
against the inventory. All 173 distinct files contain an ARM64
`__versions` table and share the GKI module-feature suffix in
`vermagic`. In the pinned Linux source, the versioned module check
skips the kernel release prefix and compares that suffix.
[Pinned module loader](https://android.googlesource.com/kernel/common/+/3d26c188ef7e87e52ea1fa0092db760a55e2ae4c/kernel/module.c#1317)

The 16,329 import records have matching CRCs in the audited artifacts.
Of those, 11,698 match the published GKI exports and 4,631 match CRC
relocations in stock peer modules. One `media_sync.ko` import has
two matching providers. The stock `modules.dep` names
`amlogic-dvb-demux.ko` as its dependency. Six Bluetooth USB export CRC
relocations refer to undefined symbols and have no consumers in this
inventory. This is a static check. Runtime load order, module loading
and vendor source review remain separate.
[Module ABI receipt](../manifests/15640252-module-abi.json)

A read-only USB ADB capture of the running `f38` engineering build on slot A
found all 15 stock GKI and 52 platform-ramdisk names loaded.
Comparing against ELF `.modinfo` names accounted for 149 of the 150 loaded
modules. The stock `mali.ko` uses the internal name `mali_kbase`.
The loaded Dolby Vision module `dovi_s7d_5_15_stb26` is outside those three
module sets. A second read-only USB capture read all 108 files on
the mounted read-only `vendor_dlkm`. Every module hash, `modules.dep` and
`modules.load` matched the pinned stock extraction. The loaded module list
includes both `media_sync` and its stock dependency `amlogic_dvb_demux`.
The ordinary shell was denied access to `system_dlkm` files. This covers
loaded names and mounted vendor files on the engineering build. The exact
release candidate's boot and recovery tests remain pending.
[Read-only module capture](../manifests/f38-live-module-names.json)

The mounted OEM filesystem supplied a stock match for the remaining name.
Its `/oem/overlay/dovi.ko` and `/oem/firmware/dovi_fw.bin` matched files
extracted with `debugfs` from the verified `15640252` OEM image. The module
declares the internal name `dovi_s7d_5_15_stb26` and license string `AML`.
Thirteen of its 17 versioned imports matched the pinned GKI exports and
four matched its two declared vendor dependencies. All 150 loaded names
now have stock matches. This comparison verifies names, mounted bytes and
ABI metadata. The OEM files' redistribution rights and the actual runtime
load path remain unverified.
[OEM readback and ABI receipt](../manifests/f38-live-module-names.json)

Reproduce the ABI check with the verified stock extraction, the pinned
kernel checkout and the Jarvis2 source repository. The commands below
assume Bash, curl, GNU cpio and `fsck.erofs`. Run extraction as an
ordinary host user in a fresh scratch directory.

```bash
set -euo pipefail
umask 077
work=$(mktemp -d)
curl --fail --location --output "$work/vmlinux.symvers" \
  'https://ci.android.com/builds/submitted/14657224/kernel_aarch64/latest/raw/vmlinux.symvers'
mkdir "$work/system_dlkm" "$work/vendor_dlkm" "$work/vendor_boot_platform_ramdisk"
for image in system_dlkm vendor_dlkm; do
  fsck.erofs --extract="$work/$image" "$stock/$image.img"
done
python3 "$kernel_src/tools/mkbootimg/unpack_bootimg.py" \
  --boot_img "$stock/vendor_boot.img" --out "$work/vendor-boot"
(
  cd "$work/vendor_boot_platform_ramdisk"
  "$kernel_src/prebuilts/kernel-build-tools/linux-x86/bin/lz4" \
    -d -q -c "$work/vendor-boot/vendor_ramdisk00" \
    | cpio --quiet -id --no-absolute-filenames --no-preserve-owner '*.ko'
)
python3 "$preview_src/tools/verify-stock-module-abi.py" "$work" "$work/vmlinux.symvers"
```

The verifier checks the pinned symbol table, module hashes, the
duplicate provider and the total number of matching import CRCs.

To verify the 15 GKI module matches, use the `system_dlkm.img` from
the verified [stock OTA extraction](STOCK_FOUNDATION.md). Set `stock` to the
absolute path of that extraction. Use Bash, Python 3, curl and EROFS tools.

```bash
set -euo pipefail
umask 077
work=$(mktemp -d)
archive="$work/system_dlkm_staging_archive.tar.gz"
curl --fail --location --output "$archive" \
  'https://ci.android.com/builds/submitted/14657224/kernel_aarch64/latest/raw/system_dlkm_staging_archive.tar.gz'
printf '%s  %s\n' 8ee19e9b6ec5915df1f97748ab039762a05705dccd6e848bf3c3f3a3842429bd \
  "$archive" | sha256sum -c --strict -
mkdir "$work/stock"
fsck.erofs --extract="$work/stock" "$stock/system_dlkm.img"
python3 - "$archive" "$work/stock" <<'JARVIS2_GKI_MODULES'
from hashlib import sha256
from pathlib import Path, PurePosixPath
import sys
import tarfile

archive, stock = map(Path, sys.argv[1:])
published = {}
with tarfile.open(archive, "r:gz") as tar:
    for member in tar:
        path = PurePosixPath(member.name)
        if member.isfile() and path.parent == PurePosixPath("flatten/lib/modules") and path.suffix == ".ko":
            assert path.name not in published
            published[path.name] = sha256(tar.extractfile(member).read()).digest()
local = [p for p in stock.rglob("*.ko") if p.is_file() and not p.is_symlink()]
assert len(published) == 58 and len(local) == 15
for p in sorted(local):
    assert sha256(p.read_bytes()).digest() == published[p.name], p.name
    print(f"{p.name}: OK")
JARVIS2_GKI_MODULES
```

## Remaining distribution gates

- The stock system, system_ext, product, vendor and ODM notice archives
  list 2,670 distinct paths across the five partitions. They contain
  no kernel-module path or link identifying the exact vendor source.
  Direct public commit lookups also failed to resolve the two vendor
  revision prefixes embedded in module metadata. The controls resolved in
  each queried repository. The additional driver checks include Hardkernel's
  S7D branch for the ODROID-C5, CoreELEC's 5.15.196 driver branch, and the
  Amlogic-Lineage VIM driver fork. Each branch resolved to a full commit
  SHA and both Jarvis2 revision lookups returned “No commit found.”
  The manufacturer's source delivery remains unverified.
  [Vendor source search receipt](../manifests/15640252-vendor-source-search.json)
  · [ODROID driver tree](https://github.com/hardkernel/kernel_common_drivers/commit/c144d0600360a887926aaecec83f3d68c16ae776)
  · [CoreELEC driver tree](https://github.com/CoreELEC/common_drivers/commit/65ce064f74b308376b6379d9fae23659842df0f4)
  · [Amlogic-Lineage driver tree](https://github.com/Amlogic-Lineage/common_drivers/commit/9215501e6a5bca89d29e66c2a5036ff155600f98)
- Exact source and build recipes for the retained vendor modules are still
  unestablished. Their different vermagic cannot be resolved by assuming the
  generic kernel source includes them.
- A related public Amlogic source tree is useful for comparison, but its GPIO/
  Ethernet extensions differ from the shipped instructions. It is not evidence
  of exact correspondence for these module binaries.
- Device-tree source, firmware/vendor/HAL rights, notices and the final package
  still need their own review. The experimental DTS replacement remains excluded.
- The full public ROM release remains gated by installation/recovery, stability,
  corresponding-source delivery and rights checks. This finding does not clear
  those gates or authorize a binary publication.
