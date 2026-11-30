<!-- SPDX-License-Identifier: Apache-2.0 -->
# Offline vanilla image assembly

`tools/assemble-avb-images.py` wraps three caller-verified raw EROFS files in the
AVB policy of an authenticated coherent baseline or stock templates, then signs its two parent
vbmeta images with explicitly supplied user keys. It does not rebuild filesystems,
copy Google files, install, flash, select slots, alter LP metadata or query devices.

Authenticate the baseline, all unchanged references, new payloads and host tools
independently. A root-key pin checks the operator's expected AVB public-key blob;
it does not authenticate payload intent or establish hardware acceptance. The
caller must verify the new filesystem contents, APK/APEX signatures, metadata,
provenance and compatibility before assembly. These checks are not inferred from
EROFS structure or a successful AVB signature.

## Inputs and supported layout

Supply exact-size baseline `system.img`, `system_ext.img`, `product.img`,
`vbmeta.img` and `vbmeta_system.img`, plus every unchanged image referenced by its
AVB graph. All paths must be regular files without symlink ancestry; hardlinked
or otherwise aliased input identities are rejected. Baseline leaves need valid
raw EROFS geometry and unsigned AVB footers. New inputs must be raw single-device
4KiB EROFS files whose lengths exactly equal their filesystem block geometry.
Sparse images, existing AVB footers, trailing bytes and unsupported features are
rejected. Native `fsck.erofs` checks each new payload.

The supported baseline binds product from root vbmeta and system/system_ext from
its root-bound vbmeta_system child. Parents use SHA256_RSA2048 or SHA256_RSA4096;
verification-disable flags and public-key metadata are unsupported. Leaves use
SHA256/SHA512, 4KiB data/hash blocks and dm-verity version1. Duplicate or ambiguous
changed-image descriptor roles fail closed. Other references are kept unchanged.

Exact partition budgets come from baseline file lengths. Assembly preserves leaf
salts, hash algorithms, FEC policy, properties, rollback indices, parent algorithms,
flags, rollback locations, release strings and unchanged descriptors/chain keys.
The three userspace hashtrees and intended vbmeta_system public key are
replaced; an explicit property policy also updates exactly nine userspace properties. The root key defaults to preservation; `--allow-root-key-change` permits
an explicit new output-root pin but does not enroll it in hardware.

Use the matching Android host `fsck.erofs`, `avbtool`, OpenSSL runtime and pinned
AVB Python source in this layout:

```text
external/avb/avbtool.py
out/host/linux-x86/bin/fsck.erofs
out/host/linux-x86/bin/avbtool
out/host/linux-x86/bin/fec
```

For a baseline with FEC, keep `fec` executable and preserve its matching shared
libraries under `lib64/`. The checked stock profile uses FEC. Authenticate host
binaries as well as source. The reviewed AVB source pin is in
`manifests/avb-test-tool.json`. Keep the composer and its companion profile,
audit, package-verifier and signing-metadata helpers beside this tool.
Python bytecode writes are disabled while importing the AVB source.

## Run

Use explicit user-owned RSA keys outside the repository and output. The tool
never generates, searches for or copies private keys. Supply noninteractive key
access through an operator-managed private workspace; do not expose passphrases
in commands or logs. Never supply project private keys.

```sh
python3 tools/assemble-avb-images.py \
  --base-images /inputs/authenticated-baseline \
  --payloads /inputs/verified-raw-erofs \
  --references /inputs/unchanged-references \
  --tool-tree /tools/android-layout \
  --avbtool-source-sha256 <trusted-avbtool-python-sha256> \
  --root-key /private/user-keys/root.pem \
  --system-key /private/user-keys/vbmeta_system.pem \
  --baseline-root-sha256 <trusted-baseline-avb-public-blob-sha256> \
  --output-root-sha256 <intended-output-avb-public-blob-sha256> \
  --output /work/fresh-assembled-images
```

Root pins are SHA256 of **AVB-format public-key blobs**, not PEM/SPKI/certificate
fingerprints. The payload directory contains exactly the three named inputs used
by this layout; unrelated files are not consumed. Output must be fresh and outside
the repository/tool bundle and every input directory.

