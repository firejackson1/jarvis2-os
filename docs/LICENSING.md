# Licensing and distribution review

This is an unofficial LineageOS-based project. We do not seek official-device
status at this stage and do not imply LineageOS endorsement. Original integration
code is Apache-2.0; upstream component licenses, authorship and notices survive.
The assembled ROM is not covered by a single replacement license.

## Distribution gates

| Component | Finding | Public packaging rule |
|---|---|---|
| Original app/configuration/tooling | Local project source, Android API use | Preserve Apache-2.0, NOTICE and upstream resource headers |
| LineageOS / AOSP | Multiple licenses, predominantly Apache-2.0 | Preserve component licenses/notices and exact source provenance |
| Linux kernel / kernel modules | The core payload matches Google's exact GKI release; vendor-module correspondence remains open | See KERNEL_SOURCE_PROVENANCE.md. Complete required source/build delivery and module review before public images |
| Stock firmware, vendor/ODM/HAL binaries | Redistribution rights not established by a local backup | Keep out of Git and release assets pending review; require users' local stock inputs where needed |
| ARM32 LCARS Recovery plug-in | The exact build links one project object and resolves its four shared libraries from stock Recovery | Include the pinned source and compiler-input notices with this plug-in. Derive `vendor_boot` from the user's local stock image |
| Experimental DTS replacement | Pinned upstream has no explicit grant for this file | Excluded; do not distribute copied/derived source or compiled replacement |
| FLauncher 0.18.0 | GPL-3.0-only | Pin and provide corresponding source/build material/notices before bundling its APK |
| LTvLauncher | GPL-3.0 | Pin exact release, source/dependencies and notices before bundling |
| Bridge Console TV | Owner-controlled original app; public repository hosts releases, not full development source | Audit development dependencies and preserve font/third-party notices; do not label it open source without a license |
| Google applications / Android TV Home | Proprietary, not granted by LineageOS source access | Do not bundle in public ROM without a verified redistribution license |

## Stock-file boundary in neutral r2

The [r2 boundary receipt](../manifests/neutral-r2-stock-boundary.json) binds the
five packaged images to the reviewed release ZIP. The comparison used 14
partition images from the pinned stock OTA, including its bootloader, and
checked 996 regular files from seven stock filesystems and 312 entries from
three stock ramdisks. It compared whole-file bytes across the 22 ROM ZIP
members, 5,354 installed userspace files, all 31 APEX filesystems and 49,278
nested ZIP members.

Three nonempty payloads match stock bytes. `snapuserd.rc` and `mke2fs.conf`
match pinned platform source files. The third match is one newline in the
generated `vndkcorevariant.libraries.txt`. A stock placeholder with a Dolby
library filename contains that same newline. The actual OEM Dolby library
and Dolby Vision firmware have different hashes and were absent from the
compared files, as were exact stock bootloader, kernel, module and vendor HAL
payloads.

