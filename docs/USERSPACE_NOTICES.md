# Userspace notices and source index

The assembled ROM keeps upstream embedded notices. Supplemental readable copies
and exact source/build references are indexed in
[userspace-notices.json](../manifests/userspace-notices.json). The index describes
an inspected baseline; check the final build's versions and resource hashes.
It does not cover unshipped stock kernel/vendor images or certify all licensing.

The small verbatim files under notices/userspace preserve rsync's additional
permission text, NTFS library terms/attribution and Chromium's license. Original
GNU license texts also appear in the combined image notices. An absent per-module
NOTICE association alone does not show that the full license text was missing.

WebView's full Credits document is already embedded in its Chromium
Brotli-compressed DataPack resource. To obtain a readable supplemental copy from
the exact final APK, on a host with Python 3 and system libbrotlidec:

```sh
python3 tools/extract-webview-credits.py /outside/source/webview.apk \
  /outside/source/new-webview-Credits.html
```

The output must be new. The helper bounds the ZIP member, DataPack tables and
Brotli expansion, and requires one Credits resource. Compare the printed digest
with the source index for the supported WebView version. It reads data without
running the APK or its ARM native library. A different version must be reviewed
and indexed rather than silently accepted as the current material.

For the inspected baseline, extraction reproduced 9,316,146 bytes with SHA-256
`62f3d14545ae237c97aa64876f9141fa4fd0ed9995666d4ac724b421ba15e2b3`.
The supplemental packet can carry that document compressed with gzip mtime=0,
alongside the verbatim notices and index. Generated Credits and archives stay
outside Git. They contain no SDK/tool caches, private build state or keys.

The index also identifies the Chromium tag, FFmpeg dependency revision, relevant
build flags and pinned WebView patches. Preserve these source/build references
when distributing the userspace images; do not describe a prebuilt-only source
repository as the complete preferred source of its native components.

## Selected native source materials for neutral r2

The additional staged source archive contains the exact trees of 18 native
Android projects and two WebView inputs. It groups filesystem tools such as
e2fsprogs, F2FS and NTFS, networking tools including iproute2, iptables, dnsmasq
and rsync, and other directly mapped components such as strace, nano and Vim.
The source index records each pinned commit, tree, source archive, build and
license file index, and files identified by Android's module inventory.

Each of the 16,085 native project archive members matches its Git blob and
mode. The 1,112 matched installed paths were read back from the neutral r2
filesystems. The r2 image NOTICE files and the embedded WebView Credits also
match their earlier pinned hashes. The raw zstd Git blobs preserve the original
source bytes for files whose archive export applies line-ending conversion.

