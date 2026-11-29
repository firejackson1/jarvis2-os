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
report the versions recorded in the embedded configuration. Local compilation
and corresponding-source delivery remain open.
[Source and configuration receipt](../manifests/kernel-gki-14657224-source-config.json)

The pinned Kleaf wrapper accepted `--config=release` with the CI manifest
and analyzed `//common:kernel_aarch64_dist`. The analysis loaded 56 packages
and configured 87,746 targets with zero build actions. A local build must
still reproduce the compressed and decoded kernel hashes.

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
