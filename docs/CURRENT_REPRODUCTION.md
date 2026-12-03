# Build the neutral Jarvis2 developer preview

The recipe below reproduces the earlier neutral build. The replacement OTA candidate uses build number `jarvis2.148a63dfe989.ota1`, the `lineage_jarvis2-ap2a-user` target, and the same pinned timestamp `1795601128`. It also adds `update_engine`, `update_verifier`, and custom boot artwork. The earlier build's archive hashes apply only to its original inputs. A second compile from the same pinned checkout with fresh output, temporary, and Go cache directories reproduced the complete 1,233,825,512-byte unsigned OTA1 target-files archive byte for byte. The strict userspace SELinux policy archive also matched (SHA-256 `e8c90272e38441d58110d8dd75cca51ad1e543b397234176fe9a7c309cef8791`). A fresh source sync by another builder and a recovery installation of the signed candidate remain unverified.

For the `ota1` device checkout, start from the device revision below and use `device.mk` from commit `37bb0f4f0dca74a20b36945c3cb8f87b9e21ee7d`. Its Git blob ID is `488e8f81fe815f17494827837b463e490a9f820a`. The staged build supplies the custom animation separately at `prebuilts/bootanimation.zip`. Its SHA-256 is `87e2aa9ceda3fc1fdbf787dad06687eedc12efeca6a0046d3a76a68f6d03ad50`. These identifiers let you check both inputs independently of the finished ROM.

### Compile the ota1 target files and packaging tools

After preparing the pinned and patched checkout, staging the device configuration and animation above, and selecting fresh output and Go cache directories, run this from the Android checkout in Bash. The producing host used eight jobs.

```bash
set -e
export GOMAXPROCS=8 GOMEMLIMIT=12GiB
export BUILD_NUMBER=jarvis2.148a63dfe989.ota1
export BUILD_DATETIME=1795601128 SOURCE_DATE_EPOCH=1795601128
export BUILD_USERNAME=jarvis2 BUILD_HOSTNAME=builder LINEAGE_BUILDTYPE=UNOFFICIAL
export LINEAGE_BUILD_DATE=20261128 LC_ALL=C TZ=UTC
source build/envsetup.sh
lunch lineage_jarvis2-ap2a-user
test "$TARGET_BUILD_VARIANT" = user
test "$TARGET_PRODUCT" = lineage_jarvis2
test "$(get_build_var LINEAGE_VERSION)" = 21.0-20261128-UNOFFICIAL-jarvis2
m -j8 sign_target_files_apks ota_from_target_files care_map_generator zip2zip delta_generator target-files-package
```

Compare the unsigned target-files archive against the first digest below before signing. See [full OTA packaging](FULL_OTA_PACKAGING.md) for payload generation and outer ZIP signing. Repeating outer ZIP signing from the same staged inputs and project keys reproduced both final ZIPs byte for byte.

## Private OTA candidate verification

| Artifact | SHA-256 |
| --- | --- |
| Unsigned native target files | `8538097464c47db78d691802a9504e37854eff5b2a9b17487f274ff68b12ed4c` |
| Signed target files | `1e4aec26d035bcafff32dfeaf297fad8702530a8a3cf25fd106bdc6a196edbf8` |
| Vanilla full OTA ZIP | `10836db9ed2c1f1d8d1aeb3849f4a89f566f7dd27e57887c97eb071e9a282f44` |
| GApps full OTA ZIP | `12a21ef7240038e1ed160bd050ded547c62949b889bee853ecbac7bc27576f3c` |

Both ZIPs passed whole-file signature verification with the project certificate. Independent extraction recovered all 16 expected images from each ZIP. Their sizes and hashes matched the corresponding assemblies, including the LCARS recovery image. Each extracted system supplied the certificate that verified its payload. Both extracted builds matched the OTA identity, contained the two OTA services and their init declarations, and reproduced the packaged care map.

For a first installation from stock build `15640252`, the recovery that receives the sideload must already trust the project release certificate. In a host test, Android’s recovery verifier rejected both final ZIPs with the OEM-only certificate store extracted from stock recovery and accepted both with the certificate store from the bundled LCARS ramdisk. The recovery carried inside an OTA takes effect after the receiving recovery verifies the package. Launching a trusted recovery and completing that first installation on hardware remain open tests.

