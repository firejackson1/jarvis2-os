# Unofficial release signing

Production signing is an offline packaging step. It does not establish that the
bootloader trusts a key, that a slot is bootable, or that existing user data can
be retained. No signing command is an installation instruction.

## Key policy

Use independent project-controlled keys for platform/shared/media/network/module
APKs, APEX containers, APEX payloads and image AVB. Keep third-party PRESIGNED
packages unchanged where the pinned input calls for that. Do not substitute
public Android development keys or copy the owner's personal device trust.

Back up the complete key set with authenticated encryption and keep the unlock
secret separately. Verify restoration and every archived file before using the
keys. Record public certificate/key fingerprints, input hashes and signing-tool
revisions with the candidate. Private keys, unlock secrets and backup archives
must never enter Git, release assets, logs or bug reports.

The first private release key set has a verified encrypted backup, and has signed private package/APEX and launcher rehearsals, but has not
signed a public release or been tested for hardware acceptance. Key backup verification
alone does not complete the release-signing checklist.

## Input and output checks

1. Start with target-files from the exact intended source and product outputs.
   A prior target-files archive is not updated by rebuilding a separate APK.
2. Inventory actual shipped APKs and APEX payloads. Deduplicate identical signing
   metadata; reject conflicting identities, missing metadata and ambiguous keys.
   Preserve package bytes when preparing metadata. This is preparation, not
   signature verification.
3. Sign every selected APK, APEX container and APEX payload with its designated
   key. Preserve explicitly allowed third-party signatures. Verify the effective
   Android 14 signer and each APEX payload key independently afterward.
4. Rebuild filesystems from the signed packages and inspect extracted images,
   including ownership/modes, privilege allowlists, defaults and notices. Compare
   their exact lengths with the live target layout without modifying it.
5. Assemble and audit the complete AVB chain, including parent-child key bindings,
   flags and rollback indices. Record the root public-key hash separately.
6. Create final checksums only after packaging is complete. Hardware trust, fresh
   boot, recovery and interrupted-install restoration remain separate gates.

A successful target-files signing run is not a configured OTA. The existing
captured archive lacks META/ab_partitions.txt and is not an A/B OTA installer.
See [SLOT_INSTALLATION.md](SLOT_INSTALLATION.md) for current installation limits.

## Neutral r2 security defaults

The [static security receipt](../manifests/neutral-r2-static-security.json)
records eight properties read directly from the r2 filesystems. The package
uses the `userdebug` build, authenticated USB ADB, and a default TCP listener
port of `-1`. The canonical userspace property files have no persistent
network ADB port, TLS server enable, or root ADB override. The system OTA
trust archive contains the single expected project public certificate.

The compiled Controls manifest matches the pinned source permissions and
activity exports. The accessibility service requires Android's binding
permission, backup is disabled, the private button editor is unexported,
and Controls does not request microphone access. The system extension has
the exact three package-specific privileged allowlist entries. Fresh-boot
USB authorization, network and root debugging behavior, and SELinux mode
still require runtime checks on this candidate.

The [split SELinux replay](../manifests/neutral-r2-selinux-replay.json)
rehashed and re-extracted all five relevant images. All three r2 policy
identifiers differ from the stock ODM precompiled identifiers, so Android
init is expected to compile the split inputs on boot. The host replay used
the same eight policy files, vendor mapping 34.0, and policy compiler flags
as pinned init. Three compiles produced the same binary.