The official Chromium FFmpeg source archive matches all 11,351 files in the
Git tree pinned by WebView's DEPS. The companion carries the verified FFmpeg
license files, 13 Lineage WebView patches and the WebView build recipe. See the
[Chromium FFmpeg source](https://chromium.googlesource.com/chromium/third_party/ffmpeg/+/5c85ff666b3434d9323b83437f910ad8431ab7c9)
and [LineageOS WebView build sources](https://github.com/LineageOS/android_external_chromium-webview_patches/tree/544b12e3d42a02b4337f31819f6ba917187dcccf).

The ARM32 WebView build and the diagnostic FFmpeg relink passed. With
complete ANGLE history, the rebuilt native library matched the prebuilt
outside its GNU build ID. Coverage of the remaining Android and APEX
dependencies and distribution review for stock inputs are separate gates. The neutral r2 ZIP carries five userspace/AVB
images and the LCARS plug-in. The stock kernel and vendor partitions are local
inputs outside that delivery archive.

The [WebView rebuild record](WEBVIEW_REBUILD.md) pins the Chromium checkout and
depot_tools and verifies the patch replay and ARM32 APK readback. It also
documents the corrected icon paths and the density difference between the
documented build and the shipped prebuilt.

## Partition license graphs and native source for 148a63d

The [148a63d source coverage receipt](../manifests/148a63d-userspace-source-coverage.json)
binds the producing build's three userspace license graphs to the staged ROM,
the unsigned and signed target-files archives, and the pinned Android manifest.
Android's `listshare` resolved 464 project paths for `system`, 120 for
`system_ext`, and 106 for `product`. The union contains 477 paths. The
Android manifest pins 476 of them and the ROM revision pins
`device/onn/jarvis2`. Android's `checkshare` reported `PASS` on all three
graphs. These graphs include host tools and transitive dependencies. The tool
results alone do not determine distribution rights for all components.

The private `jarvis2-148a63d-native-source-supplement.tar.gz` carries all
14,758 tracked files and symlinks from eight pinned Android projects.
The companion covers FreeType, fsverity-utils, iputils, libchrome, libcups,
libxml2, OpenThread and SELinux. All 14 selected installed files matched the
unsigned archive, signed archive and final filesystem readback. Two source
exports matched byte for byte. The export uses raw Git objects to preserve
modes, symlinks and files excluded by upstream archive filters.

To reproduce the three project inventories, build Android's `listshare`,
`dumpgraph` and `checkshare` commands from `build/make/tools/compliance`
with the pinned Go prebuilt and the Android tree's local Go modules. Run
them from the producing Android source root with each `metadata_root`
from the receipt. Use `dumpgraph -label_conditions`. Compare the CSV and
edge-list digests with the receipt. The raw Git source archives and all
three CSVs are included in the companion.

The modern `system` libxml2 source here is separate from the historical
VNDK libxml2 source below. The selected archive set leaves other source
obligations and the whole-ROM rights review open.

### BPF libraries and Rust standard library

The [BPF and Rust receipt](../manifests/148a63d-bpf-rust-source-coverage.json)
traces three shipped ARM libraries from the producing Android build through
the signed target-files archive and the exact staged system image.

- `libbpf_bcc.so` links three BCC objects and loads `libbpf_minimal.so`.
  The latter links six libbpf objects plus `libelf.a`, `libz.a` and
  `libzstd.a`. The recorded link also includes C++ demangling and Clang
  builtins. The companion preserves the pinned BCC, libbpf, elfutils and
  zlib Git blobs. The existing native source packet carries the pinned zstd
  tree. The two BCC gitlinks are outside the selected module inputs and
  remain identified by their commit IDs. Three libbpf header symlinks
  resolve to the pinned Bionic checkout when libbpf is placed under
  `external/libbpf` in the Android source tree.
- Soong compiled `libstd.dylib.so` from the Rust 1.75 source included by the
  pinned Android Rust prebuilt project. The standard library and 11 sysroot
  dependency files trace 585 distinct source inputs, and all 585 match Git
  blobs in the companion. It also includes the relevant build files, Rust
  build manifest and notice texts. One upstream ELF core dump under the
  Rust source directory was excluded and was absent from the compiler inputs.

The archived sources and the recorded compiler/link inputs support provenance
review for these three libraries. The rest of the toolchain and the
whole-ROM corresponding-source review remain open.

### Platform ANGLE graphics libraries

The [platform ANGLE receipt](../manifests/148a63d-angle-source-coverage.json)
binds the staged system image's three ARMv7 ANGLE libraries to the
producing Android checkout. The recorded link and archive arguments lead
to 714 object files, each with its compiler dependency file. The companion
preserves the selected ANGLE Git inputs, build and license files, and 20
generated compiler inputs. The 254 direct compiler inputs outside ANGLE
matched Git blobs across seven other pinned Android projects.

The ANGLE source export reproduced byte for byte. Relinking the retained
objects and static archives with the producing build's Clang flags and
strip options produced byte-identical copies of all three installed
libraries. The relink used retained objects. A fresh ANGLE compile remains
part of the independent Android rebuild.

This is Android's platform ANGLE build. Chromium's WebView uses its own
[ANGLE revision and source recipe](WEBVIEW_REBUILD.md#source-and-dependency-pins).

### Configurable audio policy libraries

The [audio policy receipt](../manifests/148a63d-audio-policy-coverage.json)
binds four ARM32 libraries to the exact staged system image. All four
matched the original and signed target-files archives. Relinking and
stripping the retained objects reproduced the installed bytes.

The companion archives the Parameter Framework tree and selected
`frameworks/av` inputs, including their build files and notices. Both
exports reproduced byte for byte. Compiler dependency files for the 111
linked objects trace source inputs to 13 pinned Android projects. The
Parameter Framework ASIO include alias resolves inside its source archive.

The pinned stock vendor and OEM policies select the configurable engine.
The stock ODM policy path points to OEM, and the vendor parameter framework
configuration names `libpolicy-subsystem.so`. All 17 direct ELF dependency
names resolved to ARM32 files in the extracted system image or Runtime APEX.
Android linker namespace behavior and audio output still require device tests.
See the [experimental audio boundary](LICENSING.md#component-specific-exclusions).

### FLAC in the Media APEX packages

Five ARM32 FLAC library paths in the signed `148a63d` Media and Media
Software Codec APEX packages match the retained Soong output and independent
rebuild. Three unique libraries link the same static `libFLAC` archive.
The Codec2 decoder links `libstagefright_flacdec.so`, which is installed
in both APEXes. Recreating the static archive from the retained 15 objects
matched it byte for byte. The compiler dependency files identify 45
inputs from the pinned FLAC tree. This archive replay reused compiled
objects. [FLAC readback and source receipt](../manifests/148a63d-apex-flac-source.json)

The pinned FLAC library inputs carry the Xiph BSD terms, with the MD5
implementation identifying its public-domain origin. The project-wide
Android license rule also includes terms for other parts of the source
tree. The supplemental APEX notice text includes all five original FLAC
texts. Its XML associates those texts with the two Media APEX library
paths. The receipt explicitly maps the three Media Software Codec paths
to the same source and notices. Keep the verbatim FLAC texts alongside
the ROM with the source companion. [Xiph FLAC licensing](https://xiph.org/flac/license.html)

The private `jarvis2-148a63d-libflac-source.tar.gz` contains all 45 FLAC
compiler inputs plus eight build, metadata and notice files. Two exports
matched each other and every member matched its pinned Git blob. From a
clean checkout of the pinned AOSP `external/flac` project, use the
receipt from the Jarvis2 OS repository to reproduce the exact archive.

```bash
receipt=/path/to/jarvis2-os/manifests/148a63d-apex-flac-source.json
checkout=/path/to/external/flac
commit=$(jq -er '.source_revision' "$receipt")
prefix=$(jq -er '.source_archive.prefix' "$receipt")
mapfile -t sources < <(jq -er \
  '(.flac_compile_inputs + .source_archive.additional_paths) | sort[]' "$receipt")
set -o pipefail
git -C "$checkout" archive --format=tar --prefix="$prefix" \
  "$commit" -- "${sources[@]}" | gzip -n -9 > jarvis2-148a63d-libflac-source.tar.gz
sha256sum jarvis2-148a63d-libflac-source.tar.gz
```

Compare the result with `source_archive.sha256` in the receipt. Repeat the
readback against the exact signed production Media APEX packages.

### ethtool and libmnl in the Tethering APEX

The signed `148a63d` System image and signed target-files archive carry
the same Tethering APEX. Extracting `bin/ethtool` from its payload yielded
the pinned ARM32 executable. Fresh compilation from the Android source
tree and a second compile from a fresh extraction of the source archive
each reproduced all 78 objects, the linked ELF and the stripped executable
byte for byte. Both used the pinned Android compiler, startup objects and
link stubs. [Tethering source and build receipt](../manifests/148a63d-apex-ethtool-source.json)

Four of the compiled objects come from the bundled libmnl. The APEX text
notice includes ethtool's GPLv2 terms and libmnl's LGPL 2.1 terms. The XML
retains those texts and associates the ethtool notices with
`bin/ethtool`. The source receipt explicitly associates the bundled
libmnl notice with that binary too. The source archive carries all 193
files from the pinned Android project with original Git modes and
bytes, including its build file and the complete libmnl subtree.
[Android ethtool source](https://android.googlesource.com/platform/external/ethtool/+/62a7551d5eb0a441031ffd800ffddff97e527564)
· [Upstream ethtool releases](https://www.kernel.org/pub/software/network/ethtool/)

From the pinned Android `external/ethtool` checkout, reproduce the
companion source archive.

```bash
set -o pipefail
git -c tar.umask=0022 archive --format=tar --prefix=ethtool-62a7551d5eb0/ \
  62a7551d5eb0a441031ffd800ffddff97e527564 \
  | gzip -n -9 > jarvis2-148a63d-ethtool-source.tar.gz
sha256sum jarvis2-148a63d-ethtool-source.tar.gz
```

Check the digest against the receipt and keep the source archive and
notices with the corresponding preview. Repeat the binary and notice
readback on the signed production Tethering APEX.

### libfuse and Marisa inside APEX APKs

The signed target-files archive and installed `148a63d` System image
contain matching MediaProvider and ExtServices APEXes. The ARM32
`libfuse.so` and `libfuse_jni.so` are inside MediaProvider.apk. The
JNI library loads `libfuse.so` directly. ExtServices packages
`libtextclassifier.so`, whose link uses the Marisa static archive. The
retained unstripped link output defines 62 Marisa symbols. The three
shipped libraries match their retained and independent Soong outputs.
[APK library and source receipt](../manifests/148a63d-apex-embedded-native-sources.json)

A fresh compile from each packaged source tree reproduced every one of
the 14 libfuse and nine Marisa objects and both resulting library files.
The replay used the pinned platform toolchain and existing Android link
inputs. The deterministic source archives preserve all 43 libfuse and
125 Marisa Git entries, including license symlinks and build rules. To
reproduce either archive, use its pinned revision and recorded prefix
with the same `git -c tar.umask=0022 archive --format=tar` and
`gzip -n -9` command used for ethtool.

The staged APEX notices contain the full LGPL text used by libfuse.
The APEX and three partition notice indexes lack the libfuse license
summary and the Marisa dual-license notice. The supplemental notice
archive provides their verbatim texts and maps them to the corresponding
APK paths. Keep it with the two source archives and repeat the notice
and package readback on the signed production images.
[libfuse license summary](../notices/userspace/libfuse-LICENSE) ·
[libfuse LGPL text](../notices/userspace/libfuse-LGPL2.txt) ·
[Marisa terms](../notices/userspace/marisa-trie-COPYING.md)

## APEX source and license inventory for neutral r2

The [APEX source receipt](../manifests/neutral-r2-apex-sources.json) binds all
31 APEX and compressed APEX packages in the r2 filesystems to the signed
target-files members. For each package, the original build output matched
the unsigned target-files member byte for byte and selected one Soong
license metadata root.

Run the built `compliance_listshare` tool from the Android source root with
the receipt's `metadata_path` for one package. The receipt also records the
combined `compliance_dumpgraph -label_conditions` output hash and
`compliance_checkshare` result for all 31 roots. Soong's source-sharing
resolution returned 260 project paths, all with pins in the published
Lineage manifest. The dependency graph has direct source-sharing labels in
28 projects. The rest includes labels propagated through dependencies.
Some graph edges lead to host tools. Use the package payload and source
license terms when deciding what to distribute.

The VNDK v34 APEX contains 120 regular ARM shared libraries. Each matched
the pinned Android prebuilt snapshot byte for byte. The receipt maps them to
114 source module directories from the snapshot's own indexes. The current
Lineage manifest pins the VNDK prebuilt tree. The
[import history](#vndk-v34-import-history) identifies which earlier builds
introduced the library bytes in that tree.
[Original VNDK snapshot import](https://android.googlesource.com/platform/prebuilts/vndk/v34/+/912e0c51bc2557a8d4b396bad1b6e39fe4c0b358) ·
[AOSP snapshot generation](https://source.android.com/docs/core/architecture/vndk/snapshot-generate)

The tethering APEX's ARM Cronet library matched the source-built Soong
output byte for byte. The private source companion includes all 45,638
tracked files from the pinned Android Cronet checkout, including its
license and Soong build definitions. Every file or symlink matched its
Git object and mode. The library filename reports version 121.0.6103.2.
The checkout's older version label in `METADATA` does not identify the
shipped binary. The receipt pins the actual Git tree and library hash.

Complete corresponding-source delivery and redistribution review remain open.

### VNDK v34 import history

The [library-level receipt](../manifests/neutral-r2-vndk-history.json) matches
every r2 APEX library to its exact Git blob in Google's published VNDK
history. The comparison covers all eight commits through the current import,
including the initial empty tree. The build ID on the latest
commit applies to the snapshot as a whole. Most library bytes arrived earlier.

| Earliest import with the r2 bytes | ARM libraries | Identification |
| --- | ---: | --- |
| 10185551 | 115 | Includes the three libraries with explicit GPL-family metadata |
| 10357257 | 1 | `libui.so` |
| 10951026 | 4 | `libgui.so`, `libprocessgroup.so`, `libutils.so`, and `libziparchive.so` |

The generated ARM Blueprint assigns a named module license to 109 libraries.
`libexif.so`, `libnl.so` and `libxml2.so` have module-level rules that
include a GPL or LGPL identifier. The other 11 libraries use the snapshot's
combined default metadata. That combined list does not attribute each
individual license to a particular part of a library. The public raw CI
endpoints for all four historical builds, including the earlier 10085907
import, returned HTTP 404 for their manifests. The earliest published binary
import identifies the CI build to investigate. Rebuilding these binaries from
their precise original source revisions remains open.
[Google's build 10185551 import](https://android.googlesource.com/platform/prebuilts/vndk/v34/+/d9d6c32b19b2fc50fb952e8c44d8186a51f22a25) ·
[AOSP snapshot and source checks](https://source.android.com/docs/core/architecture/vndk/snapshot-generate#upload-vndk-snapshots)

The official Jarvis2 stock OTA contains `com.android.vndk.current.apex`.
All 120 library paths match the r2 APEX, including the library below
`lib/hw`. Only the ARM Clang UBSan runtime matches byte for byte. The other
119 libraries differ, so locally extracting this stock APEX cannot reproduce
the current r2 payload. ABI compatibility and installation behavior would
need separate evidence for any future replacement.

### Android Clang 17 UBSan runtime

The ARM32 UBSan shared library in both archived `148a63d` ROM archives
matches the library in stock and the Android toolchain prebuilt. The prebuilt
records Clang 17.0.2, build 10087095, and a 30-project build manifest. The
manifest pins Android's LLVM tree and the matching Android build scripts.
[Runtime and source receipts](../manifests/clang17-ubsan-source.json)

The 14,059-entry source companion carries the pinned compiler-rt, libc++,
libc++abi, libunwind, PSTL and Android toolchain build trees. It includes
the prebuilt's verbatim NOTICE, Android version record, source notes and
CI manifest. Each source subtree matched its published Git tree. The
libc++ test symlink resolves within the archive to the matching PSTL tests.
The privacy check traced its only address match to the exact public compiler-rt
test fixture. [Android LLVM source](https://android.googlesource.com/toolchain/llvm-project/+/d9f89f4d16663d5012e5c09495f3b30ece3d2362/compiler-rt/) ·
[Android toolchain build scripts](https://android.googlesource.com/toolchain/llvm_android/+/8443a75fcd5c80245b194f6510b98a11098fe7fe/)

For an equivalent export, use the recorded Git trees and the four prebuilt
metadata files. Use sorted member paths, Git file modes and link targets,
zero owners and timestamps, and PAX tar with gzip level 9 and an empty
gzip filename. Both normalized copies matched. A fresh build of the
runtime and readback from the final signed ROM remain pending.

### Source candidates for three VNDK libraries

The [source candidate receipt](../manifests/neutral-r2-vndk-source-candidates.json)
compares the exported headers from the 10185551 import with the ones retained
in r2. All 281 headers match public Android 14 source trees by Git blob.
For each project, the Android 14 release, GSI and `android-14.0.0_r1` commits
share the same full Git tree. The receipt pins those trees, the library
digests and their ARM ELF build IDs.

| Project | Matching exported headers | Android 14 source commit |
| --- | ---: | --- |
| `libexif` | 20 | `c6eff752051d8b32c0c68e6107452949caa9d744` |
| `libnl` | 195 | `7523b7d9f2c3977a400d162670a8c0bc8eaa94b0` |
| `libxml2` | 66 | `9ec1e3881001ba9ba6da59154553f33a71c5c248` |

The r2 library's exported `xmlParserVersion` variable matches the combined
version macros in the candidate `libxml2` header. In comparison, the later
r67 `libxml2` tree differs in 35 exported headers. All 195 `libnl` headers
also match r67, where the build rule adds `lib/route/addr.c`. The r2
`libnl` symbol table lacks `rtnl_addr_alloc`. This is additional evidence
for reviewing the older source candidate and illustrates why matching
headers alone cannot identify the build inputs.

Three private candidate source archives reproduced byte for byte. Every
one of their 4,739 Git entries matched the original blob and mode. To
recreate an archive, clone the pinned project and use its commit from
the receipt with `git archive --prefix=<project>-<short-commit>/ <commit> | gzip -n`.
Use the first 12 characters of the commit in the archive prefix.
The following replays match all three libraries outside their original GNU
build IDs. The exact CI manifests and broader distribution review remain open.
[Android VNDK snapshot source documentation](https://source.android.com/docs/core/architecture/vndk/snapshot-generate#snapshot-files)

### Reproducing the VNDK libexif library

The pinned `libexif` source archive reproduced every byte of the signed r2
VNDK ELF outside its 16-byte GNU build ID. This includes the code, read-only
data, relocation tables and embedded mini debug data. Two fresh extractions
produced identical rebuilt files. The exact historical CI manifest remains open.
[Rebuild and staging receipt](../manifests/neutral-r2-vndk-libexif-rebuild.json)

Use the r2 Android build tree and its ARMv7 system `libexif` Soong plan as
a starting point. Preserve the generated linker response file. Obtain the
compile command for `exif-byte-order.o`, the unstripped library link command
and the final strip command with Ninja's `-t commands -s`. Check the command
and response digests against the receipt. First replay them with the current
compiler as a control against the pinned system library. It reproduced that
complete system ELF.

For the VNDK replay, use the 12 C files listed in the checked response file
from the extracted source archive. Map its prefix to `external/libexif`
with `-ffile-prefix-map`. Redirect every object, dependency and library
output to a fresh build directory. Use Clang and LLD from `clang-r487747c`
and its Clang 17 runtime archives. Suppress warnings for newer warning
options the older compiler does not recognize. Keep the other linker
inputs from the reference plan, remove `crt_pad_segment.o` and add
`-Wl,-z,max-page-size=65536`. Remove the
`-mllvm -enable-shrink-wrap=false` compile pair and its linker counterpart.
Preserve the mini debug info when stripping. The rebuilt SHA-256 starts
`2c7794c3`. The separate masked digest in the receipt zeroes just the
validated GNU note descriptor for comparing the two files.
[Android 14 Soong compiler pin](https://android.googlesource.com/platform/build/soong/+/9387734632ba3bf381bd57a638ac1216108c59f4/cc/config/global.go)

The new 19-file private staging set includes the verified source archive
with its `COPYING` and `NOTICE` files. All prior payloads, including the
ROM, retained their original hashes.

### Reproducing the VNDK libnl and libxml2 libraries

The older source archives reproduce both stripped VNDK libraries outside
their 16-byte GNU build IDs. Each replay was repeated from a fresh
extraction and produced the same complete file. The retained Soong plan
also reproduced both current system libraries as controls.
[Rebuild and staging receipt](../manifests/neutral-r2-vndk-libnl-libxml2-rebuild.json)

Use Ninja's `-t commands -s` on every compilation target from the two
retained link response files, both unstripped link targets, and the two
final strip targets. Apply the same Clang 17, response-file, prefix-map,
shrink-wrap and link-layout changes as for [libexif](#reproducing-the-vndk-libexif-library).
Point the compiler's package-specific include paths at the extracted sources.
Preserve the original response-file link order for retained objects.

- **libnl** compiles the 36 C files from its original Android.bp.
  Remove the newer `lib/route/addr.c` entry and use the pinned Android 14
  Bionic `libc` include paths instead of the newer ones. The older headers
  affect two function sizes. [Pinned Bionic source](https://android.googlesource.com/platform/bionic/+/e4df46f213d8d363017dce7ded5d1f2159614425)
- **libxml2** compiles the 39 C files from its original Android.bp.
  Set `-DLIBXML_THREAD_ENABLED=1` and `-D__ANDROID_VNDK__`. The VNDK
  definition disables ICU in the historical header. Exclude the current
  system variant's `libandroidicu.so` from the link response file.

The 22-file private staging set includes both library source archives and
`bionic-e4df46f213d8-source.tar.gz`, with their original notice and license
files. The Bionic archive matched all 3,554 tracked Git blobs and modes,
including 12 NOTICE files. Use the extracted `bionic-e4df46f213d8/libc`
tree for the historical include paths. Replaying `libnl` from that archive
and a fresh extraction of the library sources matched all 167,184 bytes
outside the GNU build ID in both the earlier replay and the r2 binary.
The ROM and the other 18 previously staged payloads retain their hashes.

### Reproducing VNDK libpng and libjpeg-turbo

The archived ARM libraries match the original VNDK v34 CI import. All
19 exported libpng headers and 39 libjpeg-turbo headers match their pinned
Android 14 source trees. Both rebuilt ELFs match the archived ROM outside
the 16-byte GNU build ID descriptor. Two fresh source extractions produced
the same rebuilt files. [Source pins and readback](../manifests/148a63d-vndk-image-codec-sources.json)

Use the retained ARMv7 system Soong compile, link and strip plan. Replay its
current compiler and inputs first and compare the resulting system libraries
with the retained system files. For the VNDK replays, follow the
[libexif compiler and linker changes](#reproducing-the-vndk-libexif-library)
with the 19 libpng and 67 libjpeg-turbo units from their respective response
files. Keep the link inputs in their recorded order and map each extracted
source tree to its original relative path. For libpng, also point
`-Iexternal/zlib` at the pinned Android 14 zlib 1.2.13 headers. Using the
newer headers changed the version string, data and executable bytes.
[AOSP libpng source](https://android.googlesource.com/platform/external/libpng/+/eafc399bc0f7bce56744f7c57e26d93e34a39cd9),
[AOSP libjpeg-turbo source](https://android.googlesource.com/platform/external/libjpeg-turbo/+/534cdf8a569733b8de6306a58da35506221511c4),
[AOSP zlib source](https://android.googlesource.com/platform/external/zlib/+/c593f6b430ce6137abc4a056fc1483d60d0053a7)

The source companion preserves all 963 tracked files and modes across the
three projects, including the original license files. It is staged with
the 50-file private trial delivery. The complete historical CI manifest
and readback from the final release-signed build remain open.

### Reproducing VNDK zlib

The ARM `libz.so` in the signed `148a63d` VNDK APEX matches the Android
CI build 10185551 import. Using the zlib 1.2.13 sources from the image
codec companion, two replays reproduced all 69,684 bytes outside the
16-byte GNU build ID. The current compiler and source replay also matched
the retained system `libz.so` byte for byte.

Use the retained ARMv7 system `libz` compile, archive, link and strip plan.
Compile the 19 units in the `libz_static` response file with Clang
`r487747c`, using the pinned zlib source tree and its includes. Set the
vendor and VNDK defines, omit the newer `CHROMIUM_ZLIB_NO_CASTAGNOLI`
define and remove the modern shrink-wrap overrides. Keep the archived
object and link order, omit the newer padded CRT objects, and link with
a 64 KiB maximum page size. The replay verified all 127 compiler inputs
against their pinned source objects. The earlier source companion already
contains zlib's license and Android build definitions.
[Source pins and readback](../manifests/148a63d-vndk-zlib-rebuild.json)

The CI import identifies the build and branch. The complete original
CI source manifest and final production image readback remain open.

### VNDK modules using the snapshot default

The [module attribution receipt](../manifests/neutral-r2-vndk-default-license-sources.json)
maps all 11 default-rule libraries to their original module paths. The paths
agree in the Android build 10185551 import and the r2 snapshot. Each ARM ELF
also matches the exact signed r2 APEX filesystem inventory.

Ten of the libraries are versioned AIDL NDK modules. The Android 14 r1
candidates reproduce the latest frozen API hash in all ten directories using
the pinned AOSP hash script. The 119 generated C++ paths match the frozen
AIDL paths. All 119 C++ files and 357 exported headers have identical Git
blobs across both snapshot commits.
Six signed libraries also contain the expected interface hash string. The
four modules without an exported interface-hash method are checked through
the frozen source and snapshot file paths.
[AOSP Stable AIDL](https://source.android.com/docs/core/architecture/aidl/stable-aidl)

Nine frozen API directories also match the currently pinned ROM source.
The graphics common V4 directory differs in `BufferUsage.aidl` and its
hash list. The older AOSP source and both snapshot exports use
`VENDOR_MASK = -268435456`. The ROM's pinned source uses `4026531840`.
That difference identifies the older definition in r2's exported header.

Four AIDL declarations use the Android Apache 2.0 rule. The six hardware AIDL
declarations use the `hardware_interfaces_license` rule, which lists Apache
2.0 and NCSA in the project Blueprint. Both rules point to byte-identical
Apache 2.0 license text. Every one of the 11 paths links to that exact text
in the staged VNDK notice XML.

For `libstagefright_bufferqueue_helper.so`, all three exported headers match
the Android 14 r1 tree by Git blob and mode. Its two direct C++ source
candidates and the three headers carry Apache 2.0 headers. The candidate
Blueprint also references `libgui_bufferqueue_static` for the vendor
build. The r2 ELF defines BufferQueueProducer and GraphicBufferSource symbols
and has no shared dependency on `libgui.so`.

#### Rebuilding the ten Stable AIDL libraries

The ARM rebuild uses all 119 generated C++ files and 357 headers from the
original 10185551 snapshot. The ten frozen Android 14 interface hashes were
independently recomputed. All ten rebuilt ELFs match their archived copies
outside the 16-byte GNU build ID fields, including code, relocations and
mini debug data. A fresh extraction of the source companion reproduced
all ten outputs. [Rebuild, source and delivery evidence](../manifests/148a63d-vndk-aidl-rebuild.json)

Replay the retained ARMv7 Soong compile, link and strip commands. Five
retained response files also reproduce the current system libraries. For
the other five, take the object order and library flags from the Soong
link graph. Use Clang r487747c and the 64 KiB link layout described in the
[libexif replay](#reproducing-the-vndk-libexif-library). Use the snapshot
generated sources and include paths, the pinned Android 14 Binder NDK
headers, and `__ANDROID_VENDOR__` and `__ANDROID_VNDK__` defines. The vendor
variant supplies the original Binder transaction flags. Match the archived
dependency names and order, including the older graphics common V4
library. The compile commands contain two newer shrink-wrap overrides.
Remove both. Retaining one changed six ELFs.

The 641-file source companion includes the frozen AIDL schemas, generated
C++ and header inputs, original Binder headers, build declarations and
notices. Rebuilding the historical AIDL generator and checking the final
production-signed ROM remain open.

### Supplemental VNDK BufferQueue notice

The archived signed r2 and `148a63d` images carry the same VNDK APEX.
The extracted ARM `libstagefright_bufferqueue_helper.so` matches the
checked snapshot Git blob. Its symbol table includes BufferQueueProducer
and the LibGuiProperties frame-history accessor.

The declared static source path includes 19 GUI inputs, four input AIDL
schemas and the LibGuiProperties sysprop. The Binder thread-state dependency
exports a header and declares no source files in this revision. The review
matched 30 source and schema files to their Android 14 r1 Git blobs and
checked eight build definitions or notice files. The historical CI manifest
remains open. [Source and ELF record](../manifests/neutral-r2-vndk-bufferqueue-sources.json)

The older companion already contains the original framework notice text.
Its helper path is associated with the generic Apache license text. The
updated companion adds a named, verbatim BufferQueue notice and the source
record, and retains all five earlier members. [Notice packet receipt](../manifests/neutral-r2-vndk-bufferqueue-notice-packet.json)

The independent nine-patch build and the expected public-manifest archive
preserve all 31 unsigned APEX payload hashes. The VNDK APEX extracted from
their two different SystemExt images is byte-identical. Its ext4 payload
contains the same 120 ARM libraries recorded in the source inventory,
including BufferQueue. All seven supplemental packet members matched,
including the verbatim framework notice and the BufferQueue source record.
[APEX and notice readback](../manifests/148a63d-independent-apex-notice-readback.json)

The completed native `userdebug` build matches all 31 staged and installed
APEX hashes. Extracting its VNDK payload matched all 120 ARM libraries, and
all seven supplemental notice files matched their pins. Repeat the checks
on the production and signed images. The historical VNDK source revisions
remain open. [Native APEX and notice receipt](../manifests/148a63d-corrected-native-apex-notice-readback.json)

Source rules are available in the pinned Android trees.
[Media BufferQueue recipe](https://android.googlesource.com/platform/frameworks/av/+/402dbe885fd58af75e4c1d7e790fbf4bb22f29f9/media/module/bqhelper/Android.bp) ·
[Native GUI recipe](https://android.googlesource.com/platform/frameworks/native/+/bfcf75076e562945bae131a4929f29a90d0d2481/libs/gui/Android.bp) ·
[Original framework notice](https://android.googlesource.com/platform/frameworks/native/+/bfcf75076e562945bae131a4929f29a90d0d2481/NOTICE)

#### Rebuild the shipped BufferQueue libraries

The current Software Codec build reproduced its 25-object static GUI
archive and the complete signed-ROM shared library. The VNDK replay rebuilt
24 static units and three direct units. Its ELF matches the archived
VNDK library outside the 16-byte GNU build ID. Fresh inputs from the
653-file source companion reproduced both shared libraries outside their
build IDs. The companion carries the verified source and headers, generated
inputs and notices for both compile plans. [Rebuild and delivery evidence](../manifests/148a63d-bufferqueue-source-rebuild.json)

For the Software Codec variant, replay the retained ARMv7
`libstagefright_bufferqueue_helper_novndk` response and compiler commands
including CFI and integer sanitizers. For the archived VNDK variant,
use the recorded older GUI, Media and System Core sources with Clang
r487747c and the 64 KiB link layout. Compile as the vendor variant,
retain the minimal integer-overflow runtime, omit CFI and LTO, and
drop the newer `FrameRateUtils.cpp` object. Match the old shared
dependency order. Apply `-ftrap-function=abort` to `GraphicBufferSource.cpp`
only. The other compilation units retain their original trap lowering.

The production-signed ROM still needs its own readback.

#### Rebuild the notice companion

From the project checkout, point `previous` at the reviewed earlier
APEX notice archive. The two rehearsals used GNU tar 1.35 and gzip 1.13.

```sh
set -eu
previous=/path/to/jarvis2-r2-apex-notices.tar.gz
work=$(mktemp -d)
mkdir "$work/packet"
printf '%s  %s\n' 257dd3295a5254a3991b44e01992c24a49619c8f61b5105b92274d31659a3117 \
  "$previous" | sha256sum -c --strict -
tar -xzf "$previous" -C "$work/packet"
install -m 0644 notices/userspace/android14-bufferqueue-NOTICE \
  "$work/packet/vndk-v34/BUFFERQUEUE-NOTICE.txt"
install -m 0644 manifests/neutral-r2-vndk-bufferqueue-sources.json \
  "$work/packet/vndk-v34/bufferqueue-source.json"
LC_ALL=C tar --format=ustar --mtime=@0 --owner=0 --group=0 --numeric-owner \
  --mode=0644 -cf - -C "$work/packet" \
  apex/NOTICE.txt apex/NOTICE.xml vndk-v34/BUFFERQUEUE-NOTICE.txt \
  vndk-v34/NOTICE.txt vndk-v34/NOTICE.xml vndk-v34/bufferqueue-source.json \
  vndk-v34/notice-readback.json |
  gzip -n -9 > "$work/jarvis2-apex-vndk-notices.tar.gz"
printf '%s  %s\n' 29924be5e85c28e4cf85f0f2b93958edef5417bc65513165b27831ce993c0210 \
  "$work/jarvis2-apex-vndk-notices.tar.gz" | sha256sum -c --strict -
```

### APEX notice companion

The three installed partition notice archives contain 174 of the 229
distinct notice texts emitted by Soong for the 31 matched APEX roots. The
installed XML has no entry for 731 of the 734 paths in the generated APEX
index. In the VNDK subset, nine of 54 notice texts and the paths for all
120 ARM libraries lack exact matches in those partition archives.

The private r2 delivery adds `jarvis2-r2-apex-notices.tar.gz` with the
combined APEX notices and the VNDK notices as both text and XML. All five
archive entries matched their source hashes, and repeated packaging
produced identical bytes. The [notice receipt](../manifests/neutral-r2-apex-notices.json)
pins the archive and generated notices. Keep the companion alongside the
ROM ZIP. The installed partition notice files and ROM images retain their
original hashes.

To regenerate the combined documents, run the built AOSP
`out/host/linux-x86/bin/xmlnotice` and `textnotice` with
`-product Jarvis2 -title "Jarvis2 r2 APEX license notices"
-strip_prefix out/target/product/jarvis2/`. Pass the 31 hash-checked
`metadata_path` values from the APEX source receipt. For the VNDK-only
documents, use its single metadata path and title
`Jarvis2 VNDK v34 license notices`.

The notice companion fills the observed attribution gap in the staged
delivery. The [import history](#vndk-v34-import-history) records the
historical VNDK source manifest searches and their limits.
[Android CI artifact documentation](https://source.android.com/docs/setup/contribute/dashboard)