The package audit covered 103 standalone APKs, 23 embedded APKs and 31 APEX modules in the signed base. Recovery installation, first boot, snapshot merge and rollback on hardware remain pending for these exact ZIPs. Binary publication and independent reproduction of this candidate remain open.

## Earlier neutral build

Use device source `148a63dfe989245d725b7a56e660e35faa5c9998` for the
`jarvis2.148a63dfe989` build. The producing build reused the prepared output
tree from `cb9334e` and regenerated the three userspace partitions. The recipe
below starts with fresh output and uses locally supplied signing keys. An
independent build and archive comparison have completed for the original
nine patches. The subsequent source replay with the date and ProtoLog pins
matched the expected public-manifest archive byte for byte.
[Native reproduction evidence](../manifests/148a63d-corrected-native-reproduction.json)

The older [neutral r2 receipt](../manifests/current-neutral-artwork.json)
covers `cb9334e`, whose product and system_ext identities were stale. The
current candidate's build and archive digests are recorded below.

## Build host and input inventory

The producing x86-64 build root used Debian 13.8. The
[package inventory](../manifests/148a63d-build-root-packages.tsv)
contains all 282 package names and versions recorded for that root.
Compare it inside the intended build root.

```bash
set -euo pipefail
inventory=/path/to/jarvis2-os/manifests/148a63d-build-root-packages.tsv
diff -u <(LC_ALL=C sort "$inventory") \
  <(dpkg-query -W -f='${binary:Package}\t${Version}\n' | LC_ALL=C sort)
```

The [build input checksums](../manifests/148a63d-build-inputs.sha256) cover
the 13 raw stock images, two controlled launcher inputs, animation
generator, and the Android-host `fsck.erofs` and its matching
`libc++.so`. Verify each input from the staging directory with
`sha256sum -c /path/to/jarvis2-os/manifests/148a63d-build-inputs.sha256`.
For exact tool matching, use the Android host outputs `bin/fsck.erofs`
and `lib64/libc++.so` and preserve that layout. The stock-image
preparation instructions below also support an EROFS-capable distribution
tool. The producing tree independently matched all 18 checksums and all
282 package versions.

For a chroot build with a read-only root, give the build user a private,
writable, executable `/tmp` mount. Jar Jar creates temporary files there
and the Room annotation processor loads its SQLite library from there.
The pinned JDK still used `/tmp` when the shell set `TMPDIR` to a
different writable path. An isolated replay reproduced both failures
on the read-only mount and passed a Java temp-file check and a native
SQLite query after mounting the build's private scratch directory at
`/tmp`. The source mount stayed read-only.

If the chroot has a private `/dev`, mount procfs at `/proc` inside the
build's PID namespace and provide the standard file-descriptor symlinks
before starting the build. Create these links inside the private mount.

| Link | Target |
| --- | --- |
| `/dev/fd` | `/proc/self/fd` |
| `/dev/stdin` | `/proc/self/fd/0` |
| `/dev/stdout` | `/proc/self/fd/1` |
| `/dev/stderr` | `/proc/self/fd/2` |

Run these checks in a Bash shell as the build user inside that namespace.

```bash
test -d /proc/self/fd
python3 -c 'import sys; assert open(sys.argv[1]).read() == "jarvis2-fd\n"' \
  <(printf 'jarvis2-fd\n')
test "$(readlink /dev/stdin)" = /proc/self/fd/0
test "$(readlink /dev/stdout)" = /proc/self/fd/1
test "$(readlink /dev/stderr)" = /proc/self/fd/2
printf 'jarvis2-stdin\n' |
  python3 -c 'assert open("/dev/stdin").read() == "jarvis2-stdin\n"'
```

Use the host Python from the build root for this check, before sourcing
Android's build environment. The libchrome JNI generator also uses Bash
process substitution. With a private `/dev` missing the link, its Soong
sandbox stopped with `FileNotFoundError` on `/dev/fd/63`. After adding
the link, two isolated runs with the original generator and Ninja `PATH`
produced byte-identical `libmojo_jni_registrations.h` files. A control
with the link removed in a separate mount namespace reproduced the error.