Review `assembly.json`, both full AVB audit reports and tool logs. A successful
result contains five exact-size files in `images/`. The baseline audit, or stock-template signature/reference verification described
below, precedes private-key use and signing. Every raw payload prefix is hashed before/after the
footer append; all baseline, unchanged reference and new payload input hashes are
rechecked after the final audit. Failed/partial outputs are not release artifacts.

## Public stock-template mode

This mode requires **no private owner capture and no old stock system, system_ext
or product files**. Supply the original stock root and child templates as
`vbmeta.img` and `vbmeta_system.img` in a separate input directory, all eleven
stock reference images, and the three new raw EROFS payloads. Use:

```sh
python3 tools/assemble-avb-images.py \
  --stock-templates /inputs/stock-vbmeta-templates \
  --stock-profile manifests/avb-stock-15640252-profile.json \
  --stock-profile-sha256 <trusted-stock-profile-sha256> \
  --userspace-policy manifests/avb-userspace-property-policy.json \
  --userspace-policy-sha256 <trusted-property-policy-sha256> \
  --payloads /inputs/verified-raw-erofs \
  --references /inputs/stock-15640252-images \
  --tool-tree /tools/android-layout \
  --avbtool-source-sha256 <trusted-avbtool-python-sha256> \
  --root-key /private/user-keys/root.pem \
  --system-key /private/user-keys/vbmeta_system.pem \
  --baseline-root-sha256 <trusted-stock-avb-public-blob-sha256> \
  --output-root-sha256 <intended-output-avb-public-blob-sha256> \
  --allow-root-key-change \
  --output /work/fresh-stock-compatible-images
```

The reviewed stock profile contains metadata only: exact template and eleven
reference hashes/sizes, output budgets, explicit unbound references and a fresh
leaf release string. Stock template files have a signed vbmeta block followed by
zero padding to 2MiB; independently obtained stock inputs must match the complete
profile pins. No firmware or signed template bytes are shipped in this repository.
The templates originate from stock build15640252, not the private custom recovery.
The profile's stock root public-key-blob SHA256 is
`17361044c25d76ae666a73c8e0249833d447c913980388fa667f21d037b72ec7`.
A separately reviewed layout/profile is needed for different inputs or budgets.

The stock profile uses the following userspace budgets and two 2,097,152-byte
vbmeta partitions. The three userspace budgets agree with the saved slot A
layout. A fresh device preflight must verify the current layout.

| Partition | Budget (bytes) | Maximum EROFS payload (bytes) | Native `userdebug` payload (bytes) | Space left (MiB) |
| --- | ---: | ---: | ---: | ---: |
| System | 483,131,392 | 475,418,624 | 440,680,448 | 33.1 |
| SystemExt | 96,161,792 | 94,560,256 | 61,980,672 | 31.1 |
| Product | 541,949,952 | 533,315,584 | 109,912,064 | 403.8 |

The stock templates bind SHA-256 hashtrees, 4,096-byte blocks and two FEC
roots for all three partitions. After checking the template signatures and
the parent-to-child key, reproduce each limit using the pinned Android AVB
tool and the partition's budget in bytes. Round the result down to a
4,096-byte boundary.

```sh
avbtool add_hashtree_footer --partition_size "$budget" --algorithm NONE \
  --block_size 4096 --hash_algorithm sha256 --fec_num_roots 2 --calc_max_image_size
```

Each complete native unsigned image matched its readback SHA-256. Its
file length matched its EROFS block geometry. Repeat the fit check on the
production build and the regenerated signed images.
[Native fit receipt](../manifests/148a63d-corrected-native-avb-fit.json)

Stock-template verification checks both signatures, the root pin, child key
bindings, and unchanged reference descriptors before any signing. Every one of
the eleven reference files must match its complete-file pin. Exactly ten are
AVB-covered; `odm_ext` is explicitly pinned but absent from the original signed
graph. The verifier neither invents a binding nor describes those bytes as
AVB-authenticated. Any unexpected unused, missing or misdeclared reference fails.

Only the three replaced hashtrees are skipped during input-template checking.
`replaced_baseline_leaf_bytes_verified:false` records this deliberately limited
proof. New leaf footer policy is explicit: algorithm NONE, flags0, rollback0,
location0 and the profile's reviewed release string. Hash algorithms, salts,
geometry and FEC policy come from the signed stock parent descriptors; no old
leaf header/bytes are assumed. Parent security headers, rollback and chain
locations, stock bootstrap properties and unchanged descriptor/key bytes remain
unchanged. The final full AVB auditor checks the complete newly assembled graph.

