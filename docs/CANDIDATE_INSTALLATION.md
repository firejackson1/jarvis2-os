<!-- SPDX-License-Identifier: Apache-2.0 -->
# Recovery raw writer — offline development only

`tools/install-candidate.py` is **unqualified development code**. Write and
restore operations have been exercised on file-backed devices. An earlier
development recovery passed a native dry run. Hardware writes require a separate
reviewed qualification and explicit installation approval.
No installation, slot change, wipe, recovery entry or publication is authorized
by this document. Public candidate packaging does not establish installation safety.

The tool defaults to dry-run. Dry-run performs recovery checks and may create
read-only RAM device-mapper tables and a durable host journal. It leaves
persistent device blocks untouched. An explicit `--execute` requires
`blockdev --getro` to confirm that `super` and every targeted physical partition
are writable before creating the journal or maps. The writer rechecks the
actual destination and, for a logical target, its backing device before recording
write intent. The guarded read-only RAM profile remains suitable for dry runs.
It never invokes fastboot, a logical resize, liblp writer, snapshot cancellation,
a filesystem mount, reboot, slot activation or wipe. It never provisions an empty
slot. Existing complete foundations for an explicit `--slot a` or `--slot b` are
required; an allocated other slot is not described as a verified bootable fallback.

## Inspect an existing Recovery session