The Cronet build-flag generator reads `/dev/stdin` by pathname. A private
`/dev` with only the `/dev/fd` link reproduced the production failure in
the original Soong sandbox command. With the stream links present, two
isolated runs produced the same `base/allocator/buildflags.h` with SHA-256
`3d6edb58ea35beda12f3eea19a80fefe025c2d245e6dd068fe2a97299ab348fd`.
The preflight also reopened stdout and stderr and checked their captured
output. The resumed build reused the same output directory, Ninja log
and dependency database.

## Source and inputs

Initialize Repo in a new Android source directory. This uses the manifest from
the exact product revision and Repo v2.73. Put Git LFS on `PATH` before
syncing. Git LFS 3.6.1 was tested. Repo's skip-smudge checkout still calls
the Git LFS executable, and the ARM WebView prebuilt needs a separate pull.

```bash
set -euo pipefail
repository=https://github.com/firejackson1/jarvis2-os.git
revision=148a63dfe989245d725b7a56e660e35faa5c9998
git lfs version
repo init -u "$repository" -b "$revision" -m manifests/lineage21-pinned.xml \
  --repo-url https://gerrit.googlesource.com/git-repo --repo-rev v2.73 --no-clone-bundle
test "$(git -C .repo/manifests rev-parse HEAD)" = "$revision"
printf '%s  %s\n' \
  5260701a7c1d99f297bad23371118b9bac2f03bcabc82d5d3f9d80bebc4a44f7 \
  .repo/manifests/manifests/lineage21-pinned.xml | sha256sum -c -
repo sync -c -j4 --no-interleaved --no-manifest-update --no-tags --fail-fast
webview=external/chromium-webview/prebuilt/arm
test "$(git -C "$webview" rev-parse HEAD)" = 1c11dffe87310d3c81e2ad93b9f0a7e8c09adfc0
git -C "$webview" lfs install --local --skip-repo --skip-smudge
git -C "$webview" lfs pull --include=webview.apk --exclude=
test "$(stat -c %s "$webview/webview.apk")" -eq 98528166
printf '%s  %s\n' f7ccf01cf3ec8555fd4500ddc7512430cb2cd3cadd1806a166be2092d25c7298 \
  "$webview/webview.apk" | sha256sum -c -
git clone --no-checkout "$repository" device/onn/jarvis2
git -C device/onn/jarvis2 checkout --detach "$revision"
```

The [builder preflight](../manifests/neutral-r2-builder-preflight.json) verifies
the public initialization and all 1,430 listed paths. The rehearsal synced
Lineage's vendor source and Music against their exact pins. A subsequent
audit of the producing `148a63d` tree matched all 1,430 project revisions
and replayed all nine patches across 13 paths.
One clean sync stopped while initializing the ARM WebView worktree when Git
LFS was missing. Adding the executable let the same checkout finish at the
pinned commit. Pulling through the repository-local filter replaced the
133-byte pointer with the APK at the SHA-256 above.