## Bind a locally reconstructed LCARS Recovery

To include LCARS in a stock-template assembly, add both options below to the
same command. Keep the original stock `vendor_boot.img` in `--references`
for the baseline verification.

```sh
--lcars-vendor-boot /work/reconstructed/vendor_boot.img \
--lcars-vendor-boot-sha256 <trusted-complete-lcars-image-sha256>
```

Use the 64 MiB image with its AVB hash footer from the pinned local Recovery
recipe. The assembler checks the complete-image pin, payload hash, and stock
salt, algorithm, flags, properties and rollback policy. It first verifies the
original stock chain and then changes the root `vendor_boot` binding alongside
the usual userspace assembly. The final audit uses the reconstructed Recovery
bytes. The `lcars_vendor_boot` record in `assembly.json` identifies both
inputs. Only the five ROM images go in `images/`. Keep the approved plug-in and
notice archive with the packaging proof so recipients can recreate the same
Recovery image from their local stock inputs.

## Dynamic userspace properties

Stock mode requires the pinned `avb-userspace-property-policy.json`. Coherent
baseline mode accepts the same `--userspace-policy` and SHA256 arguments; without
them its original property-preservation behavior is unchanged. Use the explicit
policy whenever a new payload changes build identity or security patch.

The assembler extracts each supplied raw payload with native fsck.erofs into a
private temporary directory and reads only its canonical build.prop:
`system/system/build.prop`, `system_ext/etc/build.prop` and
`product/etc/build.prop` relative to the respective image roots. Fingerprints and
releases come from `ro.<partition>.build.fingerprint` and
`ro.<partition>.build.version.release`. All three AVB security-patch values
explicitly come from **system** `ro.build.version.security_patch`; no absent
partition-specific value is invented. Dates and fingerprints are never hardcoded.
Malformed/duplicate properties, missing sources, symlink paths and unexpected
policy schema fail closed.

Exactly fingerprint, os_version and security_patch are applied to all three new
leaf footers and their owning root/child descriptors. Missing allowed properties
are added; duplicate/misplaced allowed keys fail. Every other property and
bootstrap descriptor is preserved. The report records the nine selected values
and policy pin. This checks build-property coherence, not the broader correctness
of applications, filesystem metadata, security patch contents or declared dates.

## Reproduce the vendor-policy payload

The vendor policy rehearsal uses the exact stock 15640252 `vendor.img`
obtained locally from the full OTA. The rebuild command runs as an ordinary
user. It recovers owners, modes and SELinux labels directly from the original
image and supplies them in the archive used by `mkfs.erofs`. This preserves
nonstandard symlink modes and the stored label bytes.