With Jarvis2 already in Recovery and the host ADB server running on a directly
connected, authorized USB session, run the read-only inspector. Keep the
output in a private directory outside the source checkout. Use the
[verified SDK ADB](#sdk-platform-tools-for-linux-x86-64) and the
[Linux layout reader](#native-layout-reader-for-linux-x86-64).

```sh
python3 tools/inspect-recovery.py \
  --serial <exact-USB-serial> \
  --adb /path/to/adb --adb-sha256 <trusted-adb-sha256> \
  --lpdump /path/to/bin/lpdump --lpdump-sha256 <trusted-lpdump-sha256> \
  --output /private/fresh-inspection
```

An idle root Recovery session can provide the first 1 MiB of super, the two
native layout views and live backing sizes. The tool repeats key observations
and rejects a truncated or changing prefix. It records clear snapshot evidence
only when the actual metadata partition is already mounted as verified
read-only F2FS with rollforward disabled and contains no OTA state. Unmounted
metadata, active or unknown state, and an unprivileged session are reported as
unverified. The command takes no actions to obtain root, change the mount, enter
or leave Recovery, or create device-mapper tables.

The result is diagnostics for a review. Keep the private report and super
prefix out of shared release assets. The report is separate from the writer's
capture and does not contain the full partition hash inventory or restore files.

### Android layout observation

The running `f38` engineering build exposed slot A's logical layout through
Android's standard `lpdump` service. Its text view matched both saved
installer views. The active-slot JSON also matched the text extent sizes and
super geometry. All three staged `148a63d` logical images matched the reported
partition sizes.

The service reported snapshot state `none` in both output formats. The pinned
SnapshotManager code produces this diagnostic without locking and can report
`none` when it cannot read the state file. The fresh Recovery capture remains
required for both live metadata views, snapshot validation and physical target
sizes. [Android readback receipt](../manifests/f38-android-logical-layout.json)

The packaged Recovery inspector also ran against the same engineering build
over USB while Android was running. It identified the unprivileged Android
session, returned no layout, marked snapshot status `unverified`, and set
`installation_authorized` to `false`.

## Prepare a verified LCARS ZIP locally

The host preflight takes the LCARS archive, the archive SHA-256 and the
expected AVB root public-key-blob SHA-256 from trusted release evidence. Use
Linux with Python 3.11 or later, Git, OpenSSL and `lz4`. Supply locally obtained
stock reference images from the pinned 15640252 profile, a Git checkout
containing the archive's Recovery source commit, and the prepared portable
tool kit. [Stock OTA extraction](STOCK_FOUNDATION.md) ·
[Portable LCARS kit](https://github.com/firejackson1/jarvis2-os/blob/708e088ed57eb83805753d9213717965a3c61e2c/docs/STOCK_LCARS.md#recreate-the-recovery-image-from-a-plug-in)

```sh
python3 tools/prepare-lcars-install.py \
  --archive /private/download/candidate.zip \
  --archive-sha256 <trusted-archive-sha256> \
  --root-public-key-sha256 <trusted-AVB-root-public-key-blob-sha256> \
  --stock-images /private/extracted-stock/images \
  --recovery-source /path/to/recovery-git-checkout \
  --tool-kit /private/prepared-tool-kit \
  --output /private/fresh-preflight
```

The preflight checks all archive members and the stock hashes, then exports
the pinned recipe from Git. It rebuilds `vendor_boot.img`, stages the matching
stock `init_boot.img`, and verifies the exact stock AVB graph, zero flags,
parent and child keys, and all required image bindings. The root must explicitly
bind the locally rebuilt Recovery file. Only after these checks does the tool
save the five `images/` members, the two `transition-images/` members and
verification reports. For LCARS format 3 it also copies the verified Recovery
notice archive to the output and records its digest. The tool defaults to
rejecting temporary-key archives.
`--allow-offline-rehearsal` allows host testing and retains its rehearsal label.

These files are inputs to the capture-bound procedure below. They do not
establish the current slot, layout, rollback backups or device authorization.
Obtain a fresh verified capture and exact restore set before preparing any
writer proof or performing an authorized device trial.

### Reproduce the 148a63d host preflight

The `148a63d` assets are staged privately. This recipe verifies the staged
set and prepares its images on a Linux host. Prepare the `raw` image
directory from the [matching stock OTA](STOCK_FOUNDATION.md) and set
`downloads` and `stock` to absolute paths.

```bash
set -euo pipefail
downloads=/path/to/verified-downloads
stock=/path/to/extracted-stock/raw
work=$(mktemp -d)
rom=jarvis2-lineage-21-UNOFFICIAL-148a63d-lcars-offline-candidate.zip
operator=jarvis2-lcars-operator-tools-98de404.tar.gz
(
  cd "$downloads"
  sha256sum -c <<'JARVIS2_PREFLIGHT_HASHES'
1173eb8e29cbdf6591932a71c2007a523aa4a8459a7d756e670d768976093814  jarvis2-lineage-21-UNOFFICIAL-148a63d-lcars-offline-candidate.zip
43445aaff6c177487d0063ccf085726b4c7c5344c6a4e161b1bc305d5169097f  jarvis2-lcars-operator-tools-98de404.tar.gz
JARVIS2_PREFLIGHT_HASHES
)
mkdir "$work/operator"
tar -xzf "$downloads/$operator" -C "$work/operator" --strip-components=1
python3 "$work/operator/tools/verify-release-assets.py" "$downloads" \
  --receipt-sha256 73c397d6153196d68c4c464d7b5e91659d32f370bb307e943c78f4cf3c5eef9e
git clone --branch recovery17-lcars --single-branch \
  https://github.com/firejackson1/jarvis2-os.git "$work/recovery"
git -C "$work/recovery" checkout --detach 708e088ed57eb83805753d9213717965a3c61e2c
python3 "$work/recovery/tools/prepare_stock_lcars_kit.py" "$work/kit"
python3 "$work/operator/tools/prepare-lcars-install.py" \
  --archive "$downloads/$rom" \
  --archive-sha256 1173eb8e29cbdf6591932a71c2007a523aa4a8459a7d756e670d768976093814 \
  --root-public-key-sha256 82018d6c8ef4c7332a2cf640dfc2aa7233474214ba5372bdcaadc0901154a7df \
  --stock-images "$stock" --recovery-source "$work/recovery" --tool-kit "$work/kit" \
  --output "$work/prepared"
```

The clone and tool-kit preparation fetch sources. Image preparation
requires no connected device or Android source tree. The `148a63d`
preflight reproduced seven image files and verified 13 AVB bindings.
With no optional slot-fit arguments, `prepared/verification.json` has
SHA-256 `cd8f243634177fd73da168faa29e4bf3460cc3cb510eee477475bbab0958249c`.

The older neutral r2 preflight also ran on Debian 12 x86-64 using the
distribution's Python 3.11, Git 2.39, OpenSSL 3.0 and LZ4 1.9.4. Its
AVB and saved-fit reports matched those produced on Debian 13, and its
incomplete saved slot B layout was refused.
[Debian 12 preflight receipt](../manifests/neutral-r2-bookworm-preflight.json)

### Reproduce the private Recovery shell trial

On Linux x86-64, use the complete [41-file trial download set](CANDIDATE_PACKAGING.md#verify-the-complete-download-set)
and the locally extracted [stock OTA inputs](STOCK_FOUNDATION.md). The commands
below create a fresh host workspace, verify the delivery, and reconstruct the
seven candidate images. They do not connect to a device. Set `downloads` and
`stock` to absolute paths. Use Bash with Python 3.11 or later, Git, OpenSSL,
GNU tar and coreutils, and the portable kit's [host dependencies](https://github.com/firejackson1/jarvis2-os/blob/708e088ed57eb83805753d9213717965a3c61e2c/docs/STOCK_LCARS.md#recreate-the-recovery-image-from-a-plug-in).

```bash
set -euo pipefail
umask 077
downloads=/path/to/verified-trial-downloads
stock=/path/to/extracted-stock/raw
work=$(mktemp -d)
rom=jarvis2-lineage-21-UNOFFICIAL-148a63d-lcars-shell-trial-offline-candidate.zip
operator=jarvis2-lcars-operator-tools-9000664.tar.gz
rom_sha=fa49315db78f9d9bcca64ff57722c3dfcbcaac184c0ed55076f89691e402b135
root_key_sha=82018d6c8ef4c7332a2cf640dfc2aa7233474214ba5372bdcaadc0901154a7df

(
  cd "$downloads"
  printf '%s  %s\n' \
    73bfba2e8691feae50c02514587459feaa952ffa7af299de6b6132f0e3cd12d4 "$operator" \
    "$rom_sha" "$rom" | sha256sum -c --strict -
)
mkdir "$work/operator"
tar -xzf "$downloads/$operator" -C "$work/operator" --strip-components=1
python3 "$work/operator/tools/verify-release-assets.py" "$downloads" \
  --receipt-sha256 2555036334f61f1603e18a52a19f384c729a67620654f1516682a7f4d9fc75e6 \
  > "$work/asset-verification.json"

recovery_commit=708e088ed57eb83805753d9213717965a3c61e2c
git clone --branch recovery17-lcars --single-branch \
  https://github.com/firejackson1/jarvis2-os.git "$work/recovery"
git -C "$work/recovery" checkout --detach "$recovery_commit"
python3 "$work/recovery/tools/prepare_stock_lcars_kit.py" "$work/kit"

preflight=(
  python3 "$work/operator/tools/prepare-lcars-install.py"
  --archive "$downloads/$rom" --archive-sha256 "$rom_sha"
  --root-public-key-sha256 "$root_key_sha"
  --stock-images "$stock" --recovery-source "$work/recovery" --tool-kit "$work/kit"
)
"${preflight[@]}" --output "$work/prepared"
printf '%s  %s\n' \
  1faca22cd63dc24a8d022301b35ff3a0112ec491b2f9c9a4a1a66aae666f8fe1 \
  "$work/prepared/verification.json" | sha256sum -c --strict -
```

The materializer checks the Recovery digest and reconstructs the exact trial
before the full AVB check. The `9000664` operator bundle includes the
block-writability guard. Earlier operator bundles remain available for
reproducing their own receipts. Keep each delivery together.

To repeat the saved slot A fit test, continue in the same shell with the
private capture identified below. The original capture and restore images
must stay on the private validation host. A different capture needs its own
verified digest and review.

```bash
capture=/path/to/private/saved-capture
layout=jarvis2-host-lpdump-linux-x86_64.tar.gz
mkdir "$work/layout-reader"
tar -xzf "$downloads/$layout" -C "$work/layout-reader"
(
  cd "$work/layout-reader"
  sha256sum -c --strict SHA256SUMS.txt
)
"${preflight[@]}" --output "$work/prepared-fit" \
  --fit-slot a --fit-inputs "$capture" \
  --fit-capture-sha256 262b654626071d8948bf64bc2d9dea570e3eac28c3856b47d296485c03e38591 \
  --fit-lpdump "$work/layout-reader/bin/lpdump" \
  --fit-lpdump-sha256 9f49ac0a597c91eaa23541486e5de10f5e555755b18fb37e4a4ae522903f39e5
printf '%s  %s\n' \
  c02e61ad9c5a6e1c1c9d93261ab965b92439702b841e2a2884bff38004672d56 \
  "$work/prepared-fit/verification.json" | sha256sum -c --strict -
```

The fit command verifies seven candidate sizes and seven restore hashes against
the saved layout. The file-backed rehearsal restored all seven targets after
seven separate interruptions. Use a fresh read-only capture for any proposed
hardware test. Hardware acceptance of the trial remains unverified.
[Trial delivery and rollback receipt](../manifests/148a63d-recovery-shell-trial-delivery.json)
[Portable Recovery trial](../manifests/148a63d-portable-recovery-shell-trial.json)

The same trial ran on Debian 12 x86-64 with Python 3.11, OpenSSL 3.0 and
LZ4 1.9.4. All 41 delivery files and 13 stock images verified. The plain
preflight and saved slot A fit reports matched byte for byte. The saved
slot B layout was refused before any output was staged. In a minimal
chroot, mount `/proc` for the native layout reader and set `TMPDIR` to a
writable directory for AVB verification. Pass real source and tool-kit
paths because preflight rejects symlink ancestry.
[Debian 12 trial receipt](../manifests/148a63d-bookworm-preflight.json)

For the newer private 42-file trial set with GKI sources, replace the 41-file
receipt SHA-256 in the download check with the published 42-file receipt pin.
The ROM, operator archive and expected preflight hashes are identical.
[42-file delivery](CANDIDATE_PACKAGING.md#private-trial-delivery-with-the-verified-kernel-source-companion)

### Prepare a Vendor policy archive offline

Use the current source checkout's preflight with the reviewed format 4 archive,
the exact stock OTA images and the matching Recovery recipe and kit. Add
`--vendor-tools /path/to/vendor-tools` to the preflight command. Put the
pinned `fsck.erofs` and `mkfs.erofs` executables at the root of that
directory. On Debian 12, build the
[reviewed Debian 12 pair](AVB_IMAGE_ASSEMBLY.md#build-the-pinned-erofs-tools-on-debian-12).
Use the [Vendor tool tree layout](AVB_IMAGE_ASSEMBLY.md#rebuild-the-complete-vendor-image-without-signing-keys)
for its AVB script, FEC executable and runtime.

The preflight reconstructs Vendor and Recovery locally. It checks the complete
AVB chain with the expected root key and emits the eight prepared images
and their hashes. The optional saved-layout check supports slot A for this
format. It requires all eight restore files, including the original
`vendor.img` whose hash matches the saved `vendor_a` capture. The fit
receipt reports on the saved geometry and local files. A production receipt
can stage the separately pinned six-image candidate and two-image bootstrap
proofs for slot A. Host tests cover the eight-image install and restore path.
Physical installation with the Vendor image and recovery re-entry still
require qualification.

An isolated Debian 12 replay from the extracted
[operator source companion](CANDIDATE_PACKAGING.md#build-the-refreshed-operator-source-companion)
reconstructed all eight images byte for byte. The saved layout and restore
checks passed for slot A. The writer refused the temporary-key rehearsal
before creating writer inputs. [Operator source replay](../manifests/148a63d-operator-source-replay.json)

### Check a saved layout and restore files

Add these options to the same local preflight command:

```sh
--fit-slot a \
--fit-inputs /private/saved-capture \
--fit-capture-sha256 <trusted-capture-json-sha256> \
--fit-lpdump /tools/host/bin/lpdump \
--fit-lpdump-sha256 <trusted-lpdump-executable-sha256>
```

Keep `capture.json`, `super-prefix.img` and the restore files in `old-images/`
inside the private capture directory. The standard candidate requires seven
files, and the Vendor policy candidate requires eight. Use the reviewed native `lpdump` with
its matching shared libraries. The
[Linux x86-64 host tool companion](#native-layout-reader-for-linux-x86-64)
provides that executable and its Android libraries. For the explicit target slot, preflight checks
both saved LP views, the allocated layout, each candidate and restore size,
each saved restore hash and every untouched stock-reference hash. The pinned
capture must also include a valid digest for every allocated logical
partition in both slots. The check confirms that target extents start beyond
the captured metadata prefix. A mismatch
stops preflight before it stages output.

The `saved_capture_fit` record binds the results to the capture, metadata and
tool hashes. This is an offline receipt for the saved state. Recovery transport,
capture freshness and device authorization are separate checks.

### SDK Platform-Tools for Linux x86-64

The tested host uses Google Platform-Tools **37.0.1**, build
`15733141`. Fetch Google's versioned archive into a fresh directory and
verify it before extracting the executables. [Android SDK release notes](https://developer.android.com/tools/releases/platform-tools)

```bash
set -euo pipefail
sdk_tools=$(mktemp -d)
(
  cd "$sdk_tools"
  curl -fLSs --proto '=https' \
    https://dl.google.com/android/repository/platform-tools_r37.0.1-linux.zip \
    -o platform-tools-r37.0.1.zip
  sha256sum -c --strict <<'SDK_ARCHIVE_HASH'
d230f13842f60f782a8645f9c813f8f845bf36089ea7289f28c48f17979313f1  platform-tools-r37.0.1.zip
SDK_ARCHIVE_HASH
  unzip -q platform-tools-r37.0.1.zip platform-tools/adb platform-tools/fastboot platform-tools/source.properties
  grep -Fx 'Pkg.Revision=37.0.1' platform-tools/source.properties
  sha256sum -c --strict <<'SDK_BINARY_HASHES'
a902be8f45c6c62e76c9efaf6947a0fa747c9cabd89a2ac8e0d16ecb30b3ed01  platform-tools/adb
a686e2c7e8dc9cf4cba0cb8a2eef05f7b2bd682c925abd032fe203215d80b618  platform-tools/fastboot
SDK_BINARY_HASHES
  ./platform-tools/adb version
  ./platform-tools/fastboot --version
)
```

Pass `$sdk_tools/platform-tools/adb` to the inspector and use the ADB
digest from the command above. A fresh extraction matched the ADB and
Fastboot already used on the build host. The packaged inspector used that
ADB over authorized USB and declined to capture partitions from an
Android session. Fresh Recovery and Fastboot checks remain pending.
[Platform-Tools verification](../manifests/148a63d-host-platform-tools.json)

### Native layout reader for Linux x86-64

Use `jarvis2-host-lpdump-linux-x86_64.tar.gz` from the verified download set,
identified by the [neutral r2 receipt](../manifests/current-neutral-artwork.json).
Extract the verified archive into a fresh directory. Keep `bin/` beside
`lib64/` and verify the complete contents with `sha256sum -c --strict SHA256SUMS.txt`
from the extraction directory. Give the preflight the absolute path to
`bin/lpdump` and the executable digest from the receipt. The linker loads the
included Android libraries from `lib64/` and uses the host's glibc and
`libgcc_s`. Debian 12 and 13 x86-64 were tested. If running in a minimal
chroot or container, provide a normal `/proc` mount so the Debian 12 loader
can resolve the executable-relative library path.

To compile a local copy, use the [pinned Android source setup](CURRENT_REPRODUCTION.md#source-and-inputs)
and build `lpdump-host` after `lunch lineage_jarvis2-ap2a-userdebug`. The Linux
host executable is `out/host/linux-x86/bin/lpdump`. The supplied tool's
[source inventory](../manifests/lpdump-host-source.json) identifies its exact
Soong inputs, installed files and notices. A local build requires its own tool
hash and validation. The preflight receipt records the hash of the tool used.

## Supported contract and prerequisites

### Obtain the exact r2 Recovery helper

Use the verified `system.img` from the r2 host preflight. With `fsck.erofs`
on the Linux host, extract the ARM32 `dmctl` and check its digest. Set
`preflight` to the prepared output directory.

```bash
set -euo pipefail
preflight=/path/to/r2-preflight
work=$(mktemp -d)
printf '%s  %s\n' 7f70da4e3d00ddce8fe3a4ca166c5e7d2d4ff0ddf98733a72bbd5a95fd5e1d42 \
  "$preflight/images/system.img" | sha256sum -c -
fsck.erofs --no-preserve --extract="$work/files" "$preflight/images/system.img"
helper="$work/files/system/bin/dmctl"
printf '%s  %s\n' ae2a55597be5ec41737e9e0c89153dbc24a43b8a8b580c37303a76b65017c56e \
  "$helper" | sha256sum -c -
printf 'Verified host copy at %s\n' "$helper"
```

The exact binary ran in the earlier development Recovery. In the locally
reconstructed r2 LCARS ramdisk, the ARM32 linker and six direct shared
dependencies export all 117 required dynamic symbols. Actual execution
and device-mapper behavior in LCARS still require hardware qualification.
[Exact helper and rollback receipt](../manifests/neutral-r2-rollback-matrix.json)

For the prepared **148a63d** image, use the same extraction command with
system image SHA-256
`cea72b2cb03e46ed7594148631270c73ab8d420a4a484cacfd2bce901f9f2c5e`.
The ARM32 helper has the same digest as above. A fresh extraction from the
signed ROM reproduced it.

In an isolated ARM emulator, the exact helper ran `help` from `/tmp`
with the signed Recovery shell trial's linker and shared libraries.
`list devices` reached `/dev/device-mapper` and returned the expected error
because no mapper device was attached. Removing `libbase.so` in a separate
control failed at the linker. On-device staging, SELinux permission and
mapper enumeration remain to be tested.
[Signed Recovery helper readback](../manifests/148a63d-recovery-dmctl-startup.json)

The separate guarded ARM64 RAM recovery uses an ARM64 `dmctl` linked against
its own recovery libraries. An ARM32 binary needs a linker absent from that
environment. The live read-only slot A rehearsal used the ARM64 helper with
SHA-256 `9f19336e3c34683bf8bb67703976289212a4940183d0e92850f523371b8a4251`.
It used the guarded RAM boot image with SHA-256
`b5b15daaa93b43e6f5102349ca9099e7b622b99a100cde82825f93a90c24892b`.
Both were reproduced byte for byte from the pinned Android build, stock OTA
and Alpine inputs using the published recovery source and recipe. Both
hardware dry runs kept eMMC read-only.
[Guard v6 replay and ARM64 helper recipe](https://github.com/firejackson1/jarvis2-os/blob/fd1b5ba46717326c8d9ede4ee355dd70eced9078/replay/guard-v6/README.md)

Installed stock-derived Recovery can enumerate and accept a reboot even when
its shell subprocess fails. The exact LCARS ramdisk preserves the stock ADB
configuration and policy, which denies the daemon's `setcurrent` request.
An unsigned offline control adds that permission for the existing transition
to the ordinary shell domain. The control preserves authentication and root
settings. The guarded RAM Recovery is the path that passed the root-shell
read-only rehearsal, and an installed-recovery shell fix needs hardware
qualification.
[Installed Recovery ADB evidence](../manifests/148a63d-installed-recovery-adbd.json)

A later private trial pairs the updated Recovery with a regenerated
`vbmeta.img`. The matching signed pair passed host AVB checks with
the exact other 148a63d images. Both mixed pairs failed. The two files
belong to that exact complete image set. The original candidate download
still uses its original Recovery and `vbmeta.img`. The trial's fit uses a
saved slot A capture, with fresh snapshot and hardware checks still pending.
[Signed Recovery trial](../manifests/148a63d-recovery-shell-avb-trial.json)

The shell trial is limited to authenticated shell diagnostics. Its exact
policy denies the ordinary ADB shell permission to open the mapper control
node and mapped block devices, search the OTA metadata directory, or use
`CAP_SYS_ADMIN`. The recovery process has separate permissions. The
trial retains `ro.secure=1`, `ro.debuggable=0` and `ro.adb.secure=1`.
A successful shell or helper startup therefore leaves the writer's idle
root Recovery and block-access requirements unfulfilled. The separate
guarded RAM environment is the qualified read-only layout route to date.
[Signed-trial access check](../manifests/148a63d-recovery-installer-access.json)

A separate operator must qualify recovery transport and stage a reviewed native
`dmctl` executable in recovery RAM or a supported existing location. Its exact
path/hash is pinned by the capture. The writer does not stage that executable,
enter recovery or mount metadata. Cached ABI/dependency inspection alone does not
prove the helper executes in recovery; that remains an independent prerequisite.

Every preflight and write boundary requires the exact USB serial in `adb devices
-l` with explicit `device` or `recovery` state and a USB transport, matching `get-serialno`, UID0, the captured current slot,
a recovery process, no completed Android boot and no Android/update/snapuserd
processes. An existing process reported as `dd` also blocks all operations,
including resume and restore: a device-side writer may survive a lost USB shell.
The tool never kills it. Wait for independently verified writer quiescence before
retrying; absence of a host ADB command is not evidence that device I/O stopped.
The exact recovery `ps -A -o NAME` behavior must be qualified to expose the native
writer as `dd`. Busybox/wrapper forms reported under another name are unsupported
by this narrow guard and remain an explicit operator quiescence prerequisite.
No vendor-adbd child-termination behavior or generic process exclusion is assumed.
Explicit target slot is separate from current slot; no activation is
performed even when a complete inactive slot is selected.

`/metadata` must already be mounted from its verified physical partition as
F2FS, read-only, with `norecovery` or `disable_roll_forward` explicitly visible in
mountinfo. Unmounted, writable, wrong backing, unknown filesystem/options or
rollforward-enabled state fails closed. The metadata mount root must be `/`;
subdirectory binds and any nested mounts under `/metadata` are rejected because
they can hide persisted snapshot state. The writer does not attempt to repair
or obtain this state. Normal Android mounts metadata writable; observations there
are not a substitute for this recovery prerequisite.

Only these persisted OTA shapes are accepted under that verified mount:

- `/metadata/ota` absent;
- an empty real `/metadata/ota` directory;
- a real `/metadata/ota` directory containing only a real empty `snapshots/` directory.

Any state/lock/indicator file, symlink, snapshot content or unknown shape is
rejected. Missing state on this verified filesystem means None according to the
pinned snapshot implementation; a missing path on an unmounted filesystem proves
nothing. Fastbootd's HAL-only `snapshot-update-status:none` is not substituted
for persisted-state verification. No arbitrary protobuf state parser is provided.

The operator-pinned host ADB and native lpdump binaries must be supplied with
SHA256 pins. Native lpdump parses a fresh bounded super prefix read through
exec-out, with exact length/hash checks; mixed stderr or a partial capture fails.
The existing slot planner validates both native JSON/text views, complete target
allocation, sector geometry, linear extent bounds/overlaps and exact image budgets.
The live super identity/capacity must match those views. All target extents must
also lie beyond the entire captured protected prefix.

The live by-name resolution, major/minor, size and sysfs partition extents of
super and protected physical partitions are checked. Only disjoint partitions
on one verified parent disk are supported. Existing known linear maps matching
the fresh LP tables may remain; aliases of target partitions are checked by
major/minor against mountinfo. Unknown, nonlinear, verity, COW or snapshot maps
fail closed in this first increment. Normal verity maps need additional recovery
qualification rather than an invented capture-only validation. Existing foreign
maps are never deleted. Only matching operation-specific `j2i_...` linear maps
may be recreated writable; all map tables are cross-checked against the planner.

## Private capture and externally reviewed installation proof

### Back up an existing qualified Recovery session

After separately authorizing and qualifying read-only Recovery access, run the
capture tool against the explicitly selected complete slot. Use an already
running authorized USB ADB session and the path and hash of a Recovery
`dmctl` whose execution has been independently qualified. Use a private host
filesystem with enough space for the full-size restore files.

```sh
python3 tools/capture-recovery.py \
  --serial <exact-USB-serial> --slot a \
  --adb /path/to/adb --adb-sha256 <trusted-adb-sha256> \
  --lpdump /path/to/bin/lpdump --lpdump-sha256 <trusted-lpdump-sha256> \
  --dmctl /tmp/<qualified-recovery-helper> --dmctl-sha256 <trusted-dmctl-sha256> \
  --output /private/fresh-rollback
```

The tool requires matching native layouts and clear snapshot evidence. It reads
physical sizes and hashes, streams logical extents from super in logical order,
and saves the seven standard restore images for the selected slot. It compares
the live hashes again and rechecks Recovery state, snapshot observations and
geometry.
The capture never mounts storage, runs dmctl, creates mappings or changes a
device block. It publishes a private host directory only after validation.
Include no capture files or hashes in public release assets.

For the format 4 Vendor policy candidate, add `--include-vendor` to the command
with `--slot a`. Allow space for the eighth full-size image, `vendor.img`. The
tool already reads Vendor extents to record and verify their hashes. This option
also saves those bytes on the host for the eight-image offline fit check.
The live installer and restore commands accept the standard restore sets.

Keep the resulting `capture.json`, `super-prefix.img` and `old-images/` together
for [local fit verification](#check-a-saved-layout-and-restore-files). Review
the capture and the exact candidate separately before any device install.
The capture makes no determination of project trust or installation approval.

### Recheck a backup copy offline

Keep the capture receipt's `capture_sha256` separately from the backup. Put a
copy of the backup on a second storage device and verify it from the source
checkout. Use the original hash from the capture receipt.

```sh
python3 tools/capture-recovery.py verify \
  --slot a --backup /private/rollback-copy \
  --capture-sha256 ORIGINAL_CAPTURE_SHA256
```

This reads the copied super prefix and every required raw restore image.
It checks their lengths and hashes against the pinned capture, and matches the
image records to the requested slot. It supports the legacy five-image set,
the standard seven-image set, and the eight-image slot A Vendor set. No ROM
download, Recovery connection, ADB, or native layout reader is needed. The
result verifies the saved bytes. The [saved-layout fit check](#check-a-saved-layout-and-restore-files)
and an authorized hardware rollback rehearsal are separate steps.

### Capture and proof records

Capture is JSON with these fields:

| Field | Required content |
|---|---|
| `format` | Literal integer1 |
| `serial`, `current_slot` | Exact USB identity and observed `a` or `b` |
| `super` | `path`, integer `major`, `minor`, `bytes` |
| `physical` | Complete inventory listed below; each record adds `sha256` to the super record shape |
| `metadata_prefix` | Exact `bytes` and `sha256`; sector-aligned, at most16MiB, covering both LP views and their backups |
| `logical_sha256` | Full hashes for every allocated logical partition in the native LP views; zero-extent entries omitted |
| `old_files` | Five standard restore images, seven with a bootstrap transition, or eight for the reconstructed Vendor route on slot A. Each contains positive integer `bytes` and lowercase `sha256`. |
| `dmctl` | Qualified recovery executable `path` and SHA256 |

The physical inventory is both A and B for `bootloader`, `boot`, `init_boot`, `vendor_boot`,
`dtbo`, `oem`, `odm_ext`, `vbmeta`, `vbmeta_system`, plus shared `misc` and `metadata`. Every record
is a real physical partition path and exact full hash/size, not a symlink or an
inferred slot alias. Capture after the recovery and read-only metadata state are
established: older Android-time metadata/misc hashes may legitimately differ and
must not be silently accepted. Preserve a complete independently verified restore
set externally. Supply the writer with exactly the restore files for its reviewed targets.
Bootloader partitions are protected by identity/size/geometry/hash checks only;
bootloader write or restore images are never accepted. On this model `dt_a` and
`dt_b` both alias `/dev/dtb`, a character/pseudodevice rather than distinct GPT
block partitions. These aliases are explicitly untargeted and outside this block
writer inventory. No DTB command, pseudo-device write or restore API is provided.

Candidate proof JSON must be externally reviewed and pinned by the caller, with:

```text
passed: true
avb_offline_verified: true
foundation_compatible: true
capture_sha256: <trusted exact capture file hash>
target_slot: a | b
files: {system.img, system_ext.img, product.img, vbmeta_system.img, vbmeta.img}
```

Each file record contains exactly `bytes` and `sha256`. These declarations require
independent AVB, reference/foundation, intended content/metadata and signing-key
review. The writer validates the proof pin and actual bytes; it does not turn
self-authored booleans into authenticated project trust or hardware acceptance.
The general packaging receipt alone is not this capture-bound installation proof.

Local old/new directories must contain exactly their declared regular raw files,
without symlink ancestry. Lengths/hashes must match; sparse input is rejected.
Write sizes must be unchanged and multiples of4096. Old restore bytes must match
the captured target hashes and freshly verified live old state before a new run.

The five-image owner-compatible route preserves existing bootstrap/recovery.
A stock-compatible public candidate installed over custom bootstrap requires an
explicit separately pinned transition proof for `init_boot.img` and
`vendor_boot.img`, separate transition images, and both old images in the restore
set. That proof must bind the same capture/slot **and exact candidate proof hash**
using `candidate_proof_sha256`, and literally declare `passed`,
`foundation_compatible` and `recovery_transition_reviewed` true. This seven-target
route changes target-slot recovery; the old custom recovery transport does not
qualify the replacement stock recovery or its USB restoration route.

The format 4 Vendor route is restricted to slot A. The candidate proof includes
`vendor.img` and `vendor_policy_reconstructed: true`. Both proofs must bind
the same pinned preflight and review. The exact bootstrap transition and all
eight restore images are required. The writer verifies the original Vendor
hash against the capture and rejects a mounted alias of the target.

### Stage writer inputs from a pinned review

For an exact production LCARS preflight with the saved-fit option, the host
can derive the paired proof files from an independently reviewed record. The
approved review identifies the exact preflight, capture and requested slot.
Reviewers must check the intended content, expected signing keys, device
identity, recovery transition and restore path before issuing this record.

```json
{
  "format": 1,
  "kind": "jarvis2-reviewed-lcars-transition",
  "target_slot": "a",
  "preflight_sha256": "<trusted preflight verification.json digest>",
  "capture_sha256": "<trusted capture.json digest>"
}
```

Save the record outside Git and obtain its file digest through the reviewer.
Hashing an unreviewed local record does not authenticate it. Given the pinned
record and capture, run this offline command:

```sh
python3 tools/stage-lcars-writer-inputs.py \
  --preflight /private/prepared-lcars \
  --preflight-sha256 <trusted-preflight-receipt-sha256> \
  --capture /private/saved-capture \
  --review /private/reviewed-transition.json \
  --review-sha256 <trusted-review-sha256> \
  --lpdump /tools/host/bin/lpdump \
  --output /private/fresh-writer-inputs
```

The command rehashes all seven or eight images and reruns the native saved-fit and
backup checks against the reviewed receipt. A successful result writes
`candidate-proof.json`, `transition-proof.json` and `writer-inputs.json` to
the fresh output. The last file supplies both hashes needed by the writer.
All files and hashes remain bound to the original capture and reviewed slot.
This host-only handoff cannot obtain installation approval or establish live
Recovery access. A device trial still needs a fresh capture and separate
explicit authorization.

## Command interface for later qualification

Inspect `python3 tools/install-candidate.py --help` locally. Required arguments
are capture/path pin, candidate-proof/path pin, explicit slot, new and old image
directories, fresh host journal path, pinned ADB and lpdump paths/hashes. Optional
transition proof/pin/images must be supplied together. No hardware command recipe
is approved here. Qualify the exact tools and operator prerequisites first.

The host journal must be outside the repository and image inputs, on durable
storage, not in device userdata or recovery RAM. It is private, mode0600, with
capture/proof/transition/slot bindings, append records and file/directory fsync.
A fresh run refuses an existing journal; use explicit `--resume` for that same
operation, including after a successful dry-run.

Long RAM transfers and full hashes precede a fresh identity/mount/map/staging
boundary check. Ambiguous stacked mounts are refused. Immediately before each
persistent write the journal records `before_write`; after complete
fsync and full-target hash readback it records `verified`. Recovery `/tmp` and each staging destination must be under a writable
rootfs/ramfs/tmpfs mount, with no symlink redirection; regular RAM leftovers may
be replaced on resume, while other object types fail closed. Data is RAM-staged,
hashed, then written with explicit4096-byte block count bounded to the exact
partition size. The sequence is System, System Ext and Product, followed by
Vendor on the reviewed slot A route, then any bootstrap transition and the
two vbmeta images. Protected prefix, physical partitions and every
non-target allocated logical partition are checked before writes and at completion.
No automatic boot follows success or failure.

Resume hashes every target and classifies it as old, new or partial. Completed
new targets are retained; old targets are written as needed. Partial bytes are
accepted only when the **last per-target event** is a bound pending `before_write`;
a historical attempt followed by `verified` cannot authorize later corruption.
Every target is reclassified at write boundaries, not only at initial preflight. Explicit
`--resume --restore --execute` instead writes the pinned old set, without first
finishing installation. Both old/new inputs and proofs remain required. Changed
proof/capture, protected state, journal binding or unknown target data fails
closed.

An interrupted host append can leave one unterminated line. Resume accepts it
only when the complete prior records bind the same operation and the tail is
a byte prefix of a possible record for the pinned inputs. The tail contributes
no write intent. A resume dry-run reports the ignored byte count and preserves
the entire journal. An executing resume first rechecks the Recovery state and
partition hashes. At its next journal append it confirms the original journal
bytes, removes only the unfinished tail, and syncs the new complete record.
Malformed complete records and unexplained tail bytes still stop the writer.
Preserve rejected journals for inspection.

## Evidence and interruption limits

Run only the file-backed host qualification now:

```sh
python3 -m unittest discover -s tests -p test_candidate_install.py -v
```

Tests exercise the production command flow through a fake ADB implementation,
including a completed write followed by a partial write/disconnect, a pending
resume/restore refused while a surviving `dd` is present, quiescent resume,
direct restore, a torn verification record and write-intent refusal, seven-target
transitions, complete inactive-slot support, empty-slot refusal, known linear
maps, mounted aliases, protected B/metadata,
changed proofs and invalid recovery/snapshot state. Native lpdump is replaced by
validated synthetic views in this harness; its parser has its own regression
suite. A/B fixtures contain distinct per-partition bytes, and tests inspect actual
write ranges and protected B logical bytes as well as physical partitions/prefix.
This is not actual recovery ABI, USB, persistence or power-cut qualification.
A quiescent, trusted recovery is required; these checks do not provide kernel-atomic
exclusion against another privileged process changing mounts/maps/files concurrently.

The five/seven writes are not atomic. Vbmeta last provides no power-loss guarantee.
A loss before recovery is re-entered may leave a nonbootable/mixed set; B may be
empty, boot retry/fallback behavior may intervene, and changing bootstrap may
remove the previously working recovery. Re-entry, recovery root USB, read-only
metadata setup, journal durability across real host power loss and interrupted
hardware restore must be qualified independently. If prerequisites no longer
hold, the writer stops; it does not boot, repair LP metadata, switch to B or wipe.
