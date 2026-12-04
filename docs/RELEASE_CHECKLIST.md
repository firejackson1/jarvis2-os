# Jarvis2 public release checklist

## Version checks for every release

- [ ] Check installed and available Jarvis2 OS versions and DD-MM-YYYY dates against the GitHub listing using [AGENTS.md](../AGENTS.md).
- [ ] Match the feed timestamp to signed metadata and the stable ZIP checksum to the verified release candidate. Verify the same build is not offered again.

Updated December 3, 2026.

## OTA1 developer preview

- [x] Build and sign vanilla and GApps full OTAs. Independently extract and hash all 16 partition images in each ZIP. Verify the whole-file signatures and embedded payload signatures. [Build record](CURRENT_REPRODUCTION.md#private-ota-candidate-verification) · [Partition checksums](../manifests/ota1-extracted-partitions.sha256)
- [x] Read back the Tethering APEX from both final system images. Both copies of `bin/ethtool` match the executable rebuilt from the [recorded source](../manifests/148a63d-apex-ethtool-source.json).
- [x] Extract the three audited MediaProvider and ExtServices native libraries from each final system image and match them byte for byte to the OTA1 compiler outputs. Compared with the earlier binaries, the two libfuse libraries differ only in the GNU build ID among file-backed ELF sections. The text-classifier code also differs. Its earlier build enabled the debuggable configuration, which enables additional logging.
- [x] Rebuild the unsigned target files from empty output under the same release settings. The entire archive, all three audited native libraries, and the userspace SELinux policy archive matched the first build byte for byte. [Reproduction guide](CURRENT_REPRODUCTION.md)
- [ ] Verify the full rebuild from a separately synced source checkout.
- [x] Capture the current 16 slot A partition images from read-only RAM Recovery and verify the off-host copy. Installed Recovery on the test unit trusts only the OEM key. [Hardware preflight](DEVELOPMENT.md#2026-12-03--ota1-hardware-preflight)
- [ ] Demonstrate first installation through a Recovery that trusts the project key, then verify boot, snapshot merge and restoration on hardware.
- [ ] Resolve binary redistribution for both variants before attaching public downloads.

## Operating rules

- Keep slot B untouched. No partition flashing, slot switching, factory resets, or public release without the owner's authorization for that action.
- Keep Bazzite running under the current release goal. Use bounded build jobs and offload independent work; earlier temporary-shutdown permission does not override this current requirement.
- Prefer offline builds and reversible app/RAM tests. Explain any reboot or hardware interruption before testing.
- Keep private signing keys, accounts, ADB keys, server addresses, paired-device IDs and runtime preferences out of public artifacts.
- Preserve the owner's current development settings; secure defaults apply to release images, not silently to this device.
- Complete items only with recorded evidence. Distinguish host tests, live device tests and human verification.
- For each change record files, build identity, checks, limitations and rollback. Maintain this checklist and the shared private operations notes.

## Unofficial build policy — owner decision, 2026-11-23

We are maintaining an unofficial LineageOS-based Jarvis2 build. Official device
submission/certification is not a release goal at this stage. Do not present
LineageOS official-device acceptance requirements as mandatory for our unofficial
release; component licenses, accurate attribution and redistribution rights still
apply independently.

- [ ] Label release pages, filenames/release metadata and build identity clearly as unofficial and LineageOS-based; do not imply LineageOS endorsement or official support.
- [ ] Preserve applicable copyright, license and NOTICE files, credits and modification notices.
- [ ] Provide the exact corresponding source/build material required by each distributed copyleft component, including the kernel; do not assume publishing only our patches is sufficient.
- [x] Match the retained core kernel byte-for-byte to Google's GKI build 14657224 and pin its 20-project manifest; see KERNEL_SOURCE_PROVENANCE.md. Vendor-module correspondence and complete required source/build delivery remain open.
- [x] Check out and verify all 20 pinned GKI projects and four manifest
  linkfiles. Extract the exact embedded GKI configuration from both
  the certified Google image and the verified stock OTA. The configurations
  match byte for byte. [Source and config receipt](../manifests/kernel-gki-14657224-source-config.json)
- [x] Verify that the local GKI build generates the shipped configuration
  and kernel banner. [Build command and readback](KERNEL_SOURCE_PROVENANCE.md#build-and-compare-the-core-kernel)
- [x] Reproduce both stock GKI payloads and the reference symbol map from
  the public Google ELF. Verify all 15 stock GKI module signatures with
  the certificate embedded in that kernel.
  [CI artifact comparison](KERNEL_SOURCE_PROVENANCE.md#compare-against-the-google-ci-artifacts)
- [ ] Finish the local GKI build and compare the decoded and compressed
  kernel payloads against the shipped checksums.
- [x] Recreate the exact GKI core and build-source archive twice, rehash
  every tracked blob and verify the matching generated configuration.
  Add the archive to the private trial delivery and recheck all 42 files.
  [Kernel source delivery](../manifests/148a63d-gki-source-delivery.json)
- [x] Match all 15 signed stock GKI modules to the pinned Google staging
  archive. Inventory the 158 distinct vendor-side module files and verify
  that the trial reconstructs its vendor module ramdisk from local stock.
  [Stock module provenance](../manifests/15640252-stock-module-provenance.json)
- [x] Match the stock module import CRCs to the published kernel exports
  and stock peer modules. Check the duplicate provider against stock
  dependency metadata. [Stock module ABI](KERNEL_SOURCE_PROVENANCE.md#stock-module-symbol-versions)
- [x] Verify and stage the 18 selected native source trees and the two WebView
  source inputs against r2. The rest of the ROM source and rights review stays
  open. [Userspace source review](USERSPACE_NOTICES.md#selected-native-source-materials-for-neutral-r2)
- [x] Replay the three `148a63d` userspace license graphs and stage eight
  more verified Android source trees covering 14 shipped files.
  [148a63d source coverage](USERSPACE_NOTICES.md#partition-license-graphs-and-native-source-for-148a63d)
- [x] Trace BCC, libbpf and Rust standard-library source to the three
  shipped ARM libraries and verify the supplemental archives.
  [BPF and Rust source](USERSPACE_NOTICES.md#bpf-libraries-and-rust-standard-library)
- [x] Trace the platform ANGLE compiler inputs and reproduce all three
  shipped ARMv7 libraries from retained link objects.
  [Platform ANGLE sources](USERSPACE_NOTICES.md#platform-angle-graphics-libraries)
- [x] Match all 31 r2 APEX packages to their build license metadata and pin
  the resolved project list and VNDK v34 prebuilt library origins.
  [APEX source inventory](USERSPACE_NOTICES.md#apex-source-and-license-inventory-for-neutral-r2)
- [x] Match Cronet in the tethering APEX to its source-built ARM library and
  verify and stage the pinned Cronet source tree.
- [x] Regenerate, verify and stage the APEX and VNDK notice companion for
  the missing texts and paths in the r2 partition notice archives.
  [APEX notices](USERSPACE_NOTICES.md#apex-notice-companion)
- [x] Match five signed `148a63d` FLAC library paths to their retained
  build outputs, reproduce the static archive from the 15 retained objects,
  and stage all 53 FLAC source, build and notice inputs. Record the three
  Software Codec paths missing FLAC associations in the older XML.
  [FLAC source and notice evidence](USERSPACE_NOTICES.md#flac-in-the-media-apex-packages)
- [x] Trace `ethtool` and its bundled libmnl to the signed `148a63d`
  Tethering APEX. Recompile all 78 objects from a fresh extraction of the
  193-file Android source archive and verify the resulting executable
  and license texts. Repeat the readback on the final signed build.
  [Tethering source evidence](USERSPACE_NOTICES.md#ethtool-and-libmnl-in-the-tethering-apex)
- [x] Verify the signed `148a63d` MediaProvider and ExtServices APK
  native payloads. Reproduce the libfuse and Marisa outputs from both
  source archives and supply the verbatim notices with path attribution.
  Repeat the readback on the signed production images.
  [Embedded APEX APK source evidence](USERSPACE_NOTICES.md#libfuse-and-marisa-inside-apex-apks)
- [ ] Verify the exact source revisions of the historic VNDK v34 builds and
  complete the APEX corresponding-source and redistribution review.
- [x] Trace all 120 r2 VNDK libraries to their byte-identical public snapshot
  imports, identify the module licensing rules and compare the local stock
  OTA's VNDK payload. [VNDK import history](USERSPACE_NOTICES.md#vndk-v34-import-history)
- [x] Stage the original Android Clang 17 UBSan runtime sources and notices.
  Match the runtime in both archived ROMs and stock.
  [Runtime source evidence](../manifests/clang17-ubsan-source.json)
- [ ] Repeat the UBSan runtime and notice readback on the final signed ROM.
- [x] Match the archived CTS shim to its original AOSP import and verify
  the matching source templates. Reproduce its test artifact hash list, APK manifest trees and
  resources. Stage the matched source and notice archive.
  [CTS shim provenance](LICENSING.md#cts-shim-prebuilt-and-source-replay)
- [ ] Verify the preserved CTS shim and source companion against the exact
  final signed ROM. Keep the historical build limits in the release notes.
- [x] Match 281 VNDK headers to three pinned candidate source trees and
  verify their staged source archives. Exact CI source correspondence and
  rebuilt library byte equality remain open.
  [VNDK source candidates](USERSPACE_NOTICES.md#source-candidates-for-three-vndk-libraries)
- [x] Reproduce VNDK `libexif` from its staged sources outside the original
  GNU build ID. Repeat from a fresh extraction and stage the verified source
  alongside the ROM.
  [VNDK libexif evidence](USERSPACE_NOTICES.md#reproducing-the-vndk-libexif-library)
- [x] Reproduce VNDK `libnl` and `libxml2` from their staged sources
  outside their original GNU build IDs. Repeat both from fresh extractions
  and add their source archives and the pinned Bionic headers to the
  private delivery. Verify the `libnl` replay from the staged Bionic archive.
  [VNDK libnl and libxml2 evidence](USERSPACE_NOTICES.md#reproducing-the-vndk-libnl-and-libxml2-libraries)
- [x] Rebuild the VNDK libpng and libjpeg-turbo binaries outside their original
  GNU build IDs. Repeat from fresh source extractions and stage the two projects,
  the matching zlib headers and their licenses.
  [Image codec replay](USERSPACE_NOTICES.md#reproducing-vndk-libpng-and-libjpeg-turbo)
- [x] Trace the 11 VNDK libraries that use the snapshot's default license
  rule back to their source declarations and check their delivered Apache
  notice attachments. [VNDK module attribution](USERSPACE_NOTICES.md#vndk-modules-using-the-snapshot-default)
- [x] Rebuild the ten versioned Stable AIDL libraries outside their original
  GNU build IDs. Repeat from the staged source and notice companion.
  [AIDL source replay](USERSPACE_NOTICES.md#rebuilding-the-ten-stable-aidl-libraries)
- [x] Trace the declared VNDK BufferQueue static inputs against pinned
  source blobs and check the archived ARM library. Rebuild the companion with
  its verbatim framework notice and source record. The final native image
  still needs readback. [BufferQueue notice](USERSPACE_NOTICES.md#supplemental-vndk-bufferqueue-notice)
- [x] Rebuild the BufferQueue static archive and Software Codec helper
  byte for byte, and the archived VNDK helper outside its build ID.
  Verify both from the staged compiler inputs and notice companion.
  [BufferQueue source rebuild](USERSPACE_NOTICES.md#rebuild-the-shipped-bufferqueue-libraries)
- [x] Verify the 31 unsigned APEX payloads in the independent rebuild and
  expected public-manifest archive. Match the 120 VNDK ARM libraries and
  the seven members of the supplemental notice packet. Repeat the readback
  on the final signed candidate.
  [APEX and notice readback](../manifests/148a63d-independent-apex-notice-readback.json)
- [x] Repeat the APEX and notice checks on the completed native
  `userdebug` archive and its extracted images. The 31 APEX payloads, 120
  VNDK ARM libraries and seven notice files match their pins.
  [Native readback](../manifests/148a63d-corrected-native-apex-notice-readback.json)
- [x] Verify the three native `userdebug` EROFS payload sizes against the
  stock AVB hashtree and FEC budgets and the archived slot A layout.
  Repeat for the production archive and the exact signed images.
  [Native fit receipt](../manifests/148a63d-corrected-native-avb-fit.json)
- [x] Check out Chromium at the pinned r2 commit, replay every documented
  WebView patch against its exact inputs, and compare the prebuilt with the
  staged r2 APK. [WebView rebuild evidence](WEBVIEW_REBUILD.md)
- [x] Finish the Android source and tool sync, fetch the pinned optimization
  profiles, and validate the ARM32 WebView build graph.
- [x] Reconcile the WebView icon densities by replaying Chromium's real
  filter and linking the filtered and unfiltered icons with pinned AAPT2.
  [Icon filter receipt](../manifests/webview-r2-icon-filter.json)
- [x] Build ARM32 WebView, compare its APK payloads with r2 and the pinned
  prebuilt, and verify an FFmpeg source relink. The corrected native ELF
  differs from the prebuilt only in its GNU build ID.
- [ ] Review redistribution rights for proprietary firmware, vendor blobs, codecs, Google apps and bundled launchers before packaging them. Existing device installation is not evidence of redistribution permission.
- [x] Compare the exact neutral r2 ROM with the pinned stock bootloader,
  kernel, vendor/ODM/OEM files, module files and ramdisks. Trace the three
  whole-file matches to platform source and the newline placeholder.
  [Stock-file boundary](LICENSING.md#stock-file-boundary-in-neutral-r2)
- [ ] Keep Google applications out of public ROM bundles unless distribution is properly licensed; document separately installed optional components.
- [x] Verify that the exact vanilla r2 images exclude all 27 MindTheGapps
  additions, including the 16 APKs, by comparing extracted files and package
  IDs. [Package boundary](GOOGLE_APPS.md#neutral-r2-package-boundary)
- [ ] Use our own private signing keys and update channel; document known issues, tested hardware and our own support/bug-report destination.
- [ ] Keep official LineageOS branding/endorsement claims out of promotional material; review any upstream artwork/marks before release.

References: https://source.android.com/docs/setup/contribute/licenses ;
https://github.com/LineageOS/lineage_wiki/blob/main/pages/gapps.md .
These checks are pending audits, not a declaration that the current artifacts
already satisfy all distribution requirements. Nothing is authorized for public
publication by this policy decision alone.

## 1. Capture and reproduce the current working state — next

- [ ] Inventory installed APK versions/hashes, ROM fingerprints, active slot, RAM mounts, modules and live settings using read-only checks.
- [x] Verify the current f38 slot A USB connection read-only and compare six
  shipped apps and two factory modules with the signed recovery trial's
  userspace. Distinguish actual app changes from generated DEX metadata.
  [Read-only USB baseline](../manifests/148a63d-usb-runtime-baseline.json)
- [x] Read the boot identity, slot, module list, mount table and selected
  settings over authenticated USB. Compare all 103 factory APK and 31 APEX
  paths, package version codes and all 21 feature files to the signed trial.
  [Full factory-file comparison](PERSISTENT_FEATURES.md#full-factory-file-usb-comparison)
- [ ] Identify every feature supplied by app updates/RAM patches rather than the booted ROM.
- [ ] Map installed features to source, dependencies, licenses and reproducible build commands.
- [ ] Preserve a coherent baseline and rollback artifacts on the build host; verify backups by hash.
- [x] Verify the previously saved seven-image slot A backup and its super
  metadata copy on two storage devices with the
  [offline backup checker](CANDIDATE_INSTALLATION.md#recheck-a-backup-copy-offline).
  A fresh backup for the final candidate remains part of the install rehearsal.
- [x] Choose the public source repository and exclude private/runtime/build artifacts before any publication. `firejackson1/jarvis2-os` is public after clean working tree, full-history privacy audit and passing CI at `1ac457e`. Binary publication remains pending hardware and recovery qualification.
- [ ] Complete reboot/default-switch/stability testing for optional launchers on Jarvis2 (ARM32 compatibility, cold launch, D-pad/Home, Settings integration, stability). Prefer an existing open-source base over extending the proprietary launcher; retain current home until a replacement passes testing.
  References: https://gitlab.com/flauncher/flauncher and https://github.com/leanbitlab-org/LtvLauncher . LTvLauncher advertises GPL-3.0, widgets and an OLED-friendly screensaver; this is research, not a hardware compatibility claim.

## 2. Integrate the complete candidate offline

- [ ] Consolidate device-tree/product configuration and persistent fixes in source.
- [x] Run [the full patch check](BUILD.md#verify-source-patches-without-modifying-the-android-tree) on the current release build checkout. Nine patches across six series and thirteen files passed for `148a63d`. See the report pin in [the reproduction guide](CURRENT_REPRODUCTION.md).
- [x] Match the [release inclusion ledger](PERSISTENT_FEATURES.md#release-candidate-inclusion) to the current signed archive and final images. Record the separately pinned Recovery build and AVB binding.
- [x] Recheck every shipped patch and the 21 tracked payload files from the
  staged neutral ZIP, add the matching LCARS source archive and correct the
  embedded release notes. See the [r2 coverage inventory](../manifests/neutral-r2-release-coverage.json).
- [x] Rehash every patch in the staged product source tarball and confirm all
  21 tracked payloads in both the vanilla r2 ZIP and the private GApps rehearsal.
  Check the landscape declaration and Controls 1.1 onboarding in the actual
  packaged files. [Inclusion recheck](../manifests/neutral-r2-inclusion-recheck.json)
- [x] Check the 1,430 upstream project pins, the 13 modified source files
  and the exact local build inputs for `148a63d`. Record the
  [current reproduction procedure](CURRENT_REPRODUCTION.md).
- [x] Recheck the live independent build's input pins, verify its eight
  baseline patches and replay the queued ninth patch in scratch space.
  [Independent build checkpoint](CURRENT_REPRODUCTION.md#independent-build-checkpoint)
- [x] Provide a host command for exact unsigned archive comparison. Verify
  byte equality and changed members separately.
  [Archive comparison](CURRENT_REPRODUCTION.md#compare-a-rebuilt-target-files-archive)
- [x] Trace the host-day dependency in LineageOS version labels and the AAPT
  version-code input. Verify the explicit date patch with native Kati.
  [Producing version date](CURRENT_REPRODUCTION.md#match-the-producing-lineageos-version-date)
- [x] Verify the pinned date through the native product configuration and
  the generated Soong AAPT input. Cross-check a time-of-day pin.
  [Native product configuration](../manifests/148a63d-lineage-version-date.json)
- [x] Pin the two release ProtoLog class identifiers. Reproduce both
  generated source JARs twice. Reproduce the SystemUI DEX and shrunken
  resources in the isolated R8 action. [ProtoLog replay](CURRENT_REPRODUCTION.md#match-the-producing-protolog-class-names)
- [x] Rebuild with the producing LineageOS date and confirm the actual
  archive carries the pinned labels and version-code input. Verify both
  ProtoLog outputs and the final SystemUI DEX in the same replay.
  [Native reproduction evidence](../manifests/148a63d-corrected-native-reproduction.json)
- [x] Match the corrected native `userdebug` target-files ZIP to the pinned
  public-manifest archive across all 6,131 members and at the container
  level. Recheck all 21 tracked feature files in the packaged images.
  [Archive reproduction](CURRENT_REPRODUCTION.md#compare-with-published-archive-group-digests)
- [x] Publish verified group digests so builders can diagnose mismatches
  without the private producing target-files ZIP.
  [Archive group digests](CURRENT_REPRODUCTION.md#compare-with-published-archive-group-digests)
- [x] Verify the independent eight-patch baseline ZIP, its Project manifest
  in Product EROFS, and every archive member against the producing
  nine-patch reference. The release rebuild still needs its own exact
  comparison. [Baseline readback](CURRENT_REPRODUCTION.md#independent-baseline-archive-readback)
- [x] Check contents and raw inode metadata in all three archived baseline
  and reference userspace images. Replay the reference `init_boot` from
  the baseline and the archived build properties.
  [Partition readback evidence](../manifests/148a63d-independent-baseline-readback.json)
- [x] Account for the archived `services.jar` and ART profile changes.
  Reproduce the JAR with six archived DEX string changes and the profile
  with three validated DEX ZIP checksums.
  [Baseline readback](CURRENT_REPRODUCTION.md#independent-baseline-archive-readback)
- [x] Explain and reproduce the 24 changed ODEX, VDEX and ART app-image
  members using the archived DEX and OAT dependencies.
  [Baseline readback](CURRENT_REPRODUCTION.md#independent-baseline-archive-readback)
- [x] Complete the independent nine-patch build, verify the EROFS readback
  and compare all 6,131 unsigned target-files members with the producing
  build. Record 32 changed payloads for the integrated replay.
  [Independent successor readback](../manifests/148a63d-independent-successor-readback.json)
- [x] Reproduce both source manifest variants with native Repo. Verify the
  independent Product image from a native packaging replay that changes
  only the manifest.
  [Product manifest evidence](../manifests/148a63d-independent-successor-readback.json)
- [x] Verify the expected public-manifest archive hash and group digests
  by replaying the original ZIP command with the two confirmed Product
  inputs. Verify the corrected source build against these pins when it
  finishes.
  [Public-manifest group digests](../manifests/148a63d-public-manifest-target-files-groups.json)
- [x] Initialize the exact public manifest in a fresh Repo workspace and
  rehearse the neutral builder's stock OTA, launcher, and generated animation
  inputs. [Builder preflight](../manifests/neutral-r2-builder-preflight.json)
- [ ] Qualify experimental and hardware-dependent changes before listing them as release features.
- [x] Include Controls 1.1, the TV Settings overlay and the native Bluetooth Settings hook in the signed candidate.
- [x] Port the AirPods Bluetooth-page hook into Java source for normal ROM builds; source patch and rebuilt TvSettingsTwoPanel compile passed. Fresh-image behavior remains a separate test.
- [x] Include the four required audio policy libraries and the Bluetooth compatibility patch in the signed candidate.
- [x] Reproduce the four packaged audio policy libraries from retained
  objects and verify the stock policy paths and experimental audio boundary.
  [Audio policy provenance](USERSPACE_NOTICES.md#configurable-audio-policy-libraries)
- [ ] Resolve HAL, DTS and codec integration and redistribution requirements.
- [ ] Integrate verified USB/ADB defaults, remote keylayout, animation and TV UI changes; distinguish experiments from production fixes.
- [ ] Fix launcher/lock-screen/notification behavior in product configuration rather than relying on leftover device state.
- [ ] Rebuild the complete slot A candidate; compare all partition budgets, EROFS metadata, AVB descriptors, keys and rollback indexes offline.
- [x] Verify the fresh build number, UTC build epoch and fingerprint component
  in all three generated and signed `148a63d` userspace filesystems.
  [Successor build pin](CURRENT_REPRODUCTION.md#build-sign-and-package)
- [x] Trace the missing dependencies and verify the incremental build-property
  fix with the pinned native Kati and Ninja. Fresh release image verification
  remains required. [Build-property patch](../patches/ReleaseTools/README.md)
- [x] Rebuild from the nine-patch successor pin, verify all 21 tracked payloads
  and the three partition identities in the unsigned archive, and repeat the
  signed-image and ZIP readback. A separate fresh full compile remains open.
  [Successor build pin](CURRENT_REPRODUCTION.md#build-sign-and-package)
- [x] Verify the archive-to-EROFS readback on the older artifacts and
  exercise it with matching and mismatched test archives. The check is
  queued for the actual unsigned successor.
  [Readback controls](../manifests/successor-image-readback-controls.json)
- [x] Record the artifact hashes and [feature-to-image inventory](PERSISTENT_FEATURES.md#release-candidate-inclusion)
  for neutral r2. Compare the exact staged ZIP and private GApps rehearsal
  against all 21 tracked feature files. Recheck coverage after each rebuild.
- [x] Run the public image inspector's release feature check against the
  historical signed archive and all three final filesystems. Match all 21
  archived paths and reject a same-size change to the TV Settings overlay.
  [Signed feature readback](../manifests/148a63d-signed-feature-member-readback.json)
- [x] Bind 15 selected frozen-f38 feature payloads to the pinned signed archive and final filesystem data, recording versions and later update gaps in `manifests/frozen-f38-feature-evidence.json`. This receipt covers the older vanilla baseline, not a newly integrated candidate or every release feature.
- [x] Verify all three complete f38 release filesystems against their signed
  target-files archive and reject the independently mixed image set.
  [Image inspection](BUILD.md#inspect-the-generated-images-themselves)

## 3. Release security and privacy

- [ ] Audit source and final extracted images for owner-specific values and unintended secrets.
- [x] Scan the exact neutral r2 userspace images and all 31 APEX payloads.
  Match each finding to an earlier reviewed, byte-identical file.
  [Privacy scan receipt](../manifests/neutral-r2-privacy-scan.json)
- [x] Read back the r2 userspace debugging and trust properties, the sole
  OTA public certificate, and the Controls manifest and privilege allowlist.
  [Static security receipt](../manifests/neutral-r2-static-security.json)
- [x] Read back nine security-related files from the signed `148a63d`
  userspace images. Verify debugging defaults, the OTA certificate, the
  Controls manifest and the root-setting helper. Replay the exact SELinux
  policy and record the two permissive domains and 53 strict failures.
  [Signed audit](../manifests/148a63d-static-security.json)
- [x] Bind both staged `148a63d` ROM roots and the on-image OTA certificate
  to the public export. Verify 103 standalone APK signatures at API 34,
  match the 31 previously verified APEX containers, and reject a wrong
  root pin. [Staged signing evidence](../manifests/148a63d-trial-signing-export.json)
- [x] Verify the exact staged public signing export against the signed package
  audit. Parse every public key and certificate, re-encode every AVB blob,
  and reject unexpected ZIP members. [Public export receipt](../manifests/neutral-r2-public-signing-export.json)
- [x] Rehash and scan the 18 neutral r2 staged downloads. Match the key-pattern
  findings and undecoded upstream test fixtures to the pinned source inputs.
  Hosted asset review remains open. [Companion review](../manifests/neutral-r2-companion-privacy.json)
- [x] Verify the new 22-file set against the prior 16 payloads and scan all
  four added source archives plus the refreshed receipt and checksum list.
  Confirm the Bionic development keys match AOSP and differ from every
  key in the public release signing export.
  [Expanded staging review](../manifests/neutral-r2-companion-privacy.json)
- [ ] Use private release signing keys with a tested backup process; do not publish keys or ship development keys unknowingly.
- [x] Generate the private key set and verify an encrypted off-host backup, including archive identity and all 204 archived files. Keys have been used in private package/APEX and launcher signing rehearsals; final image signing and hardware acceptance remain open.
- [ ] Make root debugging and unauthenticated network ADB opt-in in public builds; retain normal USB authorization by default.
- [ ] Verify enforcing SELinux, app privilege allowlists, exported components and microphone permissions.
- [x] Replay the r2 split policy with stock vendor and ODM offline. Identify
  both permissive domains and record strict compiler results.
  [SELinux receipt](../manifests/neutral-r2-selinux-replay.json)
- [x] Regenerate the three `user` policy files from the retained build rules.
  Verify zero permissive domains after combining them with stock inputs
  and record the 25 remaining strict assertion failures.
- [x] Replay the strict compiler on the exact stock OTA policy as a control.
  Confirm zero stock assertion failures and compare the shipped precompiled
  policy with the stock replay.
- [x] Attribute the two filesystem association assertions to the OEM animation
  type mapping. Verify the separate stock-platform TV Settings ADB conflict
  with a single-grant diagnostic control.
  [SELinux receipt](../manifests/neutral-r2-selinux-replay.json)
- [x] Test four isolated compatibility controls against the signed
  `148a63d` inputs and separate `user` policy. Reproduce the two grant
  changes from source and identify the 21 remaining strict failures.
  [User policy controls](../manifests/148a63d-user-policy-controls.json)
- [x] Narrow the four groups of platform grants in a strict offline control.
  Verify that the five platform-only failures clear and the 16 cases
  involving stock grants remain.
  [Platform grant controls](../manifests/148a63d-platform-policy-controls.json)
- [x] Compare all 16 remaining assertions with the exact stock policy.
  Isolate the four aconfig cases by narrowing three vendor-init grants in a
  scratch-only replay and retain the record of all 12 remaining failures.
  [Stock grant attribution](../manifests/148a63d-stock-grant-attribution.json)
- [x] Isolate the crosvm mapping conflict with two strict offline controls.
  Compare all changed effective file permissions and verify the scoped
  scratch control removes only four crosvm permissions.
  [Crosvm policy receipt](../manifests/148a63d-crosvm-policy-control.json)
- [x] Replay the cumulative offline controls to strict compilation success.
  Verify zero failed assertions and zero permissive domains. Inventory
  the legacy daemon files and measure the tuner HAL permission delta.
  [Strict policy replay](../manifests/148a63d-strict-policy-replay.json)
- [x] Trace three stock vendor init shell callers and verify the strict
  control retains their interpreter grants. Record the two stock scripts
  missing from the staged system. Startup under the revised policy remains
  open. [Shell caller evidence](../manifests/148a63d-stock-shell-caller-boundary.json)
- [x] Build the three split `user` CIL files through native Ninja targets and
  match the retained replay. Apply the cumulative controls privately and
  verify a repeated strict build with zero failed assertions. Keep the
  stock vendor input in a separate control and attribute all 16 failures.
  [Native build and replay](../manifests/148a63d-native-user-strict-replay.json)
- [x] Rebuild a private vendor EROFS with the versioned policy control and
  verify original metadata, archived slot A fit, the AVB binding and a
  host-file rollback. A live vendor restore and installer integration remain
  open. [Vendor image rehearsal](../manifests/148a63d-vendor-policy-image-rehearsal.json)
- [x] Reproduce the vendor policy payload twice with the public host
  command and authenticated local stock input. Add a regression test for
  original SELinux labels and symlink modes.
  [Rebuild command](AVB_IMAGE_ASSEMBLY.md#reproduce-the-vendor-policy-payload)
- [x] Add the reviewed vendor payload to stock-template AVB assembly. Reproduce
  the six-image outputs twice, preserve the LCARS recovery binding and reject
  both mismatched vendor/root pairs.
  [Assembly rehearsal](../manifests/148a63d-vendor-policy-image-rehearsal.json)
- [x] Assemble archived userspace with the reviewed native-user policy files
  and recomputed stamps. Verify EROFS readback, strict and init-mode policy
  compilation, and a repeat of the full offline AVB chain.
  [Image rehearsal](../manifests/148a63d-strict-policy-image-rehearsal.json)
- [x] Rehearse all 256 whole-image states and one interrupted write per
  target for the archived eight-target policy candidate. Verify the private
  restore set. The writer at that revision rejected the added Vendor target.
  [Rollback rehearsal](../manifests/148a63d-strict-policy-eight-target-rollback.json)
- [x] Stage the exact production format 4 Vendor inputs for slot A and exercise
  the eight-target writer using a file-backed transport. Cover zero-write dry
  run, full install and restore, and interrupted Vendor rollback. Physical
  installation and recovery re-entry remain open.
  [Writer test coverage](RESTORE_PLAN.md#slot-a-vendor-writer-tests)
- [x] Stage all seven strict userspace policy replacements from pinned native
  inputs. Match each replacement to the image rehearsal and verify repeatable
  output and strict compilation.
  [Staging command](AVB_IMAGE_ASSEMBLY.md#stage-the-strict-userspace-policy)
- [x] Hand off the seven pinned strict policy replacements to target-files
  signing preparation. Verify exact fixture readback, rejection of a
  tampered stamp and omission of older generated images.
  [Preparation instructions](RELEASE_SIGNING.md#include-the-reviewed-strict-userspace-policy)
- [x] Build the native policy checksums and installed mappings, then repeat
  overlay staging and signing preparation using those fresh inputs.
  [Native input verification](../manifests/148a63d-strict-policy-image-rehearsal.json)
- [x] Verify the public system OTA certificate check on the archived signed
  archive and final images. Reject the historic host-path entry while
  accepting the expected canonical archive. Recheck the final native build.
  [System OTA trust readback](../manifests/148a63d-system-ota-trust-readback.json)
- [x] Compare stock and historical LCARS shell-trial recovery OTA trust.
  Verify the exact stock OTA signature with the shared OEM certificate
  and reject a one-byte change. Device acceptance remains untested.
  [Recovery OTA trust readback](../manifests/148a63d-recovery-ota-trust-readback.json)
- [x] Verify the package audit's image regeneration mode with an image-free
  historical preparation and its reviewed signed archive. Match the prior
  APK and APEX verification results. [Archive and package verification](../manifests/148a63d-regenerated-image-signing-audit.json)
- [x] Exercise the built signer's certificate replacement functions with
  the public export and reviewed prepared archive. Verify the 77 role
  mappings and reject both stale-signer controls. Repeat on the production
  archive before signing.
  [Built signer preflight](RELEASE_SIGNING.md#check-the-built-signer-before-using-private-keys)
- [ ] Evaluate the full `user` variant, repeat the policy check on its exact
  images and review the strict assertion failures before hardware validation.
- [ ] Ensure first-run setup uses each user's own accounts, Bluetooth devices and Smart Home provider.
- [x] Verify the Settings-to-Accessibility consent route in the exact signed
  Controls 1.1 image. All three layouts resolve the button editor and the
  Accessibility handler. [Signed-image route](../manifests/148a63d-remote-shortcut-consent.json)
- [ ] Test remote-shortcut consent and both Settings gestures on a clean
  install using the remote. The earlier f38 trial verified both gestures
  after enabling the service. Never bake in an owner's service list.
- [x] Add exact-service status and Enable/Manage activation entry to controller-settings source; compile and verify the private signed 1.1 app. This does not complete the preceding installation and normal-user UI test.
- [ ] Check update/install compatibility and document which data is shared between slots.

## 4. Stability and hardware validation

- [ ] Diagnose and fix genuine suspend/wake and repeated speaker clicking; test repeated sleep/wake cycles and recovery after failure.
  Evidence and current limitations: [suspend/audio investigation](SUSPEND_AUDIO_INVESTIGATION.md).
- [x] Bind the current drivers and document the unwanted speaker-unmute path with two controlled, loss-free traces and a restored temporary mixer test. This does not complete the genuine suspend/wake or audible validation gate.
- [ ] Test Ethernet, Wi-Fi, Bluetooth reconnect and network transitions across reboot.
- [ ] Test direct USB and hub: storage, keyboard, mouse, controller and device/host role changes.
- [ ] Test fresh remote pairing, reconnect, Home/Back/Settings/Power, remapping and long/double presses.
- [ ] Test Xbox layout with real hardware; untested controller diagrams are not proof of support.
- [ ] Test HDMI resolution changes, 1080p/4K layouts, CEC, playback stability and audio switching.
- [ ] Run an extended idle/playback test with logs for crashes, ANRs, memory pressure, audio and thermal issues.

## 5. Audio and AirPods

- [ ] Re-test PCM, built-in speaker, HDMI and Bluetooth after integration; verify output selection and volume.
- [ ] Verify dual output, saved per-device delay, manual adjustment and automatic estimates after reconnect/reboot.
- [ ] Validate TrueHD/Atmos and DTS-HD/DTS:X with a compatible receiver and source files. Capability reporting and synthetic tests alone do not prove bit-perfect playback.
- [ ] Test ordinary AC3/EAC3/DTS and unsupported-format fallback.
- [ ] Verify AirPods pause/resume after a clean install, including manual-pause cancellation, seeking, disconnect and competing sessions.
- [ ] Resolve or clearly label unconfirmed Conversation Awareness/ducking and untested noise modes.
- [ ] Ensure the AirPods shortcut works with other users' devices; document the present name-based detection limitation.

## 6. Smart Home

- [ ] Test a compatible assistant provider on this ARM32 Android TV build with a new user's own account/server.
- [ ] Verify a complete command/reply flow and remote-button launch.
- [ ] Verify built-in and remote microphone paths independently; do not advertise remote capture until tested.
- [ ] Test microphone permissions, listening indication, cancellation and privacy behavior.
- [ ] Treat wake words, release-to-stop push-to-talk, voice-specific routing and playback ducking as separate features requiring implementation/verification.
- [ ] Document that the current Smart Home page is provider setup/shortcuts, not yet a verified voice satellite.

## 7. Installation and recovery — requires a separately authorized device test

- [x] Document the exact model, firmware base, bootloader prerequisites and
  supported partition layout. [Developer-preview test target](DEVICE.md#developer-preview-test-target)
- [x] Download the exact [stock OTA](STOCK_FOUNDATION.md), verify all thirteen
  extracted inputs against the pinned stock profile, and repeat the neutral
  LCARS preflight with those files.
- [x] Reconstruct the seven [stock rollback inputs](RESTORE_PLAN.md#stock-rollback-input-rehearsal)
  and verify the entire stock AVB chain and saved slot-A fit offline.
- [x] Exercise the exact neutral candidate's dry run, interrupted-write restore
  and complete install/restore in a
  [file-backed rehearsal](RESTORE_PLAN.md#exact-neutral-candidate-rollback-rehearsal).
  Recovery transport and physical rollback remain separate hardware checks.
- [x] Interrupt all seven r2 target writes individually and directly restore
  the saved file-backed state. Verify the protected ranges in every case.
  [r2 interruption matrix](RESTORE_PLAN.md#interrupted-writes-on-all-seven-r2-targets)
- [x] Repeat all seven interruption and restoration cases with the staged
  `148a63d` ROM and shipped operator installer. Verify the saved fit, target
  readback, writer guard and protected ranges.
  [148a63d interruption matrix](RESTORE_PLAN.md#interrupted-writes-on-all-seven-148a63d-targets)
- [x] Generate the paired writer proofs from a
  [pinned transition review](CANDIDATE_INSTALLATION.md#stage-writer-inputs-from-a-pinned-review)
  and consume them in the exact candidate's file-backed dry run.
- [x] Repeat the eight slot A interruptions with both slots populated in
  a native file-backed layout. Verify all slot B bytes and the shared
  metadata throughout, and refuse a capture with a missing slot B hash.
  [Populated slot B rehearsal](../manifests/148a63d-populated-slot-b-rehearsal.json)
- [x] Check whether the exact rehearsal filesystems can fit a complete B
  foundation in the saved layout while reserving all captured A extents.
  Verify the smaller image padding against the unchanged AVB chain.
  [Slot B capacity and AVB evidence](SLOT_INSTALLATION.md#slot-b-capacity-on-the-archived-layout)
- [x] Reverify the archived B physical backups against the device capture.
  Check the archived logical images and stock bootstrap copies against the
  full OTA and audit all 13 stock AVB bindings.
  [Stock B restore inputs](RESTORE_PLAN.md#archived-slot-b-stock-restore-inputs)
- [x] Rehearse compact B metadata changes on a regular file with the saved
  device prefix, read back every staged image in both boot views and restore
  the original prefix after modeled interruptions. Hardware work remains open.
  [Compact B metadata rehearsal](SLOT_INSTALLATION.md#interrupted-compact-b-metadata-rehearsal)
- [x] Verify a live install and rollback dry run for the original
  `148a63d` engineering candidate in guarded RAM Recovery. Rehash all seven
  candidate and restore images, confirm protected bytes stayed unchanged,
  and verify Android returned on slot A. The newer trial needs its own run.
  [Live preflight evidence](RESTORE_PLAN.md#live-read-only-preflight-of-the-original-148a63d-candidate)
- [ ] Validate candidate against read-only live partition metadata and snapshot status before installation.
- [x] Verify the host Recovery inspector against saved native layout data and
  simulated read-only USB responses. The live session test remains pending.
  [Recovery inspection](CANDIDATE_INSTALLATION.md#inspect-an-existing-recovery-session)
- [x] Rehearse the seven-image Recovery backup and native fit using the
  file-backed layout. Fresh capture and physical rollback remain open.
  [Recovery backup](CANDIDATE_INSTALLATION.md#back-up-an-existing-qualified-recovery-session)
- [ ] Preserve and verify stock restore files, current recovery and necessary signing information.
- [ ] Test a RAM candidate where possible before requesting persistent installation.
- [x] Confirm the custom RAM menu on HDMI, physical-button navigation, Reboot
  system now back into Android, and Boot Linux from USB to the SanDisk desktop.
  Installed Recovery remains a separate gate. See the [layout and Fastbootd audit](PERSISTENT_FEATURES.md#installed-recovery-audit).
- [ ] Obtain authorization for the exact slot A installation plan; never infer permission to modify slot B.
- [ ] Test first boot/clean setup and upgrades using a suitable test device/data plan; do not wipe the owner's device automatically.
- [x] Identify the denied ADB shell permission in the exact stock-derived
  LCARS payload and build an offline unsigned test image with one policy
  permission added. Preserve authentication and verify the partition fit.
  [Installed Recovery ADB evidence](../manifests/148a63d-installed-recovery-adbd.json)
- [x] Reproduce the private signed Recovery shell trial, preserve the other
  14 AVB image bytes and verify that both mismatched pairs fail. Recheck
  seven target sizes, seven saved restore hashes and all 128 AVB states.
  [Signed Recovery trial](../manifests/148a63d-recovery-shell-avb-trial.json)
- [x] Rebuild and verify the private Recovery shell trial ZIP twice.
  Reconstruct the exact recovery through normal LCARS preflight and verify
  backward compatibility with the original 148a63d ZIP.
  [Portable Recovery trial](../manifests/148a63d-portable-recovery-shell-trial.json)
- [x] Verify the 40-file private Recovery shell trial set with the extracted
  operator tools. Run native saved-fit and interrupt each of the seven
  target writes on host files. Verify every restore hash and journal.
  [Trial delivery and rollback receipt](../manifests/148a63d-recovery-shell-trial-delivery.json)
- [x] Verify the private stock-policy and fixed-policy RAM comparison images
  offline. Both retain the same recovery ADB daemon and authentication
  settings. Nine host isolation fixtures passed.
  [RAM recovery-shell comparison](../manifests/148a63d-ram-shell-comparison.json)
- [x] Verify the RAM pair's exact host identity in an isolated local ADB
  fixture. A matching key passes the RSA challenge and an unrelated key
  is refused. [Host authentication evidence](../manifests/148a63d-ram-shell-host-auth.json)
- [ ] Boot the RAM comparisons and check USB authentication, shell identity
  and SELinux on the test box.
- [x] Replay the exact [trial recipient instructions](CANDIDATE_INSTALLATION.md#reproduce-the-private-recovery-shell-trial)
  from a fresh Linux host workspace. Verify the download set, local
  reconstruction and saved slot A fit against their pinned receipts.
- [x] Verify the exact signed shell trial's mapper and OTA metadata policy
  boundaries. Its ordinary authenticated shell lacks the writer access.
  [Signed-trial access check](../manifests/148a63d-recovery-installer-access.json)
- [ ] Verify recovery entry, USB ADB/fastbootd, Android reboot and an
  independently qualified root transport for stock restoration.
- [x] Document the exact verified-boot failures between writes and what
  remains unverified before Recovery. The `148a63d` and r2 audits each
  rejected all 126 mixed combinations.
  [Intermediate states](RESTORE_PLAN.md#verified-boot-between-writes)
- [x] Verify the archived Recovery handoff to bootloader Fastboot and the
  guarded RAM image. Replay all seven interrupted writes with the writer's
  new block-writability checks. Hardware failure re-entry remains open.
  [Transport and writability evidence](../manifests/148a63d-transport-writability.json)
- [ ] Verify and document which recovery entry points remain reachable if a
  failure happens before Recovery starts.
- [ ] Test rollback and repeat installation from the published instructions.

## 8. Public developer preview

- [ ] Publish buildable source, patch provenance, license notices and any required corresponding source; review redistribution rights for proprietary blobs.
- [ ] Prepare installation/upgrade/rollback instructions, known issues and tested hardware matrix.
- [x] Publish the `148a63d` [hardware validation matrix and known issues](KNOWN_ISSUES.md).
  Record the exact offline results, earlier hardware results, and current
  installation and rollback gaps.
- [ ] Include versioned artifacts, checksums, signing details and accurate experimental labels.
- [x] Stage the earlier candidate's eight private payloads and two metadata
  files. Verify the exact local set against the independently pinned
  [receipt](CANDIDATE_PACKAGING.md#verify-the-complete-download-set).
- [x] Stage and verify the [neutral artwork variant](../manifests/current-neutral-artwork.json)
  with its original generator, a complete AVB audit and a saved slot-A fit.
  Hardware verification and hosted asset checks remain open.
- [x] Verify all 23 files in the consolidated private r2 delivery, including
  the GoogleTest supplement and all prior source and notice companions.
  [Release receipt](../manifests/current-neutral-artwork.json)
- [x] Reverify the 20 previously scanned payloads and scan the three new
  or updated files in the consolidated private r2 set.
  [Privacy receipt](../manifests/neutral-r2-companion-privacy.json)
- [x] Rebuild the exact r2 ZIP, manifest and packaging receipt from the
  pinned source metadata and reviewed signed inputs.
  [Exact ZIP reproduction](CANDIDATE_PACKAGING.md#reproduce-the-staged-neutral-r2-zip)
- [x] Verify all 35 privately staged `148a63d` files and recreate the seven
  candidate images with the shipped operator tools and exact stock OTA.
  [Current host preflight](CANDIDATE_INSTALLATION.md#reproduce-the-148a63d-host-preflight)
- [x] Download and verify the complete older f38 draft, including its source
  supplement, public signing materials and two release metadata files. Repeat
  the [complete download check](CANDIDATE_PACKAGING.md#verify-the-complete-download-set)
  for the new release after staging.
- [x] Add bug-report instructions covering firmware/build identity and useful redacted logs. See `.github/ISSUE_TEMPLATE/bug_report.md`; final binary build identity remains a packaging gate.
- [x] Recheck all 40 private trial delivery files and the three exact
  userspace filesystems. The image rescan reproduces all 30 previously
  reviewed findings with zero decode gaps. The companion scan ties all
  flagged carriers to pinned source bytes and records 91 remaining
  upstream fixture decode limitations.
  [Trial privacy receipt](../manifests/148a63d-trial-privacy.json)
- [x] Refresh the private trial delivery with the hardened operator tools.
  Verify all 41 files from a fresh workspace, reproduce the same seven
  images and reject an older operator archive under the new name.
  [Refreshed delivery evidence](../manifests/148a63d-writability-delivery.json)
- [x] Reproduce the private Recovery shell host preflight from newly
  downloaded stock inputs in a clean Linux checkout. Verify all 13 stock
  hashes, both padded templates, and the exact signed-candidate receipt.
  [Fresh recipient replay](STOCK_FOUNDATION.md#fresh-recipient-replay)
- [x] Reproduce the current private Recovery shell trial on Debian 12.
  The 41-file verification, seven-image preflight and saved slot A fit
  match the prior reports. The incomplete saved slot B layout is refused.
  [Debian 12 trial receipt](../manifests/148a63d-bookworm-preflight.json)
- [x] Reproduce the format 4 Vendor preflight on Debian 12 using locally
  built EROFS tools. Verify all eight candidate and restore files against
  the file-backed slot A capture. Hardware restore remains open.
  [Debian 12 Vendor receipt](../manifests/148a63d-vendor-bookworm-preflight.json)
- [x] Run the current writer on the exact patched Recovery and Vendor
  images in the saved slot A geometry. Verify the zero-write dry run, all
  eight install and restore readbacks, and recovery from eight simulated
  interrupted writes. Confirm that production staging refuses the rehearsal
  package. [Exact format 4 rollback](RESTORE_PLAN.md#exact-patched-recovery-and-vendor-rollback-rehearsal)
- [x] Reproduce the operator companion with standalone backup verification.
  Verify its saved slot A backup and repeat the eight-image Vendor preflight
  from the extracted bundle on Debian 12.
  [Operator backup replay](../manifests/148a63d-operator-backup-replay.json)
- [x] Verify all 47 files in the private trial staging set with the new
  APEX source and notice companions. Bind both ROMs to the audited System
  payload and rebuild from the reviewed Marisa archive.
  [Private APEX source delivery](CANDIDATE_PACKAGING.md#private-trial-delivery-with-apex-source-and-notices)
- [x] Review the exact format 4 rehearsal ZIP for changes after the prior
  privacy audit. Match the unchanged files to the previously scanned images
  and scan the seven changed policy files, all remaining ZIP members and the
  nested Recovery notices. [Format 4 receipt](../manifests/148a63d-format4-privacy.json)
- [x] Fetch the pinned format 4 operator and Recovery sources into a fresh
  checkout and verify the exact private download set. Reproduce the eight
  images and saved slot A fit on Debian 12 with verified stock inputs.
  [Fresh format 4 recipient replay](../manifests/148a63d-format4-fresh-recipient.json)
- [ ] Review final hosted release contents for personal data and keys.
- [ ] Publish the developer preview under the owner’s existing release authorization after the required installation/recovery, rights and final-artifact gates pass.
- [ ] Require repeatable installation/recovery and resolved critical stability issues before calling it stable.

## Evidence already available — re-test after integration

- [x] User verified remote navigation/select, Settings tap/hold, and widget double-press on the development device.
- [x] User verified AirPods removal pause and reinsertion resume after the duplicate-pause fix.
- [x] User verified custom boot animation visually; it must not delay boot.
- [x] Eight Java host suites passed for button gestures, AirPods parsing/state, sync math, HDMI caps, server URI validation and native replay flags; the current local suite has 194 Python cases (five signed AVB cases skipped without build tools); CI runs the signed fixtures separately.
- [x] Main Settings categories and the native Remotes & Accessories AirPods link were inspected live; link opens pause/resume and Back returns correctly.
- [x] Smart Home provider configuration/shortcut UI installed; no provider account or voice conversation verified yet.
- [x] Built-in microphone produced a one-second 16 kHz capture; samples discarded, not saved or transmitted.
- [x] Earlier offline image candidates passed size/metadata/AVB checks. This does not certify the newest app/Settings changes are in those images.

## Launcher options checkpoint — 2026-11-23

- [x] Install upstream-signed ARM32-compatible FLauncher 0.18.0, LTvLauncher 2026.11.23, and Bridge Console TV 0.61 preview as choices alongside Android TV Home.
- [x] Add Settings → Home screen with confirmation, preview and native Android Home-role switching; keep current default.
- [x] Launch all three alternatives successfully; reselect current Android TV Home and verify Android role callback accepted=true and default resolver unchanged.
- [ ] Test actual changes to each alternate default, remote Home behavior, reboot persistence and switching back.
- [ ] Review corresponding-source and redistribution requirements before bundling downloaded APKs in public ROM artifacts.

## Smart Home expansion — research, not release claims

- [ ] Assess Matter controller and Thread border-router feasibility as separate features; see SMART_HOME_ROADMAP.md.
- [x] Read-only evidence: vendor Thread HAL registered and configured for Spinel UART transport. No network commissioning/reset performed.
- [ ] Verify actual Thread operation before advertising support.
- [ ] Keep room-temperature features tied to a real external sensor, not the chip's thermal reading.

## Offline release checkpoint — 2026-11-24

- [x] Assemble and independently reproduce the controlled launcher's 445-file
  corresponding-source/notice bundle; see LAUNCHER_SOURCE_BUILD.md. This is
  component source delivery, not proof of complete ROM release readiness.
- [x] Rebuild the launcher's ARMv7 SQLite from the staged corresponding
  sources and match every byte outside the original GNU build ID. Fixed
  debug paths yield identical binaries from two fresh build directories.
  [SQLite recipe and evidence](LAUNCHER_SOURCE_BUILD.md#reproducing-the-armv7-sqlite-library)
- [x] Match the shipped Flutter engine to its official Maven artifact,
  read back the launcher's 1,588 recorded Dart inputs, and replay the ARMv7
  AOT compiler against the preserved kernel.
  [Flutter evidence](LAUNCHER_SOURCE_BUILD.md#armv7-flutter-engine-and-dart-aot)
- [x] Resolve the launcher's dependencies offline from the exact source
  companion, regenerate the plug-in registrant and Dart kernel, and
  reproduce the shipped ARMv7 AOT library from the new kernel.
  [Source-to-kernel receipt](../manifests/launcher-flutter-frontend-rebuild.json)
- [x] Compile and relocate DataStore's protobuf dependency from the staged
  Java sources and reproduce the complete JAR used to build the launcher.
  [Protobuf recipe and evidence](LAUNCHER_SOURCE_BUILD.md#reproducing-the-datastore-protobuf-jar)
- [x] Verify the launcher companion's 43 native source archives against the
  pinned Flutter checkout and resolve its 14 CIPD package instances.
  [Native build preflight](../manifests/launcher-flutter-native-preflight.json)
- [x] Map every planned direct ARMv7 link object to a tracked or generated
  input and confirm that all 16 tracked-source projects have staged archives.
- [x] Trace the 78 planned objects in the six directly linked static
  libraries to five staged source trees and one generated Dart version input.
- [x] Read back all six compiled Flutter static libraries and verify the
  names, order and bytes of all 78 members against the linked objects.
- [x] Trace all 53 generated source paths to their Ninja rules and verify
  the declared tracked inputs against the 12 pinned project trees.
- [x] Replay the generated Dart version file with two independent reflogs
  and match the exact build output.
- [x] Verify the staged ICU data against the reference engine ELF and
  reproduce its generated assembly and ARM object.
- [x] Reproduce all 51 linked Impeller shader sources byte for byte by
  replaying their compilation, archiving and embedding rules offline.
- [x] Verify the pinned Flutter ARMv7 linker/NDK inputs and reproduce the
  scratch link from its captured files. The complete engine link is separate.
- [x] Verify the actual ARMv7 link response and all 3,124 compiler
  dependency records. Stage and verify the pinned GoogleTest supplement
  alongside the existing launcher source companion.
- [x] Rebuild the full unsigned LTvLauncher ARMv7 APK from the staged
  source with pinned tools and an offline Gradle dependency cache. Match
  all 590 members and test local APK signing and staging with an isolated
  recipient key.
  [Recipient build and signing evidence](../manifests/launcher-recipient-apk-replay.json)
- [x] Reproduce the complete Flutter ARMv7 library byte for byte against
  both the pinned release ELF and the signed launcher APK member.
- [x] Verify the private r2 download set with the recipient verifier and
  reject a copy with the GoogleTest source supplement omitted.
- [x] Verify production-key package/APEX signing in the private rehearsal with
  pinned public inventory; all 31 APEX filesystem metadata comparisons passed.
  Whole-image AVB, OTA trust and hardware acceptance remain separate gates.
- [x] Export and validate a Google-free composition profile and pinned 27-file
  recipe; verify existing metadata, including labels/capabilities, and exact
  expected additions against the tested private candidate.
- [x] Finish the deterministic local Google-app composer and coherent AVB rebuild
  against the exact `1ac457e` candidate: two actual runs produced identical five
  images, all ten independently rehashed. Public binary installation is pending.
- [x] Complete the bounded target-files build and integrate the neutral controlled
  launcher pin at source `1ac457e`; verify the exact signed launcher survives.
- [x] Re-run final base-image privacy, content, metadata, size and AVB checks on
  the exact signed `1ac457e` candidate; see DEVELOPMENT.md for scope and limits.
  GApps composition and final packaged ZIP checks remain separate.


## Corrected f38 candidate checkpoint — 2026-11-24

- [x] Complete the corrected candidate at frozen product source
  `f38da52af274a0e50c92a10cf279e62f44125358`, including the loadable remote
  permissions XML with all three requested grants. Historical `1ac457e` evidence
  above does not replace this candidate's checks.
- [x] Recheck production package/APEX signatures, OTA trust replacement, native
  metadata intent, image privacy/notices and stock-template AVB on this exact
  candidate. Independent audit SHA256:
  `774a819f5b13f6634bab41f603b610be72bc65e8a63b53262f08c4007de3f1a5`.
- [x] Verify the vanilla ZIP by complete member readback and independently repeat
  local Google composition with identical five-image outputs. Google-containing
  outputs remain private; no redistribution authorization is inferred.
- [x] Audit all 1,430 project revisions and reconstruct eleven modified/new files
  across five projects. Publish the missing SetupWizard source supplement at
  `225a2828d025ea9967d27ed2d0ee6455d555d395`; frozen product source requires that
  companion. See FROZEN_F38_REPRODUCTION.md for exact source/build identity.
- [x] Reproduce launcher/native-library/notices and animation staging in a sparse
  workspace using pinned SDK/JDK inputs. This does not prove a clean whole-ROM
  rebuild or reproducible private signatures.
- [x] Capture a fresh private sixteen-partition current-device restore baseline,
  matching live hashes before/after capture; verify its AVB consistency. Actual
  restoration and external hardware trust remain untested.
- [x] Complete the authorized read-only Android A → Recovery → fastbootd → Android A
  roundtrip over USB. This verifies the existing installed development recovery,
  not the candidate's stock bootstrap or production signing key acceptance.
- [x] Qualify the pinned recovery RAM helper and read-only metadata inspection
  on the existing development recovery: native execution passed; metadata
  remained byte-identical before/after mounting with replay disabled.
- [x] Complete the native Recovery raw-writer dry-run for the exact corrected
  candidate and seven-target transition: all targets classified old, no writes
  requested, protected physical/prefix hashes unchanged, Android A returned.
  This does not qualify persistent execution or replacement recovery.
- [x] Obtain approval for the exact seven-target slot A transition and shared
  data factory reset; install and fully read back the corrected f38 image set.
  Owner confirmed the reset reached Android setup; setup completion and input
  checks remain pending.
- [ ] Complete installation, clean setup, recovery and rollback tests of the exact
  production-key candidate before publishing binaries. Preserve slot B throughout.

- [x] Rehearse Controls 1.1 and the Music session cleanup in private vanilla
  images. Read back both APKs, verify filesystem content and metadata, rebuild
  AVB, reproduce all five image hashes, and apply-check all eight source patches.
  See `manifests/f38-app-integration-rehearsal.json`. Those changes now have a
  clean full-source build and final-image readback in the current candidate.
  Hardware verification remains required.


## Normal-user installation rehearsal — owner request, 2026-11-24

- [x] Verify the actual LCARS archive with the portable host preflight. Check
  all 13 AVB bindings, prepare the seven images and confirm fit and restore
  hashes against the saved slot-A trial. Fresh capture, signed release inputs
  and hardware verification remain open. [Local preflight](CANDIDATE_INSTALLATION.md#prepare-a-verified-lcars-zip-locally)
- [x] Repeat the layout and rollback-file check using the public preflight and
  pinned native `lpdump`, with a matching saved A result and a refused saved B.
  [Saved fit check](CANDIDATE_INSTALLATION.md#check-a-saved-layout-and-restore-files)
- [x] Verify the staged Linux x86-64 native layout-reader archive and reproduce
  the exact neutral r2 preflight from an extracted copy without the Android tree.
  [Host tool companion](CANDIDATE_INSTALLATION.md#native-layout-reader-for-linux-x86-64)
- [x] Reproduce the neutral r2 archive preflight from staged downloads, fresh
  stock extracts and a newly prepared tool kit. Both tested LZ4 versions
  produced the same seven image hashes and 13 verified AVB bindings.
  [Recipient preflight receipt](../manifests/neutral-r2-recipient-preflight.json)
- [x] Rehearse the same workflow on Debian 12 x86-64 with distro tools.
  Compare both reports with the Debian 13 run and repeat the saved-layout
  acceptance and refusal cases. [Debian 12 receipt](../manifests/neutral-r2-bookworm-preflight.json)
- [ ] Provide a supported installation route using published downloads and a
  standard computer, with exact prerequisites and clear supported-device/firmware
  limits. The current raw-image ZIP is not a sideload OTA.
- [ ] Make backup, target selection, verification and rollback reproducible from
  the published instructions without private server access, private scripts,
  manually authored trust booleans or an AI operator.
- [ ] Rehearse that exact public route and record device state, every write,
  protected slot/metadata checks, fresh setup and recovery results. The private
  developer trial is not a substitute for this acceptance test.


## Custom recovery required for the public build

- [x] Build and reproduce a stock-compatible ARM32 LCARS prototype offline.
  The archive preserves stock Fastbootd and boot-control services. The ARM
  emulator checks factory loading and menu dispatch. See the
  [prototype evidence](PERSISTENT_FEATURES.md#stock-compatible-arm32-lcars-prototype).
- [x] Publish the source-only prototype recipe and reproduce the exact image
  from that commit. The recipe verifies the stock firmware and header hashes.
  [Pinned recipe](https://github.com/firejackson1/jarvis2-os/blob/1409c21924d1040024c9521749248e05d7f78315/docs/STOCK_LCARS.md)
- [x] Rehearse the prototype's AVB binding offline with an ephemeral root key.
  Verify the whole chain and reject a stock image substituted for the prototype.
- [x] Reproduce the exact Recovery image using the portable tool kit and a
  separately supplied stock image. Verify two identical private LCARS ZIPs,
  local reconstruction from the archived plug-in and the resulting AVB chain.
  [Candidate packaging](CANDIDATE_PACKAGING.md#include-locally-assembled-lcars-recovery)
- [x] Bind the LCARS plug-in's exact compiler inputs to pinned revisions and
  reproduce its notice companion twice. Include it with the same plug-in in
  any final artifact review. [LCARS notice manifest](../manifests/lcars-notice-provenance.json)
- [x] Package the matching notices with the plug-in and independently
  verify the format 3 rehearsal ZIP through local `vendor_boot` reconstruction.
  [Candidate packaging](CANDIDATE_PACKAGING.md#include-locally-assembled-lcars-recovery)
- [x] Assemble the LCARS root binding directly from verified stock templates
  and a local Recovery image. Reproduce the five rehearsal ROM images and
  verify that the completed chain rejects stock Recovery substituted for LCARS.
  [LCARS AVB assembly](AVB_IMAGE_ASSEMBLY.md#bind-a-locally-reconstructed-lcars-recovery)
- [ ] Include the new compatible LCARS recovery and its source/build provenance
  in the final package and coherent AVB chain. Do not treat the stock-recovery
  engineering trial as the final product.
- [x] Recompose optional Google apps privately against the exact current LCARS
  candidate. Recheck both complete outputs, all 21 tracked unchanged members,
  and the `vendor_boot` binding with temporary keys. Repeat for neutral artwork.
  [Offline rehearsal](GAPPS_COMPOSITION.md#lcars-integration-rehearsal)
- [ ] Verify HDMI, box-button operation, USB keyboard and remote input in RAM
  before considering another recovery write.
- [x] Inventory the HIDL Bluetooth service, ARM32 library providers and
  bootstrap linker in the exact stock and signed Recovery inputs.
  [Bluetooth transport dependencies](PERSISTENT_FEATURES.md#recovery-bluetooth-transport-dependencies)
- [x] Verify Bluetooth and HIDL manager linking in an isolated ARM32
  emulator. Reproduce the missing symbol and check six existing Recovery
  programs with the signed library selected for the fixture.
  [Host loader results](../manifests/148a63d-recovery-bluetooth-loader.json)
- [x] Verify separate Bluetooth library lookup in an ARM32 fixture, preserve
  six Recovery linker checks and resolve the stock Realtek vendor interface.
  [Namespace checks](../manifests/148a63d-recovery-bluetooth-namespace.json)
- [x] Compare Android and Recovery Binder startup and verify that the
  HIDL manager reaches the required device and version handshake in
  bounded host controls. [Binder prerequisites](../manifests/148a63d-recovery-hwbinder.json)
- [x] Boot full Recovery init in a diskless stock-kernel guest and observe
  the signed HIDL manager reach readiness twice with enforcing SELinux and
  guest-only labels. Production policy and namespace review remain open.
  [Enforcing guest receipt](../manifests/148a63d-recovery-enforcing-manager-guest.json)
- [x] Register and ping both stock Bluetooth HIDL interfaces in the enforcing
  Recovery guest. Confirm their absence in a boot with HAL startup disabled.
  [Registration evidence](../manifests/148a63d-recovery-bluetooth-registration-guest.json)
- [x] Verify the stock HAL's missing-controller callback and same-boot retry
  in the enforcing guest. Physical controller initialization remains open.
  [Missing-controller evidence](../manifests/148a63d-recovery-bluetooth-missing-controller.json)
- [x] Verify UART transmission from the stock HAL in the diskless Recovery
  guest. Observe HCI Reset and H5 Sync, compare silent and responding peers,
  and confirm that a complete mock reply reaches the guest UART receive
  register. Link configuration and physical pairing remain open.
  [Virtual UART evidence](../manifests/148a63d-recovery-bluetooth-virtual-uart.json)
- [x] Test the exact stock Bluetooth configuration in the enforcing guest.
  Verify that an unreadable file reproduces the failure, and that a readable
  file permits H5 setup and delivery of a reliable controller command to the
  emulated peer. Physical initialization remains open.
  [Stock configuration and H5 evidence](PERSISTENT_FEATURES.md#recovery-bluetooth-stock-uart-configuration)
- [x] Verify the stock RTL8852BS file selection and transfer in the
  enforcing guest. Check all 267 fragment payloads against the local stock
  inputs and verify HIDL initialization with the unmodified vendor library.
  Actual controller initialization remains open.
  [Firmware transfer evidence](PERSISTENT_FEATURES.md#recovery-bluetooth-rtl8852bs-firmware-transfer)
- [x] Start and stop a passive LE scan using the stock HAL in the enforcing
  Recovery guest. Verify delivery of one synthetic HID advertisement and
  compare against the no-advertisement control.
  [Scan transport evidence](PERSISTENT_FEATURES.md#recovery-bluetooth-le-scan-transport)
- [x] Verify the native Android Bluetooth core, LE bonding and HID Host
  interface entries in the enforcing, diskless Recovery guest.
  [Native probe readback](PERSISTENT_FEATURES.md#native-bluetooth-pairing-and-hid-host-dependencies)
- [x] Pass synthetic Consumer Control HID events through stock-kernel
  UHID and minui. Replay the rebuilt LCARS menu against those events and
  retain one virtual device through the reconnect-limit control.
  [UHID and menu evidence](PERSISTENT_FEATURES.md#recovery-remote-input-through-uhid)
- [ ] Implement and verify recovery-owned Bluetooth discovery/pairing/HID input
  for the onn remote; Android pairing and an input-only UI are insufficient.
- [ ] Recheck installer, recovery, Android return and rollback against the exact
  package containing that custom recovery.

## Snapshot space before installation

- [ ] From the exact release payload, record each dynamic partition's COW estimate. For the pinned snapuserd path, add 2 MiB per partition and round each result up to 4 KiB before summing. The vanilla reference measured 696,242,176 bytes across eight dynamic partitions. The private GApps reference measured 941,703,168 bytes for the same eight. Recalculate from each final signed payload and compare with space available to snapshots on the target device.
- [ ] For read-only preflight, record current slot flags, snapshot/merge state, logical partition extents and available userdata space. Report the allocation result as unknown until an installation test actually reserves space.
- [ ] Reserve `update_engine_client --allocate` for an authorized installation test. In the pinned Android source, `AllocateSpaceForPayload` prepares the target partitions and the Virtual A/B path can call `BeginUpdate` and `CreateUpdateSnapshots`. The command can change persistent update state.

## First boot after a recovery sideload

- [ ] Record the exact OTA SHA-256 and target slot. For a clean install, record the order of factory reset, sideload and first boot, plus the running Recovery slot at reset. If Recovery runs on an unverified target slot, a data wipe can mark that slot unbootable when the forward-merge marker is absent. Confirm the snapshot state before including a reset step in the recipient instructions. Exercise the same procedure documented for recipients. A host-side ADB push of the care map changes the test.
- [ ] Capture the first boot's `update_verifier` logs before another reboot. Record the boot ID, slot suffix and `ro.boot.veritymode` alongside them. With authorized ADB, use `adb logcat -b all -d -s update_verifier` and `adb shell getprop ro.boot.slot_suffix`. Preserve UART output if ADB becomes available too late. Run `adb shell getprop ro.boot.veritymode __UNSET__` to distinguish a missing value. An unset or disabled mode makes the pinned verifier skip partition checks before it opens the care map. Record that outcome as skipped even if the slot is marked successful.
- [ ] Verify the first boot actually checked partition data. For the snapuserd path, retain its per-partition `verification success. Duration` records with block device and size, and match their names to the expected snapshot partitions. The aggregate `Partitions verified by snapuserd daemon` message can occur with an empty handler list. For the fallback path, compare the partitions in `Finished reading blocks on partition` messages with the exact release care map. Investigate skipped partitions, fingerprint mismatches and missing care-map messages. In the pinned verifier, a missing or unreadable care map can still lead to a successful boot flag.
- [ ] Record the slot-successful result and snapshot merge completion separately. Recheck the other slot's boot flags after the merge before making any rollback claim.