Recovery reconstruction continues to use the recipient's stock inputs. The
packaged AVB files retain the stock graph and bind the locally reconstructed
Recovery image. The comparison covers whole files from the specified inputs.
Review of transformed code, replaced stock userspace, companion assets and
complete distribution rights remains open.
[Stock foundation](STOCK_FOUNDATION.md) ·
[Pinned snapshot init source](https://github.com/LineageOS/android_system_core/blob/ec299bf6da55702b7b9675d60a0faf2815f0dc6d/fs_mgr/libsnapshot/snapuserd/snapuserd.rc) ·
[Pinned filesystem configuration](https://github.com/LineageOS/android_system_extras/blob/994315964c73b871ae882fcbc3f1d0ae57084647/ext4_utils/mke2fs.conf)

## Stock-file boundary in 148a63d

The [148a63d receipt](../manifests/148a63d-stock-boundary.json) binds the
expanded comparison to the exact signed ROM ZIP and all five packaged
images. It includes the stock system, system_ext and product images
extracted and verified from the pinned full OTA. It covers 17 stock
images, 3,223 files from their filesystems and 312 stock ramdisk files.
On the candidate side it checked 5,355 installed files, 31 APEX
filesystems, 49,278 nested ZIP members and the 22 ROM ZIP members.

The scan found 745 distinct matching nonempty contents across 903
candidate locations. The three matches from the earlier stock input
scope had identical hashes. The expanded scan found one exact ELF and
one exact ZIP container. The ELF is the ARM Clang 17 UBSan runtime in the
VNDK APEX. The container is the CTS shim APEX. Both match bytes taken
directly from pinned Android Git objects. The receipt likewise traces
six UI sounds, the public fs-verity certificate, and selected scripts
and configuration to exact Git objects.

### Contents of stock APKs and APEXes

The [package comparison](../manifests/148a63d-stock-package-boundary.json)
extends the whole-file scan to 113 stock APKs and the contents of 31 stock
APEX filesystems. It checks 59,466 stock ZIP members and 748 regular files
inside the stock APEXes against the candidate files and nested contents.

Exact matches include three ELF files, two ZIP containers, and 7,720
other byte strings. The two ZIP containers are the APKs inside the CTS
shim APEX. Two of the ELF files are also inside the shim, and the third
is the ARM Clang UBSan runtime. Those matches trace to the same two
pinned Android Git objects verified in the whole-file scan. The DEX
header comparison found zero exact matches.

The audit compares whole files and members by SHA-256. Transformed
code, partial matches, and full corresponding-source and redistribution
review remain open.

Android's Clang 17 prebuilt includes the original toolchain CI manifest.
The verified UBSan companion carries six exact source trees and the
prebuilt's NOTICE. It matches the runtime found in both archived ROM
variants. [Clang 17 runtime evidence](../manifests/clang17-ubsan-source.json)

### Format 4 rehearsal boundary

The [format 4 content receipt](../manifests/148a63d-format4-content-boundary.json)
checks all 22 members of the patched LCARS rehearsal ZIP. The five partition
members are System, System Ext, Product, and the two AVB metadata images.
The Recovery plug-in and its seven-file notice archive are separate members.
The manifest pins the stock inputs and expected outputs for local Vendor
and Recovery reconstruction. The three prepared Vendor, init_boot and vendor_boot
images are absent from the ZIP. The digest comparison covered 17 stock
partition images and all 27 files in the optional GApps recipe.

All 5,355 installed regular files were compared with the earlier audited
archive. Seven files changed, all four SELinux policy files and their three
checksums. The reviewed policy staging command reproduced all seven,
and the three EROFS payloads matched the prior strict-policy image rehearsal
before AVB metadata. The scopes of the earlier APK and APEX comparisons
carry forward because every installed package matched exactly.

These are offline checks of the temporary-key archive. Production signing,
device validation and redistribution review are tracked separately.

The [format 4 privacy receipt](../manifests/148a63d-format4-privacy.json)
binds the three EROFS filesystems to the earlier reviewed image hashes.
Of 5,355 regular files, 5,348 matched the earlier extraction byte for
byte. The seven changed policy files, the other 19 ZIP members and all
seven files inside the Recovery notice archive produced zero new matches
or decode gaps under the pinned scanner. It detected a synthetic private
key marker in a control. The findings from the earlier review remain
recorded for the unchanged files. Repeat the check for the production
ZIP and the actual hosted companions.

### CTS shim prebuilt and source replay

The May 2023 Android import of build 10093150 matches the CTS shim in stock
and both archived ROMs. Its APEX container signature, AVB payload signature
and two nested APK signatures passed verification. The 23 companion test
APEXes from the same import reproduce the shim's embedded hash list in
the order declared by its build recipe.
[Original AOSP import](https://android.googlesource.com/platform/system/apex/+/41c9bb443f662c62f49c47038f3746b2c5542e2a)

The pinned Android 14 source templates reproduced both typed APK manifest
trees and the exact resource tables after linking with API 34. The AXML
files contain different source line positions. The privileged app's update
hash matches the archived AOSP CTS upgrade APK. The nonprivileged app's
update hash came from the published binary and its corresponding APK
remains unverified.
[Android 14 app source](https://android.googlesource.com/platform/frameworks/base/+/299fe6f5d6fc6f1af7c3411dcf4e5efdf7217368/packages/CtsShim/build/)

The 18-file source companion carries the app source and NOTICE, plus the
selected original APEX build rules and drop metadata. All files matched
their published Git objects. The exact historical CI manifest, native
library rebuild, and full signed APEX reconstruction remain open.
[CTS shim source and replay receipt](../manifests/cts-shim-source-replay.json)

## Component-specific exclusions

The lossless upstream kernel helper has a GPL-2.0 declaration, but that does not
license the rest of its repository. Public visibility or credit is not a general
permission grant. Independent patch tooling in components is experimental and
must not be mistaken for permission to redistribute its proprietary inputs or
for a complete public audio implementation. No third-party DTS source is included.

For the staged `148a63d` ROM, the seven prepared images leave vendor, ODM and
OEM as pinned stock references. The audited userspace files contain none of
the experiment's named HAL, DTS helper or configuration files. A scan of
182 configuration files found no feature or property enabling the experiment.
The Controls APK still contains its readiness check. Receiver playback remains
unverified. [Audio policy and payload receipt](../manifests/148a63d-audio-policy-coverage.json)

## Primary references

- https://source.android.com/docs/setup/contribute/licenses
- https://www.apache.org/licenses/LICENSE-2.0
- https://www.kernel.org/doc/html/latest/process/license-rules.html
- https://raw.githubusercontent.com/torvalds/linux/master/LICENSES/preferred/GPL-2.0
- https://github.com/LineageOS/lineage_wiki/blob/main/pages/gapps.md
- https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/licensing-a-repository
- https://github.com/kushmint/ONN4k-Lossless-Audio/tree/132a28b2c724eea05a8d5c5f436f672b2bcc7812
- https://gitlab.com/api/v4/projects/26632151/repository/files/LICENSE/raw?ref=0.18.0
- https://github.com/leanbitlab-org/LtvLauncher/blob/master/LICENSE
- https://github.com/firejackson1/bridge-console-tv

Audit performed 2026-11-23. This records the evidence and unresolved obligations;
it is not a certification that a future artifact is legally distributable.

The 2026-11-24 [GKI provenance check](KERNEL_SOURCE_PROVENANCE.md) found an exact
Google kernel-payload match and its pinned 20-project CI manifest. It narrows
the core-kernel source question but does not establish vendor-module source,
complete corresponding-source delivery or whole-ROM distribution clearance.

## Additional launcher inventory

The exact Bridge Console TV 0.61 preview APK contains owner application classes,
ZXing 3.5.3 and NanoHTTPD 2.3.1, with no native libraries or Flutter assets found.
Its packaged notices include Apache/BSD terms, Antonio OFL, and a jai-imageio BSD
notice retained conservatively. Owner-authorized binary inclusion is distinct
from a grant to label the whole application open source. Available historical
0.38 build source is not exact provenance for the 0.61 release; preserve the
actual APK hash/signature/notices and review later assets/code before bundling.
No bundled-default change has been made on the basis of this inventory.

The controlled LTv candidate now has a reproducible 445-file corresponding-source
bundle: original application, 137 locked hosted packages, five framework SDK
source packages, the resolved 74-coordinate Maven source set and supplements,
43 native source/header/build-input archives, exact SQLite/protobuf recipes,
build records and cumulative notices. Material Icons attribution preserves its
CC BY 4.0 license and identifies APK font subsetting. See LAUNCHER_SOURCE_BUILD.md
and the exact source-bundle whitelist. The r2 audit verifies this launcher
APK inside the ROM and checks its SQLite library both in the APK and beside
it. The library rebuild matches the distributed ELF outside the GNU build
ID. The full ROM redistribution review is still open.
[SQLite rebuild evidence](LAUNCHER_SOURCE_BUILD.md#reproducing-the-armv7-sqlite-library)

Userspace review located embedded WebView Credits and existing GNU license texts.
The supplemental notice packet preserves component-specific license texts,
source/recipe links and reproducibly extracted Credits. See USERSPACE_NOTICES.md.
Recheck actual final-image versions, notice preservation and complete image
contents before publication. Kernel/vendor exclusion alone is not a userspace
license audit; historical broad collection flags do not substitute for this
component-level evidence or final-artifact review.

The [neutral r2 selected source review](USERSPACE_NOTICES.md#selected-native-source-materials-for-neutral-r2)
adds exact source snapshots and a tested installed-file inventory for 18 native
projects, plus the pinned WebView FFmpeg source and LineageOS build patches.
The ARM32 WebView build and FFmpeg relink were verified. The corrected
WebView ELF matches the pinned prebuilt outside its GNU build ID.
Review of the remaining Android and APEX dependencies and stock-input
rights continues. [WebView build and relink evidence](WEBVIEW_REBUILD.md#arm32-build-and-readback)

Modified Settings XML now retains its original notices and explicitly records
local modification and the pinned upstream file/revision. This does not change
upstream ownership or the license of bundled application payloads.

## LCARS Recovery plug-in notices

A diagnostic relink reproduced the published recipe's plug-in exactly. The
linker's archive extraction log was empty. Its shared dependencies are
`librecovery_ui.so`, `libdl.so`, `libc++.so` and `libc.so`. An identical-object
compile captured and hashed 156 source and header inputs. The notice companion
includes that index, the project license, and the exact notices for the AOSP
Recovery, Bionic, libc++ and Clang input revisions. Both builds of the notice
companion matched byte for byte. Its file and member hashes are pinned in
[the LCARS notice manifest](../manifests/lcars-notice-provenance.json).

The notice companion covers the pinned plug-in. Whole-ROM and proprietary stock
input reviews remain open.
[AOSP Recovery notices](https://android.googlesource.com/platform/bootable/recovery/+/2e6ff7bc40063d38fc5478389a47c0fafba20bfd/NOTICE),
[Bionic notices](https://github.com/LineageOS/android_bionic/blob/442faf6e7583037dfffdd49425f8659f6a3e3694/libc/NOTICE),
[libc++ license](https://github.com/LineageOS/android_external_libcxx/blob/106fdb332fcd4cab59bf694cf8272e71a67e7845/LICENSE.TXT),
[Clang prebuilt notices](https://android.googlesource.com/platform/prebuilts/clang/host/linux-x86/+/7154d3eddcb62ff7909a6ae2bf0c03e445e65bc4/clang-r510928/NOTICE).