1. [Download and extract the exact stock OTA](STOCK_FOUNDATION.md). With an
   EROFS-capable `fsck.erofs` on `PATH`, stage the extracted images from the
   Android root with
   `python3 device/onn/jarvis2/stage-stock.py /path/to/stock-raw "$PWD"`.
   Keep the padded [stock AVB templates](AVB_IMAGE_ASSEMBLY.md#public-stock-template-mode)
   for image assembly.
2. Put the controlled ARM32 launcher APK in a local directory as
   `LTvLauncher.apk`. Also supply `LTvLauncher-source.tar.gz` from the pinned
   URL in [launcher-inputs.json](../manifests/launcher-inputs.json). Both input
   hashes and the certificate are checked by the helper. The exact signed APK
   is staged in the private release set pending asset publication.
   For a separate locally signed build, follow
   [recipient signing and staging](LAUNCHER_SOURCE_BUILD.md#unsigned-armv7-release-and-recipient-signing).
   That build uses its own input hashes and certificate.
3. Generate the original neutral animation from verified source. The exact
   stage commands for the launcher and animation follow.

```bash
set -euo pipefail
device="$PWD/device/onn/jarvis2"
launcher_inputs=/path/to/local/launcher-inputs
(
  bootstrap="$PWD/out/host/linux-x86/bin/zipalign"
  sdk_zipalign="$PWD/prebuilts/sdk/tools/linux/bin/zipalign"
  test -x "$sdk_zipalign"
  test ! -e "$bootstrap"
  test ! -L "$bootstrap"
  mkdir -p "$(dirname "$bootstrap")"
  ln -s "$sdk_zipalign" "$bootstrap"
  trap 'rm -f -- "$bootstrap"' EXIT
  python3 "$device/tools/prepare-launcher.py" "$launcher_inputs" "$PWD"
)
generator_dir=$(mktemp -d)
git -C "$device" show \
  932294a6f92c3091c7b30d8f76748ffc6dea52e7:tools/prepare-boot-animation.py \
  > "$generator_dir/prepare-boot-animation.py"
mkdir -p "$device/prebuilts"
python3 "$generator_dir/prepare-boot-animation.py" --neutral "$device/prebuilts/bootanimation.zip"
printf '%s  %s\n' ea74502097a5e61134f25e92ac313f2154f80aea4972bae5cec1d4252bb2b375 \
  "$device/prebuilts/bootanimation.zip" | sha256sum -c -
```

The temporary bootstrap link is removed after staging. When a verified native
host `zipalign` already exists, invoke the launcher helper directly. Leave
the SDK's matching `lib64` directory available. The fresh host rehearsal
matched the launcher and generated animation to the r2 product filesystem.

From the Android root, apply the six series to fresh projects. The current
device commit includes the SetupWizard and Music patches in-tree.

```bash
set -e
device="$PWD/device/onn/jarvis2"
test "$(git -C "$device" rev-parse HEAD)" = 148a63dfe989245d725b7a56e660e35faa5c9998
while read -r series project; do
  patches="$device/patches/$series"
  while IFS= read -r patch; do
    git -C "$project" apply "$patches/$patch"
  done < "$patches/series"
done <<'JARVIS2_PATCH_PROJECTS'
Adb packages/modules/adb
Bluetooth packages/modules/Bluetooth
Music packages/apps/Music
ReleaseTools build/make
SetupWizard packages/apps/SetupWizard
TvSettings packages/apps/TvSettings
JARVIS2_PATCH_PROJECTS
python3 "$device/tools/verify-release-patches.py" "$PWD" > /outside/tree/patch-coverage.json
printf '%s  %s\n' b67c1cbd9734c1a3ad7fde89e2ee19b4381fb6939ed86b4f3ef9d7eb399532af \
  /outside/tree/patch-coverage.json | sha256sum -c -
```

## Match the producing LineageOS version date

In the pinned LineageOS source, the version labels and the AAPT version-code
input use the host's current UTC day. The signed `148a63d` images contain
`21.0-20261128-UNOFFICIAL-jarvis2` and the display label
`21-20261128-UNOFFICIAL-jarvis2`. The producing Soong AAPT input was `20261128`.
The Android build epoch remains `1795601128`.

After verifying the nine original patches above, apply the date patch from
a separate checkout of the current release source. Run this from the Android
root before configuring or building the product.

```bash
set -euo pipefail
release_source=/path/to/current/jarvis2-os
patch="$release_source/patches/LineageVersion/0001-allow-a-pinned-build-date.patch"
test "$(git -C vendor/lineage rev-parse HEAD)" = 85fbbf9a6601ca7af759aa0aa06d32f7a9800b36
printf '%s  %s\n' c9203d43dab401c33cff0d8fc718c1a6cf01fbe03582cf7dc3e3040393ea9131 \
  "$patch" | sha256sum -c -
git -C vendor/lineage apply --check "$patch"
git -C vendor/lineage apply "$patch"
export LINEAGE_BUILD_DATE=20261128
```

Native Kati controls tested the same pin on two simulated UTC days. The
patch preserved both labels and the AAPT input. The full native
`lineage_jarvis2` product configuration also matched the producing labels and
generated Soong AAPT value. A second explicit pin with a time suffix
retained the time in both labels and emitted the date alone in the Soong
input. The corrected source replay matched the recorded AAPT input and all
three packaged build-property files.
[Version date evidence](../manifests/148a63d-lineage-version-date.json)

## Match the producing ProtoLog class names

From the Android root, apply the ProtoLog patch after verifying the original
nine-patch receipt and before configuring the build.

```bash
set -euo pipefail
release_source=/path/to/current/jarvis2-os
patch="$release_source/patches/ProtoLog/0001-pin-release-protolog-generation-ids.patch"
test "$(git -C frameworks/base rev-parse HEAD)" = 631771503aae14fe05f40bc0e4b850548bc39aa5
printf '%s  %s\n' a4f51a5d0e0c4c377e2d25316c3618ce68723413f03d0adecb80e57e3babaae9 \
  "$patch" | sha256sum -c -
git -C frameworks/base apply --check "$patch"
git -C frameworks/base apply "$patch"
```

The corresponding build targets are `wm_shell_protolog_src` and
`services.core.protologsrc`. Their output pins follow.

| Source JAR | Generation ID | Members | SHA-256 |
| --- | ---: | ---: | --- |
| `wm_shell_protolog.srcjar` | 596629656 | 334 | `d751baa7704c508b462bf1c855e625f59ec076d08cbf7666c7e4623776a38e4b` |
| `services.core.protolog.srcjar` | 1947119501 | 358 | `ef504160c1a8a8dd7f6bda2b0375b7c0969776e6d97f27af1334eb5349a663c5` |

The two patched Kotlin classes compiled with the pinned Android compiler.
Running the actual generator twice per rule with the original sources and
group JARs matched each complete source JAR byte for byte. The unpatched
tool rejected the new option. The patched tool rejected negative,
out-of-range and nonnumeric IDs, and rejected the option with `read-log`.
The corrected source replay reproduced both complete source JARs and the TV
SystemUI APK, DEX and shrunken resources.
[Native reproduction evidence](../manifests/148a63d-corrected-native-reproduction.json)

## Build, sign, and package

Use Bash from the Android root with fresh output and choose concurrency for the
host's available memory. The ninth patch refreshes partition build properties
when the build number or date changes. The producing build applied that patch
to the earlier output tree and verified the resulting identity in each of the
three userspace partitions. [Release build patches](../patches/ReleaseTools/README.md)

```bash
export BUILD_NUMBER=jarvis2.148a63dfe989
export BUILD_DATETIME=1795601128 SOURCE_DATE_EPOCH=1795601128
export LINEAGE_BUILD_DATE=20261128
export BUILD_USERNAME=jarvis2 BUILD_HOSTNAME=builder LINEAGE_BUILDTYPE=UNOFFICIAL
export LC_ALL=C TZ=UTC
(
  set -eo pipefail
  set +u
  source build/envsetup.sh
  lunch lineage_jarvis2-ap2a-userdebug
  m -j2 sign_target_files_apks target-files-package
)
```

The build commands run in a Bash subshell because Android's setup reads
some unset variables. The caller keeps its shell options.

Read the actual `out/target/product/jarvis2/obj/PACKAGING/target_files_intermediates/lineage_jarvis2-target_files.zip`.
Check archive integrity and the expected build number, UTC epoch and fingerprint
in `SYSTEM/build.prop`, `SYSTEM_EXT/etc/build.prop` and
`PRODUCT/etc/build.prop`. Use the [image inspector](BUILD.md#inspect-the-generated-images-themselves)
with both expected identity arguments for the generated images and again
after signing.

Before signing, extract the three userspace image members from the verified
target-files archive. Compare the three canonical build property files and
the 21 tracked feature paths in the EROFS filesystems with the archive's
`SYSTEM`, `SYSTEM_EXT` and `PRODUCT` entries. The producing build receipt
recorded the image and feature digests. A controlled readback passed with
matching files and rejected a changed landscape declaration in the archive.
[Image readback controls](../manifests/successor-image-readback-controls.json)

### Build the native user candidate

After staging the same pinned stock inputs and applying all eight patch
series, verify the source with the current release tools. Keep the historical
device checkout at `148a63dfe989`. The current patch verifier adds the
LineageVersion and ProtoLog series to the original six-series check.

```bash
set -euo pipefail
release_source=/path/to/current/jarvis2-os
python3 "$release_source/tools/verify-release-patches.py" "$PWD"
export OUT_DIR=/path/to/dedicated/user-build-output
export BUILD_NUMBER=jarvis2.148a63dfe989
export BUILD_DATETIME=1795601128 SOURCE_DATE_EPOCH=1795601128
export LINEAGE_BUILD_DATE=20261128
export BUILD_USERNAME=jarvis2 BUILD_HOSTNAME=builder LINEAGE_BUILDTYPE=UNOFFICIAL
export LC_ALL=C TZ=UTC
(
  set -eo pipefail
  set +u
  source build/envsetup.sh
  lunch lineage_jarvis2-ap2a-user
  test "$(get_build_var LINEAGE_VERSION)" = 21.0-20261128-UNOFFICIAL-jarvis2
  m -j2 sign_target_files_apks target-files-package
)
```

Use the Android build frontend so Soong regenerates the graph from the
patched source. The two ProtoLog rules must receive their pinned generation
IDs. Check both generated source JARs against the digest table above and
read the build variant, epoch and incremental identity in all three
target-files partitions. Use the native output to
[stage the strict policy](AVB_IMAGE_ASSEMBLY.md#stage-the-strict-userspace-policy)
before preparing the archive for signing. The complete native `user`
archive and hardware verification are pending.
The isolated native build checkout passed all 11 patch checks across 19
source paths.

### Sign and package

Follow [release signing](RELEASE_SIGNING.md) for package and OTA trust,
[AVB image assembly](AVB_IMAGE_ASSEMBLY.md) for the final chain, and
[candidate packaging](CANDIDATE_PACKAGING.md) for the verified artifact set.
The proposed native `user` package uses the ARM32 LCARS revision with the
Back-button fix. Verify the matched plug-in and notices and reproduce the
footer-wrapped Recovery before assembling it with the signed native ROM and
reviewed Vendor. [Recovery recipe](https://github.com/firejackson1/jarvis2-os/blob/a7e6e8cea212220eb3282c3ae245485f6347ec6d/docs/STOCK_LCARS.md)

The format 4 rehearsal used the archived `148a63d` userspace and a disposable
AVB root. It verified the combined Recovery and Vendor bindings, local
reconstruction, and the eight saved slot A fit and restore records. Repeat
these checks against the signed native `user` output, then qualify recovery
re-entry and rollback on hardware. [Format 4 evidence](../manifests/148a63d-patched-lcars-vendor-rehearsal.json)

## Independent build checkpoint

The independent run starts with a fresh output tree at `cb9334e` and
queues the `148a63d` rebuild on that output. A read-only check matched the
1,430 live upstream Git HEADs, 18 staged input checksums, 282 installed
package versions, the ARM WebView and the neutral animation to the pins.
The eight baseline patches matched the live files. Applying the ninth
patch to a scratch copy produced the same contents and executable modes
as replaying the series from pinned source. The resulting nine-patch,
13-path report matched the producing build's report SHA-256.

The independent nine-patch build completed. Its unsigned target-files ZIP
contains 6,131 unique members. Readback verified the three EROFS images,
including all three partition identities and 21 tracked feature files.
Of those 21 files, 20 also match the producing reference. TV SystemUI
retains the independent baseline APK and needs the integrated ProtoLog
replay. [Independent successor readback](../manifests/148a63d-independent-successor-readback.json)

The complete ZIP comparison found 6,099 matching payloads and 32 changed
payloads. Member order, attributes, timestamps and compression match.
The init boot image and its two archived property copies now match, along
with the Product and SystemExt property files. The remaining System
build-property delta is the date in three LineageOS values.

The build uses the public source manifest. Native Repo reproduced both
manifest variants with 1,430 matching project records. A packaging replay
reproduced the producing Product image, then rebuilt it with only the
public manifest substituted. The second image exactly matches the
independent build's Product image, with the same block map as the
producing image. All 197 decoded Product paths match except the manifest
payload. [Build input checkpoint](../manifests/148a63d-independent-build-input-recheck.json)

### Independent baseline archive readback

The clean eight-patch build finished and produced an unsigned archive with
6,131 unique members. All member integrity checks passed. The packaged
Product manifest matches the copy read from its EROFS image, and contains
all 1,430 pinned project revisions. All three userspace build-property
members carry the expected baseline identity.

The nine-patch producing reference shares 6,094 payloads, plus the same
member order, Unix attributes, timestamps and compression methods. The
manifest difference reduces to a relative fetch URL and an unused remote
in the producing build. The project records match byte for byte after
accounting for those two remote declarations.

All 20 differing ODEX files have identical executable sections. The 18
dependent files replay exactly after recomputing the `services.jar`
classpath checksum, the OAT header checksum and the ELF build ID. The
Services and TV SystemUI ODEX files also replay exactly after rebuilding
their DEX bindings and the two derived checksums.

Both VDEX files replay exactly with regenerated type lookup tables and
DEX ZIP checksums. Their verifier dependency data matches. Both changed
ART app images replay exactly from the adjacent OAT checksums, the
compressed image data and the bitmap. These comparisons account for all
24 changed ODEX, VDEX and ART app-image members in the archived pair.
[Baseline readback receipt](../manifests/148a63d-independent-baseline-readback.json)

The two archived `services.jar` files differ in six strings across three DEX
members. Three strings reference the generated ProtoLog class and three
carry R8 map identifiers. Substituting the archived producing strings and
regenerating the DEX signatures and ZIP checksums reproduced the entire
producing JAR in memory.

The matching `services.jar.prof` files differ in the three DEX ZIP checksums.
Updating those 12 bytes from the producing JAR reproduced the entire
88,329-byte ART profile. The descriptor, class and method sections match.
Corrupted DEX bindings and method data were rejected. These tests explain
differences between archived artifacts. All 24 corrected ART outputs later
matched the producing hashes in the native build.

The exact System, SystemExt and Product images contain 6,027 compared
paths. Of those, 31 regular files differ, which matches the three
target-files ZIP groups. The raw inode check includes all three roots.
It found matching modes, ownership, SELinux labels and capabilities in
all 6,030 entries. The source manifest is the only file whose length
changed. Inode timestamps and placement were outside that comparison.

The two archived `init_boot.img` ramdisks have 30 matching CPIO records
with one changed payload, `system/etc/ramdisk/build.prop`. Replacing that
property with the producing archive's copy, recompressing with zlib
1.3.1 at gzip level 6 and updating the header length and padding
reproduced the producing image byte for byte in memory. The exact
`boot.img` member matches across the two archives.

### WindowManager Shell ProtoLog variation

The independent build produced a 9,983,076-byte TV SystemUI DEX. Its
SHA-256 is `4fd9566c84b322a07cf2dcbf0dedf670755c3a6c223ad2f76a01a96454da1477`.
The matching APK member in the producing unsigned archive contains a DEX
of the same size with SHA-256
`f1c7789b30f636780a17faf2d50e519987f5da9a24fc7f07177d16f428169893`.
The two DEX headers validate. Of 68,860 string positions, three differ.
They contain the generated ProtoLog class descriptor, the R8 map hash
in the retrace marker and the R8 marker's map ID.

In pinned `frameworks/base` revision
`631771503aae14fe05f40bc0e4b850548bc39aa5`, the
`wm_shell_protolog_src` genrule calls `ProtoLogTool.processClasses`,
which chooses the class suffix with `abs(Random.nextInt())`.
The producing source JAR contains `ProtoLogImpl_596629656`; the
independent source JAR contains `ProtoLogImpl_1049989734`.
Replacing just that identifier in both JARs' entry names and payloads
matches all 334 entries in the same order. The identifier occurs in
83 Java files in each archive.

The same identifier accounts for the content differences in 112 compiled
classes. Normalizing the class-file constant pool and the generated entry
name matched every entry and its order in the 1,127-member WindowManager
Shell JAR and the 60,208-member TV SystemUI program JAR passed to R8.

An isolated R8 replay used the independent program JAR with the recorded
class identifier restored in those 112 classes. Every input member then
matched the producing program JAR. The replay used the producing build's
R8 tool, auxiliary JARs and arguments. It reproduced the producing
`classes.dex` and the shrunken resource APK, whose SHA-256 is
`70945c3f433ce43e7c4ebf2a834f5652689eba4eee41b0b4a466b111c8ae6c0d`.
The corrected source build with both pins reproduced those outputs and the
full TV SystemUI APK.

The build-date pin does not control this value. Apply
[the ProtoLog patch](#match-the-producing-protolog-class-names) for the
release replay. A complete target-files comparison is still required to
find other sources of variation.

### Compare a rebuilt target-files archive

With both unsigned archives available, compare each ZIP member before
signing. Use the producing archive pin below and the candidate archive
digest from the independent build's readback report. Run the tool from a
separate checkout of the current release source.

```bash
release_source=/path/to/current/jarvis2-os
reference=/path/to/producing-target-files.zip
rebuilt=/path/to/rebuilt-target-files.zip
python3 "$release_source/tools/compare-target-files.py" \
  --reference "$reference" \
  --reference-sha256 91e36e17cf57c301b136dfd5497eb535613cbbdbfa3f6befb1a258f7d984c8ed \
  --rebuilt "$rebuilt" \
  --rebuilt-sha256 "${REBUILT_SHA256:?Set the rebuilt archive digest from its readback report}"
```

The verifier reads both archives without extracting them. Its JSON report
distinguishes byte-for-byte ZIP equality, uncompressed payload changes,
Unix attribute changes, member order, timestamps and compression. Exit
status `0` confirms exact ZIP equality. A comparison with differences
prints the report and exits `2`. An invalid, unreadable or duplicate-member
archive fails without a report. Use the image and signing checks for their
separate verification steps. The producing archive passed the exact
comparison across all 6,131 members. Comparing its signed counterpart
produced a difference report that agreed with the queued build-host tool.
[Comparison control](../manifests/148a63d-target-files-comparison-control.json)

### Compare with published archive group digests

The original Soong packaging command reproduced the full producing
archive byte for byte. Repeating it with the public source manifest and
the matching Product image produced an expected archive with SHA-256
`686e91f94774c718beecd2d1f539e91db3e0d4dce43b0a33a3d35c3401866752`.
All other 6,129 payloads and all checked ZIP metadata match the producing
archive. The expected hash comes from packaging the archived staging tree.
The native corrected `userdebug` build from the independent checkpoint
produced the same 1,219,565,240-byte archive and matched all 6,131 members.
Image readback matched 21 tracked feature files and three build properties.
All 31 staged and installed APEX packages match their pinned inventory.
The VNDK APEX contains the expected 120 ARM libraries, and all seven
supplemental notice files match their pins. [Native APEX and notice receipt](../manifests/148a63d-corrected-native-apex-notice-readback.json)

The full `user` build, release signing and hardware tests remain open.
[Projection evidence](../manifests/148a63d-independent-successor-readback.json) ·
[Native archive evidence](../manifests/148a63d-corrected-native-reproduction.json)

Use the `rebuilt`, `REBUILT_SHA256` and `release_source` values above.
The public-manifest group digests let you check the rebuilt archive
without the historical ZIP.

```bash
python3 "$release_source/tools/compare-target-files.py" --summary \
  --rebuilt "$rebuilt" --rebuilt-sha256 "$REBUILT_SHA256" > rebuilt-groups.json
diff -u "$release_source/manifests/148a63d-public-manifest-target-files-groups.json" rebuilt-groups.json
```

If the full ZIP hash differs, the group digests show where member contents
or attributes changed. Equal group digests with a different ZIP hash still
mean the archives differ at the container level. Comparing individual
members requires both ZIPs.
For the original producing archive, use its own reference digests.
[Historical group digests](../manifests/148a63d-unsigned-target-files-groups.json)

## Recorded output hashes

| Output from the producing build | SHA-256 |
|---|---|
| Unsigned target-files archive | `91e36e17cf57c301b136dfd5497eb535613cbbdbfa3f6befb1a258f7d984c8ed` |
| Release-key-signed target-files archive | `2d361d523166ad4e04353e4891cd4bcf93f4b591c4d74e5f66ad98ac1cbfbe44` |
| Signed-input ROM ZIP | `1173eb8e29cbdf6591932a71c2007a523aa4a8459a7d756e670d768976093814` |
| Locally derived LCARS `vendor_boot.img` | `c9cc31121ee165b5cc45adc85af500589d34cf9cbb4a7b6bed499e3212c7d65e` |

The exact ROM ZIP was regenerated from the verified signed inputs using
packaging-tools commit `00d6300ed7a42d7153b6ca85e74b7766154fc8d0`,
metadata commit `cb9334ee26ccd80d9f5e5d9276905440b93eaeba`, Python
3.13.5, and zlib 1.3.1. The recipient can derive the same LCARS
`vendor_boot.img` from the matching stock image and ZIP plug-in.
Images signed with local keys need separate signature, AVB, filesystem,
and hardware trust checks. Hardware installation and rollback of the
release-key-signed candidate are still pending.