Use `fsck.erofs` and `mkfs.erofs` from the Debian 13 amd64
`erofs-utils_1.8.6-1` package. Its SHA256 is
`81042b8c0c3eb63699aa7d0763dceedc675a747d9f5cfebf914b4160233f411e`.
Use the installed executables or extract the package with `dpkg-deb -x`
on a host with the package's runtime libraries.
[Debian package](https://deb.debian.org/debian/pool/main/e/erofs-utils/erofs-utils_1.8.6-1_amd64.deb)

The [rehearsal manifest](../manifests/148a63d-vendor-policy-image-rehearsal.json)
pins the stock image, both tools, the original and changed CIL, and the expected
raw output. The output parent directory must exist outside the source checkout.

```sh
python3 tools/rebuild-vendor-policy-image.py \
  --stock-vendor /inputs/stock-15640252-images/vendor.img \
  --fsck-erofs /tools/erofs-1.8.6/fsck.erofs \
  --mkfs-erofs /tools/erofs-1.8.6/mkfs.erofs \
  --output /work/vendor.erofs
```

This produces a 79,581,184-byte raw filesystem. The change works with the
matching platform, System Ext and Product controls from the
[native strict policy replay](../manifests/148a63d-native-user-strict-replay.json).
In stock-template assembly, pass `--vendor-policy-payload /work/vendor.erofs`
to include that exact payload. Keep the original `vendor.img` in
`--references` so the assembler can authenticate the stock chain and use its
vendor hashtree policy. The command adds a sixth output, `images/vendor.img`,
and updates the root vbmeta vendor binding. It retains the existing LCARS
Recovery option and the nine userspace property updates.

Use the matching `fec` from the pinned
[Google kernel build tools](../manifests/kernel-gki-14657224.xml), project
`prebuilts/kernel-build-tools`, at `linux-x86/bin/fec`. Preserve its matching
`lib64` runtime. The assembler pins the raw vendor payload, the `fec` tool
and the complete 81,158,144-byte vendor output. The installer and rollback
operator still cover seven targets. The six-image output is an offline
assembly candidate.

### Rebuild the complete Vendor image without signing keys

Add `--avb-tool-tree` to reproduce the complete Vendor image for the assembly
that already binds the reviewed policy payload. The tool tree contains
`external/avb/avbtool.py` from the [AVB source pin](../manifests/avb-test-tool.json)
and `out/host/linux-x86/bin/fec` pointing to the pinned kernel-build-tools copy.
Keep that FEC executable under its original `linux-x86/bin` directory next
to the matching `linux-x86/lib64` directory.

```sh
python3 tools/rebuild-vendor-policy-image.py \
  --stock-vendor /inputs/stock-15640252-images/vendor.img \
  --fsck-erofs /tools/erofs-1.8.6/fsck.erofs \
  --mkfs-erofs /tools/erofs-1.8.6/mkfs.erofs \
  --avb-tool-tree /tools/pinned-android-assembly \
  --output /work/local-reconstruction/vendor.img
```

The command pins the AVB script, FEC executable and its C++ runtime. It uses
the stock leaf parameters to reproduce the 81,158,144-byte image with the
reviewed hashtree and FEC. The independently signed root vbmeta authenticates
the matching Vendor descriptor. Verify the full chain with its expected root
key before using the result in any installer review. This command runs on a
host and produces a local file. A production preflight can then stage the
[eight-image slot A writer inputs](CANDIDATE_INSTALLATION.md#stage-writer-inputs-from-a-pinned-review).
The eight-image path has file-backed test coverage. Its hardware trial is pending.

### Build the pinned EROFS tools on Debian 12

The Debian 13 `mkfs.erofs` requires glibc 2.38 or newer. On Debian 12 amd64,
use the locally rebuilt 1.8.6 pair. Both binaries are pinned together in the
[rehearsal manifest](../manifests/148a63d-vendor-policy-image-rehearsal.json).
The image checks still require the same raw filesystem and complete Vendor
hashes as the Debian 13 path. The tested build used Debian 12.15,
GCC `12.2.0-14+deb12u1`, binutils `2.40-2` and Debian's LZ4 `1.9.4-1`.
[Debian 12 Vendor receipt](../manifests/148a63d-vendor-bookworm-preflight.json)

From a Debian 12 amd64 shell with the pinned package versions, install the
build dependencies in your build environment:

```sh
sudo apt-get install --no-install-recommends \
  gcc make autoconf automake libtool pkg-config libc6-dev \
  libselinux1-dev liblz4-dev liblzma-dev libdeflate-dev zlib1g-dev \
  libzstd-dev libxxhash-dev uuid-dev
```

Use the [Debian EROFS source archive](https://deb.debian.org/debian/pool/main/e/erofs-utils/erofs-utils_1.8.6.orig.tar.gz)
and check its hash before extracting it. The Debian packaging for this
release carries no patches to the source.

```sh
work=$(mktemp -d)
cd "$work"
export LC_ALL=C.UTF-8
archive=erofs-utils_1.8.6.orig.tar.gz
curl -fLO "https://deb.debian.org/debian/pool/main/e/erofs-utils/$archive"
printf '%s  %s\n' 5b221dc3fd6d151425b30534ede46fb7a90dc233a8659cba0372796b0a066547 \
  "$archive" | sha256sum -c --strict -
mkdir default
tar -xzf "$archive" -C default --strip-components=1
cd default
autoreconf -fi
CFLAGS="-g0 -O2 -ffile-prefix-map=$work=." ./configure \
  --enable-lzma --enable-multithreading --with-uuid --with-zlib \
  --with-libdeflate --with-libzstd --with-xxhash --with-selinux --disable-fuse
make -j2
strip --strip-unneeded fsck/fsck.erofs mkfs/mkfs.erofs
printf '%s  %s\n' \
  65b01f5e26377acbbf64899fd22f4809783746a457ea00b4a907a50be28821b7 fsck/fsck.erofs \
  320a60dd23ecda0b4acbc9aaa953d77487de1621485ffef55f02cace1dd99127 mkfs/mkfs.erofs |
  sha256sum -c --strict -
```

Use the checked `fsck/fsck.erofs` and `mkfs/mkfs.erofs` in the rebuild command,
or install them together in the preflight's `--vendor-tools` directory. Use
the same AVB script, FEC binary and C++ runtime as the Debian 13 path.

## Stage the strict userspace policy

Use the outputs of the pinned `lineage_jarvis2-ap2a-user` build. The
staging command checks the four original CIL files against the exact input
hashes, applies the pinned deltas with GNU `patch`, and checks all four
outputs and retained assertions. It regenerates the three stamps by
hashing each controlled CIL followed by its original `202404.cil` mapping.
Product's mapping comes from its generated build intermediate.
The pinned native Ninja targets generated all three original checksums,
the required platform and System Ext mappings and Product's intermediate.
They reproduced the validated overlay and signing inputs from native
build files. [Native input verification](../manifests/148a63d-strict-policy-image-rehearsal.json)

```sh
python3 tools/stage-strict-userspace-policy.py \
  --product-out "$OUT_DIR/target/product/jarvis2" \
  --product-mapping "$OUT_DIR/soong/.intermediates/system/sepolicy/product_mapping_file/android_common/jarvis2/202404.cil" \
  --output /work/strict-userspace-policy.zip
```

The archive contains seven replacements at the `SYSTEM/`, `SYSTEM_EXT/`
and `PRODUCT/` paths of a target-files tree. The
[signing preparation option](RELEASE_SIGNING.md#include-the-reviewed-strict-userspace-policy)
checks those replacements and omits stale images so the signer can
regenerate them. Use the matching vendor policy payload for final AVB
assembly. The final native ROM package, verified deployment and
startup checks remain open.
[Userspace image and staging evidence](../manifests/148a63d-strict-policy-image-rehearsal.json)

The platform policy context in the deltas comes from the pinned
LineageOS `android_system_sepolicy` source. The notice is retained next to
the deltas. [Upstream notice](https://github.com/LineageOS/android_system_sepolicy/blob/83bf38d56eac5d44b59bad9b497521274734ee34/NOTICE)

## Verify the assembled SELinux policy

Run the policy checker on the final assembled `system`, `system_ext`,
`product` and `vendor` images with the exact stock ODM image. Use
`fsck.erofs` 1.8.6 and a tool directory containing the reviewed Android host
`secilc`, `checkpolicy` and `lib64/libc++.so`. The checker verifies the
compiler and decoder inputs against the
[security manifest](../manifests/148a63d-static-security.json).

```sh
python3 tools/verify-release-policy.py \
  --images /work/final/images \
  --stock-odm /inputs/stock-15640252-images/odm.img \
  --tool-dir /work/pinned-policy-tools \
  --fsck-erofs /tools/erofs-1.8.6/fsck.erofs > /work/final/policy-readback.json
```

The checker extracts each filesystem into temporary host storage, verifies
the eight reviewed CIL inputs and checks that the new stamps differ from
the stock ODM precompiled policy stamps. It recompiles with all neverallow
assertions enabled, compares the compiled policy with the pinned init-mode
build and decodes it to check for permissive domains. The JSON records the
input image and policy hashes. Check it again after rebuilding or changing
any of the five inputs. AVB verification and boot-time SELinux loading are
separate checks.

## Evidence and limits

A bounded native rehearsal used freshly built tiny vanilla EROFS payloads,
a synthetic coherent baseline and synthetic references, with disposable fixture
keys only. Two complete runs passed baseline/final audits and produced identical
five-image hashes. A separate stock-template rehearsal exercises the dynamic
nine-property policy and coherent-baseline policy mode, while an actual stock
template/reference verification is read-only. No real firmware signing, Google
payload or project key is involved in these proofs.
Run native work under 1GiB physical memory, 3GiB swap and one CPU limits.

Repeat on the authenticated final release inputs before packaging. Successful
offline assembly does not prove hardware root acceptance, rollback compatibility,
OTA/recovery trust, complete target-files, slot allocation, boot, migration,
interruption handling or restore. Those report claims remain false/unverified.