The resulting policy has two permissive domains, `su` and `backuptool`.
The stock precompiled policy has zero. The pinned source macro emits both
declarations for `userdebug` and omits them for `user`. A separate strict
compile reported 53 `neverallow` assertion failures in the mixed policy.
Init's normal on-boot compiler uses `-N` to skip those build-time
assertions. The replay verifies compilation and the per-domain flags.
The complete `user` build, strict compatibility review, and on-device
enforcement remain open.
[Android split policy documentation](https://source.android.com/docs/security/features/selinux/build#precompiled-selinux-policy)

The variant replay ran the retained Soong rules for platform, system extension
and product policy. The `userdebug` control matched all three r2 files byte
for byte. Setting `target_build_variant=user` in the three policy generation
commands produced new platform and system extension policies. The product
policy stayed byte-identical. Combining the regenerated files with the
reviewed stock policy twice produced identical binaries with zero permissive
domains. The strict compiler still reported 25 assertion failures, down
from 53. These results cover the policy inputs and compilation. The full
`user` ROM, runtime enforcement and strict compatibility review remain open.

The pinned stock OTA provides the strict comparison baseline. Its platform,
system extension and product policy identifiers match the three ODM
precompiled identifiers. The host replay with all-stock inputs passed the
strict compiler with zero assertion failures. The mixed `user` replay has
25, including 12 in the unchanged vendor CIL. This
isolates the observed failures to the policy combination. The stock replay
and shipped ODM binary differ by one decoded `allow` statement across
45,550 shared statement lines. Runtime policy selection remains a device
check.

The strict substitution matrix retained the stock vendor inputs and varied
the three platform policy groups, including their mappings. All-stock passed,
the full mixed user set reproduced 25 assertions, and five substitutions
stopped earlier during type-attribute resolution. Swapping only the mixed
product group into the stock platform produced one separate failure. Its
TV Settings SELinux grant lets `system_app` write `adbd_config_prop`, which the
stock platform policy prohibits. Removing only that write grant from a
diagnostic copy cleared the assertion. The full mixed user set reports no
conflict from the product group.

In the full mixed user set, the stock vendor policy includes `oemfs_34_0` in
`fs_type`. The platform's 34.0 mapping also includes `bootanim_oem_file` in
`oemfs_34_0`, giving it both `fs_type` and `file_type` membership. Removing
that one mapping member from a diagnostic copy cleared the duplicate
filesystem association assertion in platform and vendor policy. The other
23 strict assertions remained. These controls used temporary host inputs.
[SELinux receipt](../manifests/neutral-r2-selinux-replay.json)

The [privacy scan receipt](../manifests/neutral-r2-privacy-scan.json) covers
6,119 regular files in the exact r2 userspace images, including 765 files
inside the 31 APEX payloads. The scan also searched supported compressed
content and symlink targets. The 30 pattern matches were identical to
the earlier reviewed upstream examples, constants and PEM format strings.
All 14 files carrying those matches had the same reviewed bytes. The scan
reported zero gaps within its scope and recorded only paths and counts.

### Verify the public-key companion

The [public export receipt](../manifests/neutral-r2-public-signing-export.json)
pins the exact 157-member ZIP staged with neutral r2. Its inventory hash
matches the input independently recorded by the signed APK and APEX audit.
OpenSSL parsed all 78 public PEM keys and 47 X.509 certificates. Each
certificate fingerprint and its public key matched the pinned inventory.
The pinned AVB tool re-encoded all 31 AVB key blobs and matched their bytes,
including the ROM's independently recorded root key. ZIP membership matched
the inventory exactly. This validates the contents of the public export.
Bootloader acceptance remains a device test.

The same pinned export was verified against the refreshed 41-file private
`148a63d` trial delivery. Both ROM ZIPs embed the exact exported AVB root
blob. The three userspace filesystems carry the single expected OTA trust
certificate and 103 Android API 34 verified standalone APK signatures.
Project inventory certificates match 102 standalone APKs. The separately
pinned LTvLauncher certificate matches its preserved package. The 31 APEX
containers match the earlier verified bytes, including the preserved CTS
shim. The AOSP development test certificate is absent from the checked
standalone APK signer set and OTA trust archive.

A preflight with the exported ADB APEX payload key as the ROM root pin
failed before staging an output directory. Hardware acceptance of the
ROM key remains unverified.
[Staged signing evidence](../manifests/148a63d-trial-signing-export.json)

### Privacy review of the staged downloads

The [companion review](../manifests/neutral-r2-companion-privacy.json) rehashed
all 18 staged files and checked the source, notice, tooling, launcher and
non-image ROM archive contents for owner paths and domains, device identifiers,
common credential tokens and key material. No owner or selected token pattern
matched. Key patterns matched only files within the pinned launcher, Cronet
and native source companions. They include public test keys and PEM format
strings. The matching files stayed in their original source archives.

The scan reached 234,153 archive entries. It recorded 52 entries from pinned
upstream test fixtures that exceed decode limits or exercise encryption or
malformed archive handling. Their enclosing archives matched the source
inventories by hash. The initial decode finding for Flutter notices was
resolved by independently decoding the gzip asset and scanning its contents.
The prior [ROM image scan](../manifests/neutral-r2-privacy-scan.json) covers
the three excluded EROFS image files. The two remaining image members are
the signed [AVB metadata](../manifests/neutral-r2-recipient-preflight.json).
The latest private r2 set has 23 verified files. All 20 previously scanned
payloads matched their reviewed hashes. Scanning the new GoogleTest source
archive and both updated metadata files read all 245 archived source files
with zero pattern matches or decode gaps. The receipt binds this delta to
the previous review and the exact consolidated staging set.

This review is scoped to the staged bytes and named patterns. Review the
actual hosted downloads again before publication.

## Existing-data migration

A build signed with unrelated release keys is not a supported dirty upgrade from
our development-key build. User data is shared between slots. Switching slots
cannot isolate package databases, settings or APEX module data.

APK signing lineage may support some migrations, but retaining old development
key capabilities can also retain unwanted trust. APEX payload trust is separate
from APK/container signatures. Updated packages in userdata may shadow factory
packages. No automatic migration or wipe is authorized by this document.

Until a coherent migration is independently qualified, label the production-key
preview as requiring fresh data and preserved-data upgrades as unsupported. A
fresh-data hardware test still requires a separately authorized device/data
plan; do not use the owner's current installation as disposable test data.

### Signer continuity from signed f38

The exact project-signed `f38da52` and neutral `cb9334` candidates used the same
certificate sets for 103 standalone and 23 embedded APKs, the same 31 APEX
container signers, and the same 30 independently verified APEX payload keys.
The preserved shim and system OTA trust archive matched byte for byte. Across
the compared package inventory, only Controls and Music changed bytes.
Controls moved from version code 1 to 2, and Music retained code 34.

This comparison addresses package-signing continuity for those two exact
archives. Android's handling of existing settings, updated apps in userdata,
optional Google packages, and a preserved-data boot still requires a device
test. Development-key builds follow the separate key-migration rules above.

Primary references:

- https://source.android.com/docs/core/ota/sign_builds
- https://source.android.com/docs/security/features/apksigning/v3
- https://developer.android.com/tools/apksigner
- https://android.googlesource.com/platform/frameworks/base/+/refs/heads/android14-release/services/core/java/com/android/server/pm/PackageManagerServiceUtils.java
- https://android.googlesource.com/platform/system/apex/+/refs/heads/android14-release/apexd/apex_file_repository.cpp

## Prepare shipped-package metadata

```sh
python3 tools/prepare-signing-metadata.py \
  --input /outside/source/original-target-files.zip \
  --output /outside/source/new-prepared-target-files.zip \
  --deapexer /path/to/android/out/host/linux-x86/bin/deapexer \
  --debugfs /path/to/android/out/host/linux-x86/bin/debugfs_static \
  --fsckerofs /path/to/android/out/host/linux-x86/bin/fsck.erofs
```

This creates a separate ZIP and refuses to overwrite an output. It discovers
embedded APKs through the pinned native APEX inspection tools and filters
META/apkcerts.txt and META/apexkeys.txt. It also supplies an absent
avb_avbtool=avbtool in META/misc_info.txt: the pinned APEX signer requires the
tool lookup even when image AVB is configured separately. It preserves valid
existing values, rejects malformed/duplicate misc keys and reports the exact
metadata entries changed. This does not enable AVB or alter verification flags.
It does not sign, read private keys,
validate package signatures, rebuild images, or contact a device. An unchanged
ZIP entry means its uncompressed content is identical; ZIP compression bytes
can differ. The output is private preparation material, not a public ROM ZIP.

Integration against the preserved earlier target-files archive found 104
standalone APKs, 23 embedded APKs and 31 APEX packages. All 6,138 nonmetadata
entries matched their original content hashes. The pinned signing tool accepted
127 APK metadata identities and 31 APEX metadata entries, including the preserved
launcher and CTS shim. Repeat this check against every new target-files build;
these counts do not inventory a future build automatically.

### Include the reviewed strict userspace policy

Add `--strict-policy-overlay /work/strict-userspace-policy.zip` to the
metadata preparation command above. Use an authenticated target-files ZIP
from the pinned native `user` build and the
[staged policy overlay](AVB_IMAGE_ASSEMBLY.md#stage-the-strict-userspace-policy).
The command requires the native `user` build type in System, System Ext
and Product. It also checks the original policy and mapping hashes, three
original stamps and all seven overlay members before writing the prepared
archive. After signing, use the [image inspector](BUILD.md#inspect-the-generated-images-themselves)
to check the variant properties and fingerprints in the extracted images.

With the overlay enabled, preparation omits existing `IMAGES/` entries and
generated OTA images. Pass the prepared archive to the pinned
`sign_target_files_apks` flow to regenerate images from the changed
filesystem trees. Keep the matching
[vendor policy payload](AVB_IMAGE_ASSEMBLY.md#reproduce-the-vendor-policy-payload)
for final AVB assembly. Verify the regenerated CIL, stamps, package bytes
and AVB chain before packaging a ROM.

## Independently verify packages and APEX filesystems

Use the original trusted build archive, its signed output, matching pinned host
executables and a **public-only** key export. That export contains inventory.json,
public certificates, public PEMs and AVB public-key blobs, never private keys.
The inventory hash must come from your independently trusted release/build
record. A key-inventory pin does not authenticate the original archive or role
policy: establish those inputs separately.

```sh
python3 tools/verify-signed-packages.py \
  --original /outside/source/original-target-files.zip \
  --signed /outside/source/signed-target-files.zip \
  --public-materials /outside/source/public-key-export \
  --role-map manifests/signing-role-map.json \
  --trusted-public-inventory-sha256 TRUSTED_INVENTORY_SHA256 \
  --host /path/to/android/out/host/linux-x86 \
  --soong-host /path/to/android/out/soong/host/linux-x86 \
  --jdk /path/to/android/prebuilts/jdk/jdk17/linux-x86 \
  --report-dir /outside/source/new-package-report
```

If you used strict-policy preparation, pass the prepared ZIP as
`--original` and add `--regenerated-images`. That mode requires an input
without generated `IMAGES/` or `OTA/*.img` members and the exact 11 image
and map files produced by the pinned signer. It refuses missing files,
unexpected additions and other removals. Use the same prepared ZIP for
the APEX filesystem comparison below. Keep the original native target-files
ZIP with the signing inputs for provenance. The historical control removed the
image entries from a reviewed prepared ZIP and rehashed all 6,114 retained
members. Its public-key audit matched all 103 standalone APK, 31 APEX and
23 embedded APK results from the earlier audit. The native `user` build
still needs its own audit. [Archive and package verification](../manifests/148a63d-regenerated-image-signing-audit.json)

It checks intended API-34 APK certificates, APEX container/payload signatures,
embedded payload keys and content hashes/hashtrees, preserved packages and
non-signature APK entry contents, including licenses and services metadata.
Only reserved top-level JAR signing files are excluded from that comparison.
The supplied JDK takes precedence over an inherited JAVA_HOME.

After verifying and preserving that report, compute its SHA-256 and use it as
PACKAGE_REPORT_SHA256 below. Do not treat an untrusted downloaded report's own
hash as independent trust.

```sh
python3 tools/verify-apex-filesystems.py \
  --original /outside/source/original-target-files.zip \
  --signed /outside/source/signed-target-files.zip \
  --package-proof /outside/source/new-package-report/report.json \
  --trusted-package-proof-sha256 PACKAGE_REPORT_SHA256 \
  --debugfs /path/to/android/out/host/linux-x86/bin/debugfs_static \
  --report-dir /outside/source/new-filesystem-report
```

This compares paths, ordinary file contents, symlink targets, modes, UID/GID and
raw extended attributes from the ext4 payload images, without following symlinks.
Only embedded APK changes already covered by the package proof are allowed.
Timestamps, inode flags/layout and hardlink topology remain outside the proof.
Both tools label unpinned inputs as internal consistency only, and neither proves
hardware acceptance, raw-image AVB, installation or restoration. They implement
the current bounded Jarvis2 artifact layout, not a universal untrusted-image API.

The archive audit records the five prebuilt vendor, ODM and module image
references needed for subsequent complete-chain validation. The historical
image-bearing input drops those five members and the `IMAGES/` directory entry.
The strict-policy flow removes those members at preparation time. Its audit
checks the regenerated file list, while the image inspector and AVB audit
verify the actual files. Keep the unchanged stock references separately.

Both promoted commands were executed against the private rehearsal under 1 GiB
RAM, 3 GiB swap and one CPU. The package command also passed with an invalid
inherited JAVA_HOME. No private key or device operation was required.

### Check the same signed archive through final image readback

Run the package and APEX checks against the same pinned prepared and signed
archives. After those checks pass, extract `IMAGES/system.img`,
`IMAGES/system_ext.img` and `IMAGES/product.img` from that signed archive and
use the [image inspector](BUILD.md#inspect-the-generated-images-themselves).
Pass the same signed archive digest, the expected build variant, the
independently pinned OTA certificate fingerprint and `--verify-release-features`.
Compare the installed APK and APEX counts with the signed-package report.

The combined rehearsal matched all three EROFS filesystems to the same
signed archive used for the package and filesystem checks. It verified
103 installed APKs, 31 APEX containers, 23 embedded APKs, 21 tracked feature
files and the OTA certificate. Pairing the prepared archive with the signed
archive pin failed at intake. The rehearsal used the archived `userdebug`
artifact. Repeat on the signed production `user` build.
[Combined readback](../manifests/148a63d-combined-postsign-readback.json)

## Replace development OTA trust

Apply `patches/ReleaseTools/series` to the pinned build/make project and rebuild
its host signer. Use `--replace_ota_keys` with an explicit reviewed key mapping
for every identity in META/otakeys.txt and every extra_ota_keys/extra_recovery_keys
entry. Do not assume APK signing alone changes recovery or system OTA trust.
The source patch fixes Python 3 decoding and strips host paths from nested
certificate ZIP member names; the native isolated regression passes with both
explicit and empty key lists.

After signing, independently inspect every system/recovery/boot otacerts.zip:
verify actual certificate fingerprints against approved public materials,
reject leftover development/extra trust, and check that the final image contains
the rewritten archives. Check any recovery verification key representation too.
The earlier successful package/APEX rehearsal did not request OTA trust
replacement, so it does not satisfy this gate. Replacement is pending against
the final candidate and does not itself make the target-files an A/B OTA.

The preserved rehearsal input has an empty META/otakeys.txt, a default Android
test certificate, and `extra_recovery_keys` naming Lineage's public recovery key.
An APK-role mapping alone does not cover that extra identity: explicitly map it
to an approved project certificate too. An isolated native replacement against
that archive succeeded using only the project's public export. Its sole
SYSTEM/etc/security/otacerts.zip contained exactly the project certificate under
`releasekey.x509.pem`, with the expected DER fingerprint and no host path.
No recovery trust archive was present in that input, so this proves neither
recovery trust replacement nor a rebuilt final image. Inventory the new input
again rather than assuming its trust paths/metadata match this old rehearsal.

Run the [final image inspector](BUILD.md#inspect-the-generated-images-themselves)
with `--expected-system-ota-cert-sha256` and the pinned signed archive. It
checks the canonical userspace path, a single named X.509 certificate, its
DER fingerprint, and byte equality with the signed archive. Verified
`148a63d` files pass. The earlier extracted system image with a host path
inside the ZIP fails even though its certificate fingerprint matches.
[System OTA trust readback](../manifests/148a63d-system-ota-trust-readback.json)

Use the freshly installed `out/host/linux-x86/bin/sign_target_files_apks` after
building the tool, and record its exact executable hash. A historical executable
under `out/soong/host/linux-x86/bin` can remain stale even when the installed
copy was rebuilt. The first current-candidate run selected that stale path: its
package signatures passed independent checks, but a certificate ZIP retained a
host path, so the artifact was rejected. The corrected run pins the installed
executable and prioritizes its host directory. Do not promote any output until
its actual certificate archives and final image contents pass independent checks.

### Check the built signer before using private keys

A public-key rehearsal checked all 77 signing roles used by the prepared
archive's 126 APK metadata rows and 31 APEX entries. It also exercised
the OTA certificate functions from the built signer's embedded Python
bytecode, using ordinary ZIP I/O and the pinned public certificate. The
prepared archive's System trust path and the explicit and empty OTA key
list controls each produced one `releasekey.x509.pem` member with the
expected DER fingerprint. The stale signer bytecode failed both controls.
[Built signer preflight](../manifests/148a63d-built-signer-public-preflight.json)

Repeat this check against the exact production host signer and prepared
archive before signing. Verify the final OTA trust archives again inside
the signed target files and the regenerated images. The preflight
exercises the certificate replacement functions and public role mapping.

### Bind the native signing inputs

Use the reports from the independently verified build, image readback, AVB fit,
target-files preparation, strict policy replay and public signer checks.
Authenticate the report producers before using the handoff. The verifier
rehashes the actual archives and signer, checks the shared archive identities
and exact fit-to-image report binding, and records all six review hashes.

```bash
python3 tools/verify-native-signing-handoff.py \
  --native-target-files "$native_archive" --prepared-target-files "$prepared_archive" \
  --host-signer "$native_signer" --build-review "$build_receipt" \
  --preparation-review "$preparation_receipt" --image-review "$image_receipt" \
  --fit-review "$fit_receipt" --policy-review "$policy_receipt" \
  --public-signer-review "$signer_receipt" --output "$work/signing-handoff.json"
```

Recheck the handoff digests at signing time. The prepared archive requires
image regeneration after package signing. Signed images, hardware trust,
installation and restoration need their own checks.

For assembling the three verified raw EROFS payloads into the existing AVB graph,
see [raw image assembly](AVB_IMAGE_ASSEMBLY.md). This does not inspect whether
changed application content or filesystem metadata is intended; package,
filesystem, privacy and privilege checks must establish that separately.

## Check recovery trust separately

The stock `15640252` and historical `148a63d` LCARS shell-trial recovery
fragments carry identical recovery binaries and trust archives. Both trust
archives contain the same single OEM certificate. The project certificate
verified in the Android userspace image has a different fingerprint.
OpenSSL verified the pinned stock OTA's signature with the OEM certificate
from recovery. Changing one signed byte caused verification to fail.
This is offline signature evidence. Recovery installation, bootloader AVB
acceptance and the final native build require separate verification.
[Recovery OTA trust readback](../manifests/148a63d-recovery-ota-trust-readback.json)

To replay the check for these exact inputs, first verify the OTA and both
`vendor_boot.img` hashes against the receipt. Use the stock image extracted
from the [pinned OTA](STOCK_FOUNDATION.md) and the reconstructed shell-trial
image. For each image, run the pinned Android `unpack_bootimg` and extract
the certificate archive from the RECOVERY ramdisk. Set `vendor_boot` to the
input image path and `scratch` to a new private scratch directory.

```bash
set -o pipefail
unpack_bootimg --boot_img "$vendor_boot" --out "$scratch/unpacked"
lz4 -dcq "$scratch/unpacked/vendor_ramdisk01" |
  cpio -i --quiet --to-stdout system/etc/security/otacerts.zip ./system/etc/security/otacerts.zip   > "$scratch/otacerts.zip"
sha256sum "$scratch/otacerts.zip"
unzip -Z1 "$scratch/otacerts.zip"
unzip -p "$scratch/otacerts.zip" '*.x509.pem' > "$scratch/oem-public.pem"
openssl x509 -in "$scratch/oem-public.pem" -outform DER | sha256sum
```

Use the byte counts below only for the pinned stock OTA. The signed prefix
ends before the ZIP comment length field. The last six bytes describe the
signature and ZIP comment lengths. Set `stock_ota` to the verified ZIP path.
The CMS command uses the explicit OEM certificate and ignores any embedded
signer certificate. It checks the signature without doing CA-chain validation.

```bash
tail -c 2248 "$stock_ota" | head -c 2242 > "$scratch/signature.der"
sha256sum "$scratch/signature.der"
head -c 911003294 "$stock_ota" |
  openssl cms -verify -binary -inform DER -in "$scratch/signature.der"     -certfile "$scratch/oem-public.pem" -nointern -noverify     -content /dev/stdin -out /dev/null
```

## Current offline candidate — 2026-11-24

For source `1ac457e`, independent package/APEX verification and native filesystem
comparison passed. The final system OTA certificate archive contains only the
project release certificate under a basename, with no leftover development trust
or signing-host path. This is system trust replacement; it does not replace or
prove stock recovery verification trust, and the output is not a complete OTA.
The stock-template raw-image AVB graph passed separately with all verification
flags zero and expected parent/child keys. Hardware acceptance remains untested.

Public inventory SHA256:
`045d814089a724256f788e01cd524d0ebbdcb8badb20c087d8bd2a3450319fb5`.
Project release certificate DER SHA256:
`121abf966a99cf77d1fc44ff725fb06cbb39d5e12bccd09d0b576566091bfe46`.
Image AVB public-key blob SHA256:
`82018d6c8ef4c7332a2cf640dfc2aa7233474214ba5372bdcaadc0901154a7df`.

A staged public-only verification ZIP contains 78 public PEM keys, 47 X.509
certificates, 31 AVB public blobs and the inventory (157 files total). Every member
was read back and checked. Its SHA256 is
`5909b7d5d9d64856d9558682088349a3d78a19a444f6875edefaa2547900f4c8`.
It is not a private-key backup or hardware trust anchor installation. These
materials are staged for the eventual release; no download is promised yet.
