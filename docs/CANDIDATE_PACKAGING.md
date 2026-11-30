<!-- SPDX-License-Identifier: Apache-2.0 -->
# Offline vanilla candidate packaging

`tools/package-candidate.py` makes a deterministic developer-preview ZIP from
five independently reviewed vanilla images and a small explicit metadata set.
It can also carry the project-built LCARS Recovery plug-in and its exact
local image binding.
It never signs, rebuilds, flashes, selects slots, installs or runs payload code.
It has no private-key inputs or Google-containing packaging mode. Python3.11+
with its standard zlib support is required.

The older `1ac457e` candidate is held because of a privilege allowlist bug.
The current privately staged candidate is `148a63dfe989`. Its 22-member ZIP
contains five signed images and the LCARS plug-in. The host preflight derives
`vendor_boot` from the matching stock image and verifies that the signed
root binds it. The saved slot A check verified all seven target sizes and
restore files. See the [build and archive hashes](CURRENT_REPRODUCTION.md#recorded-output-hashes)
and the [exact host preflight](CANDIDATE_INSTALLATION.md#reproduce-the-148a63d-host-preflight).
Hardware installation, restore, and redistribution review remain open.

## Authenticate and stage inputs

Supply a reviewed proof JSON and its SHA256 obtained through a trusted channel.
A hash calculated from an otherwise untrusted proof does not authenticate it.
The proof must have literal `passed:true` and exactly these five `files` records:

```json
{
  "passed": true,
  "files": {
    "product.img": {"bytes": 541949952, "sha256": "<64 lowercase hex>"},
    "system.img": {"bytes": 483131392, "sha256": "<64 lowercase hex>"},
    "system_ext.img": {"bytes": 96161792, "sha256": "<64 lowercase hex>"},
    "vbmeta.img": {"bytes": 2097152, "sha256": "<64 lowercase hex>"},
    "vbmeta_system.img": {"bytes": 2097152, "sha256": "<64 lowercase hex>"}
  }
}
```

The sizes above describe the current layout, not a device measurement. The
packager checks actual sizes/hashes against the supplied proof; it does not
supply those checksums or independently repeat AVB/property/package audits.
Additional proof evidence fields are retained outside the ZIP and not treated as
certifications. Duplicate JSON keys, malformed records and an explicitly declared
Google-containing proof are rejected. The caller must independently establish
vanilla content, source identity, stock compatibility and intended metadata.
`google_payload_included:false` is that caller-audited vanilla prerequisite; it
is not a cryptographic package-content scan performed by this packager.

The image directory must contain exactly those five regular files. Create a
fresh separate metadata directory with only:

```text
LICENSE
README.txt
docs/BUILD.md
docs/KNOWN_ISSUES.md
docs/LAUNCHER_SOURCE_BUILD.md
docs/LICENSING.md
docs/RESTORE_PLAN.md
docs/SLOT_INSTALLATION.md
docs/USERSPACE_NOTICES.md
manifests/avb-stock-15640252-profile.json
manifests/avb-userspace-property-policy.json
manifests/launcher-source-bundle.json
manifests/lineage21-pinned.xml
manifests/userspace-notices.json
```

Use the exact reviewed source revision for these source files. The following
local staging example reads committed Git blobs and writes only to fresh external
staging. Replace all placeholders, including the tool checkout and full40-hex
product-source commit. Packaging tools may come from a later reviewed tools
revision; record that revision separately from the product source.

```sh
python3 - <<'PY'
import importlib.util, subprocess
from pathlib import Path
repo = Path('/path/to/source-repository')
tool = Path('/path/to/tool-checkout/tools/package-candidate.py')
revision = '<full-40-hex-product-source-commit>'
staging = Path('/outside/source/fresh-candidate-metadata')
spec = importlib.util.spec_from_file_location('packager', tool)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
staging.mkdir(mode=0o700)
for name in m.METADATA_NAMES:
    target = staging / name
    target.parent.mkdir(parents=True, exist_ok=True)
    data = m.candidate_readme(revision).encode() if name == 'README.txt' else subprocess.run(
        ['git', '-C', str(repo), 'show', revision + ':' + name],
        check=True, capture_output=True).stdout
    target.write_bytes(data)
PY
```

The README must exactly equal the tool's canonical preview text for the supplied
revision. It is included in the metadata whitelist and checked before any output
is created. The tool rejects unknown/missing input files, unexpected directories,
symlinks including ancestor paths, and metadata files larger than8MiB. No source
correspondence claim is inferred merely from the caller's revision string.

## Include locally assembled LCARS Recovery

For an independently audited LCARS image set, the proof still lists the five
ROM images in `files`. Its `recovery` object also pins the complete
`source_revision` of the Recovery recipe, `plugin_sha256`,
`stock_vendor_boot_sha256` and `vendor_boot_sha256`. The latter is the digest of
the complete 64 MiB file with the AVB hash footer. Independently verify the
selected `vbmeta.img` against that derived file and the other images before
creating the proof. Set `rehearsal_only:true` for a temporary-key rehearsal.

Stage the reviewed plug-in at `recovery/librecovery_ui_ext.so` in the metadata
directory. For the reviewed ARM32 build, pin `notices_sha256` in the same
proof object and place the archive at
`recovery/jarvis2-lcars-arm32-notices.tar.gz`. The packager and recipient
preflight check the notice archive and plug-in against the reviewed entry for
the exact Recovery source revision in
[the notice provenance manifest](../manifests/lcars-notice-provenance.json).
Generate the README with
`candidate_readme(revision, reviewed['recovery'], reviewed.get('rehearsal_only', False))`,
where `reviewed` is the parsed authenticated proof. The packager checks the
plug-in's hash and writes the exact Recovery inputs and output hash into the
manifest. Format 3 includes the notice archive. Format 2 covers earlier LCARS
packages that deliver notices separately. The recipient obtains the pinned
stock image separately and reconstructs `vendor_boot` with the source recipe
recorded in the README. The packager verifies members and pins. Parent AVB
verification is a separate step.

## Package and check

Keep output fresh, outside the repository/tool checkout and both input trees:

```sh
python3 tools/package-candidate.py \
  --images /outside/source/reviewed-five-images \
  --metadata /outside/source/fresh-candidate-metadata \
  --proof /outside/source/reviewed-image-proof.json \
  --proof-sha256 <trusted-proof-sha256> \
  --source-revision <full-40-hex-product-source-commit> \
  --output /outside/source/fresh-candidate-package
```

A successful output has the ZIP, its generated `manifest.json`, and a separate
`verification.json` receipt. The base ZIP has 20 entries. LCARS format 2 adds
the plug-in. LCARS format 3 adds the plug-in and the notice archive. The manifest
binds the proof pin and actual member hashes and sizes. Rehearsal archives use
the `offline-rehearsal.zip` suffix and
an explicit label in the README and manifest. Existing outputs are never overwritten.

ZIP entry names are sorted, timestamps fixed at2026-11-24T00:00:00, Unix modes
0644, compression DEFLATE level6 and writes streamed with ZIP64 support. All
members are streamed back and compared with the reviewed inputs, then inputs
and the proof are hashed again. Failed/partial output must not be promoted.
Repeated runs with identical inputs and Python/zlib tooling produce identical
ZIP bytes; the receipt records Python/zlib versions. Different zlib versions may
change compressed bytes, so preserve tool versions for exact archive reproduction.
Host tests verify two independent outputs and reject stale proofs before output.

The packager always leaves hardware readiness, OTA/installability, source
correspondence and release approval unverified/false. A successful receipt is a
packaging check, not a substitute for the independent image audits.

### Package the reviewed local Vendor reconstruction

Use all six verified [assembly outputs](AVB_IMAGE_ASSEMBLY.md#reproduce-the-vendor-policy-payload)
when the candidate includes the reviewed Vendor policy. Add the exact
`vendor.img` length and SHA-256 to the proof's `files` map alongside the five
standard images. Use LCARS with the reviewed notice companion and generate
`README.txt` with `candidate_readme(..., vendor_policy=True)`.

The packager verifies all six files, writes a format 4 manifest and puts the
five standard images in the ZIP. The manifest pins the required stock Vendor
and the locally rebuilt complete Vendor image. The prepared ZIP also carries
the existing Recovery plug-in and notices. The rehearsal class, source and AVB
root must be reviewed independently. [Recipient preflight](CANDIDATE_INSTALLATION.md#prepare-a-vendor-policy-archive-offline)

The patched LCARS format 4 rehearsal verified all 13 AVB partition bindings.
Substituting the previous Recovery or stock Vendor failed verification. An
operator source archive repeated byte for byte and passed all 117 included
tests. The extracted operator tools reproduced all eight image hashes and the
preflight receipt on Debian 12. The receipt records saved slot A fit and restore
checks, and the writer refused it because it uses a temporary root.
[Patched LCARS and Vendor evidence](../manifests/148a63d-patched-lcars-vendor-rehearsal.json)

To recreate that operator source archive, use the 39 paths and archive command
from the [operator companion recipe](#build-the-refreshed-operator-source-companion).
Set the revision to `1b66e20d97465c95c053f2b5426a791bd1224020` and the operator
name to `jarvis2-lcars-operator-tools-1b66e20`. Check the resulting hash
against the format 4 receipt above.

The [fresh format 4 recipient replay](../manifests/148a63d-format4-fresh-recipient.json)
fetched both pinned source revisions from the public Git repository and
regenerated the operator companion byte for byte. The private download set
contained the rehearsal ZIP, operator source, privacy receipt and two checksum
files. The shipped verifier accepted all five files and refused the set when
the privacy receipt was removed or changed. On Debian 12, the replay used
the already verified stock OTA inputs and reproduced all eight images and
both the preflight and AVB reports from the saved slot A layout. Physical
installation and the final signed release still need their own checks.

### Reproduce the staged neutral r2 ZIP

Start with the reviewed five signed images and the exact LCARS plug-in and
notice archive. Use the [original image-proof JSON](../manifests/neutral-r2-packaging-proof.json)
with the SHA-256 below. Preserve the file bytes, including spacing and the
trailing newline, because its digest appears inside the ROM ZIP.

Use the packager at `00d6300ed7a42d7153b6ca85e74b7766154fc8d0` and stage
the regular metadata from product commit
`cb9334ee26ccd80d9f5e5d9276905440b93eaeba`. Generate the canonical LCARS
README as above. For r2, replace just `docs/KNOWN_ISSUES.md` in the metadata
staging directory with the Git blob shown below. Set the five paths to your
repository, prepared inputs, and fresh output parent.

```bash
set -euo pipefail
repo=/path/to/jarvis2-os
tool_checkout=/path/to/packaging-tools-00d6300
images=/path/to/exact-signed-images
metadata=/path/to/prepared-lcars-metadata
output_parent=/path/to/output
git -C "$repo" show 152b5da6098ba6b3e34cf7800937282d4206211b:docs/KNOWN_ISSUES.md \
  > "$metadata/docs/KNOWN_ISSUES.md"
python3 "$tool_checkout/tools/package-candidate.py" \
  --images "$images" --metadata "$metadata" \
  --proof "$repo/manifests/neutral-r2-packaging-proof.json" \
  --proof-sha256 093ef19bf88c07c58676ff80017e1167b5fb3fdfe561546fabff5c98e5089528 \
  --source-revision cb9334ee26ccd80d9f5e5d9276905440b93eaeba \
  --output "$output_parent/r2-package"
printf '%s  %s\n' 8a306545618e42859c89b241f9dde7c65a3f186c7da3bd54a018f97f9677c5b9 \
  "$output_parent/r2-package/jarvis2-lineage-21-UNOFFICIAL-cb9334e-lcars-offline-candidate.zip" | sha256sum -c -
```

An independent run from the staged product and tooling source companions
with Python 3.13.5 and zlib 1.3.1 reproduced the full 22-member ZIP, manifest
and packaging receipt byte for byte. The archive's external filename has the
`-neutral-artwork-r2` suffix. The [reproduction record](../manifests/current-neutral-artwork.json)
pins the source companions and outputs. This rehearsal verifies packaging of
the signed image inputs. The clean ROM compile and hardware qualification are
tracked separately.

## Separate companion assets

The ROM ZIP does not include the launcher's corresponding source archive,
supplemental readable notice packet or public verification materials. Deliver
those separately with a reviewed release-asset receipt containing filenames,
bytes and SHA256. The launcher whitelist and source index included inside the ROM
ZIP identify their contents; they are not the companion archives themselves.

The following are verified **historical staged companion candidates**, not a
promise of public availability or approval for the replacement build. Revalidate
their correspondence to the final images and deliver them together with any
future developer preview; the ROM archive alone is incomplete delivery.

| Companion file | Bytes | SHA256 |
|---|---:|---|
| `LTvLauncher-2026.11.23-code8117-neutral-corresponding-sources.tar.gz` | 474377768 | `aa26fe3cc3395559730983c7248e3d2d5243847f18e46c730bd9e2e6776b2966` |
| `googletest-7f036c5563af7d0329f20e8bb42effb04629f0c0.tar.gz` | 869706 | `a888ce3e5b5f174415c3cf99c9364489fd386c3d4ed672a94c528a6cf6b160ed` |
| `supplemental-userspace-notices.tar.gz` | 904561 | `d59e01f2ca73a72e7eefeb23fb24a8f4f0fd03f2335b9eb7372f61d2e4d69878` |
| `jarvis2-release-v1-public-signing-materials.zip` | 183211 | `5909b7d5d9d64856d9558682088349a3d78a19a444f6875edefaa2547900f4c8` |

The consolidated private r2 delivery includes the GoogleTest source
supplement beside the main launcher source companion. It also retains the
recovery tools, native userspace and WebView source, APEX notices, Cronet
source, VNDK source and Bionic headers. [Launcher sources](LAUNCHER_SOURCE_BUILD.md)

The LCARS notice archive travels inside format 3 packages. Use the separately
reviewed notice companion with earlier format 2 packages. Two private builds
of `jarvis2-lcars-arm32-notices.tar.gz` produced 31,772 bytes
with SHA-256 `5028c4d642211bfe2e153f4854f34757f474107a28a13eab7c59509ef234de30`.
Use the plug-in and member hashes from the
[LCARS notice manifest](../manifests/lcars-notice-provenance.json).

Also record the new ROM ZIP receipt, product-source revision, packaging-tool
revision/hash, trusted image-proof pin, and any refreshed companion hashes.
Public verification keys are not private keys and do not establish hardware trust.
Private local GApps compositions remain separate; never relabel or feed them to
this vanilla packaging route. No Google redistribution permission is inferred.

## Verify the complete download set

Place every release asset, `release-asset-receipt.json` and `SHA256SUMS.txt`
in one fresh directory. Obtain the trusted receipt digest from the reviewed
release record, then run:

```sh
python3 tools/verify-release-assets.py /path/to/downloaded-assets \
  --receipt-sha256 <trusted-release-asset-receipt-sha256>
```

The verifier checks the exact set, sizes, and hashes. The checksum list must
cover each payload and the receipt. The JSON result can be compared with the
hosting service's asset records to catch an incomplete or stale draft upload.
The recipient verifier accepted all 23 files in the consolidated
private neutral r2 set, totaling 1,344,799,742 bytes. Its receipt SHA-256
is `313fb8e2cbba82784a767d492d5f72486a4b67116e1bda24332620d7c591bf6b`.
This set retains all 20 payloads from the prior full staging receipt and
adds the GoogleTest source supplement. An earlier control with the same
receipt and checksum list as its complete test set rejected a copy that
omitted only that archive.
[Consolidated delivery receipt](../manifests/current-neutral-artwork.json)

The r2 correspondence check also rehashed the 21 ROM payload members
and compared the staging receipt, ROM manifest, and coverage record.
The seven Git archive revision headers matched their expected source pins.
The staged launcher matches the APK recorded in the ROM's feature coverage.
The APEX source index references the staged Cronet archive, and the public
key export contains the exact key embedded in the ROM's root `vbmeta`.
A control rejected a valid source archive paired with a different revision
pin. For `148a63d` the staged set contains 33 payloads plus the checksum list
and receipt. The [current host preflight](CANDIDATE_INSTALLATION.md#reproduce-the-148a63d-host-preflight)
verifies all 35 files before deriving the seven candidate images. The set
includes the [native source supplements](USERSPACE_NOTICES.md#partition-license-graphs-and-native-source-for-148a63d),
the [BPF and Rust source archive](USERSPACE_NOTICES.md#bpf-libraries-and-rust-standard-library),
the [platform ANGLE source archive](USERSPACE_NOTICES.md#platform-angle-graphics-libraries),
the [audio policy source archive](USERSPACE_NOTICES.md#configurable-audio-policy-libraries),
the [rollback and boot-chain reports](RESTORE_PLAN.md#interrupted-writes-on-all-seven-148a63d-targets),
and the [signed security and SELinux receipt](../manifests/148a63d-static-security.json).

The private Recovery shell trial delivery adds five payloads to the original
148a63d set. All 33 original payloads retain their hashes. The 40-file set
contains the original ZIP, the trial ZIP, both operator bundles and the
trial's AVB and reconstruction receipts. Use the new operator bundle for the
trial. Verify its SHA-256 before extracting it.

- `jarvis2-lcars-operator-tools-0edfbd1.tar.gz` has SHA-256
  `12c7a12bc2ca06dc687d93b8e24f6338827c8869f7fcb43b1f3267ce1113369f`.
- `release-asset-receipt.json` has SHA-256
  `9f4b53c3eb14edcb64c393f726f7e0ea923266df2e48d72a61469d2cbe69fe47`.

Use that receipt pin with the extracted `tools/verify-release-assets.py`.
The [archived trial preflight](https://github.com/firejackson1/jarvis2-os/blob/84596285f53804476a9cf6cf757a09476cf9faa0/docs/CANDIDATE_INSTALLATION.md#reproduce-the-private-recovery-shell-trial)
applies to those exact 40 files.
[Trial delivery and rollback receipt](../manifests/148a63d-recovery-shell-trial-delivery.json)

The refreshed private delivery retains all 38 payloads from that set and
adds `jarvis2-lcars-operator-tools-9000664.tar.gz`, SHA-256
`73bfba2e8691feae50c02514587459feaa952ffa7af299de6b6132f0e3cd12d4`.
Verify all 41 files with receipt SHA-256
`2555036334f61f1603e18a52a19f384c729a67620654f1516682a7f4d9fc75e6`.
Use the [current trial preflight](CANDIDATE_INSTALLATION.md#reproduce-the-private-recovery-shell-trial)
to check the complete delivery and regenerate the same seven images. The
updated tools include the block-writability guard. Hardware installation
and rollback still need qualification.

### Private trial delivery with the verified kernel source companion

The 42-file delivery adds `gki-14657224-source.tar.gz` and retains the 39
previous payloads byte for byte. Verify the set with receipt SHA-256
`e97bd37971ef50926027d3a19300c0a30fca54c35c89c75cc0774531b6e0361c`.
Use the same `9000664` operator archive, ROM pin and host preflight as the
41-file set. Set the new receipt pin in the download check. The saved slot A
fit report reproduced exactly, including all seven restore hashes.
[Delivery receipt](../manifests/148a63d-gki-source-delivery.json)

The added archive contains the ten pinned GKI core and build-source projects
and verified kernel configuration. The pinned toolchain downloads are separate.
[Recreate the source companion](KERNEL_SOURCE_PROVENANCE.md#recreate-the-core-source-companion)

### Private trial delivery with APEX source and notices

The 47-file staging set retains the 40 payloads from the kernel-source
set and adds four reviewed source archives and the embedded APK notice
supplement. The two staged ROM ZIPs carry the exact System image used
for the library audit. Both the raw EROFS prefix and the complete image
with its AVB footer matched. The seven files in the saved offline trial
fit also rehashed to their recorded digests.
[Delivery receipt](../manifests/148a63d-native-apex-delivery.json)

Use receipt SHA-256
`fa9e2ce84f8dfb251ee2268421ee5d318c4f668199956903841c0dd6f495d2f4`
with the existing `9000664` operator's download verification command.
The four source archives and the notice supplement passed a member
review covering 417 entries and three pinned upstream example matches.
This is an offline staging set for the earlier trial.
[Archive privacy receipt](../manifests/148a63d-native-apex-companion-privacy.json)

The reviewed Marisa archive omits the upstream `vs2008/vs2008.suo`
IDE state file. Its fresh extraction reproduced all nine objects and
the pinned static archive. Use the source archive command with the
recorded prefix and add `-- . ':(exclude)vs2008/vs2008.suo'` after the
Marisa commit to reproduce this delivery variant.
[Source and notice recipes](USERSPACE_NOTICES.md#libfuse-and-marisa-inside-apex-apks)

### Build the refreshed operator source companion

The [operator source receipt](../manifests/148a63d-operator-source-replay.json)
pins the exact Git revision and 39 files for the refreshed companion. It
includes the interrupted-journal fix and the tools needed to reconstruct
Vendor during format 4 offline preflight. Use Bash, Python 3, Git and gzip
from the repository root.

```bash
set -euo pipefail
receipt=manifests/148a63d-operator-source-replay.json
revision=9524662cb529fe509cbd187c6bae7cfd6a1e774c
operator=jarvis2-lcars-operator-tools-9524662
work=$(mktemp -d)
mapfile -t source_paths < <(python3 - "$receipt" <<'PYTHON'
import json
from pathlib import Path
import sys

for path in json.loads(Path(sys.argv[1]).read_bytes())["operator_source_paths"]:
    print(path)
PYTHON
)
test "${#source_paths[@]}" -eq 39
git -c tar.umask=0022 archive --format=tar --prefix="$operator/" \
  "$revision" -- "${source_paths[@]}" | gzip -n > "$work/$operator.tar.gz"
printf '%s  %s\n' \
  db0207ef5042301be97a7ac52b9b8987b94d739e322aacaf3532771e2b0ae622 \
  "$work/$operator.tar.gz" | sha256sum -c --strict -
```

The private 41- and 42-file delivery receipts still identify their original
operator archive. Use the refreshed companion separately for the
[offline Vendor policy preflight](CANDIDATE_INSTALLATION.md#prepare-a-vendor-policy-archive-offline).
On Debian 12 it reproduced all eight prepared images, verified the saved
slot A fit and restore files, and refused to stage writer inputs for the
temporary-key rehearsal. Installed Recovery and live rollback remain
separate qualification steps.

### Build the operator companion with offline backup verification

Use the same 39 paths and archive command above with revision
`c2dcc10fa893108066ae8832f15647ed652ece43` and operator name
`jarvis2-lcars-operator-tools-c2dcc10`. Use the new archive hash for the
final checksum comparison.
[Updated operator receipt](../manifests/148a63d-operator-backup-replay.json)

The extracted bundle passed 110 host tests. In an isolated Debian 12 replay,
the offline backup command verified all eight saved slot A images and the
super prefix. It refused the same Vendor backup for slot B. The format 4
preflight recreated the same eight candidate images. The live writer
continues to require a separately qualified production input and hardware
session. The private delivery receipts still refer to their pinned original
operator archives.

### Recreate the historical trial operator source archive

Use a Git checkout with access to the pinned source commit and this
[delivery evidence](../manifests/148a63d-writability-delivery.json).
Run from the repository root with Bash, Python 3 and gzip.

```bash
set -euo pipefail
receipt=manifests/148a63d-writability-delivery.json
revision=9000664d98dcfc80451a63bc1ac7d908af7cd5c0
operator=jarvis2-lcars-operator-tools-9000664
work=$(mktemp -d)
mapfile -t source_paths < <(python3 - "$receipt" <<'PY'
import json
from pathlib import Path
import sys

for path in json.loads(Path(sys.argv[1]).read_bytes())["operator_source_paths"]:
    print(path)
PY
)
test "${#source_paths[@]}" -eq 28
git -c tar.umask=0022 archive --format=tar --prefix="$operator/" \
  "$revision" -- "${source_paths[@]}" | gzip -n > "$work/$operator.tar.gz"
printf '%s  %s\n' \
  73bfba2e8691feae50c02514587459feaa952ffa7af299de6b6132f0e3cd12d4 \
  "$work/$operator.tar.gz" | sha256sum -c --strict -
```

Keep license review, signature trust and device qualification as separate
release checks.

The earlier branded staging set contains eight payloads plus the receipt and
checksum list. Full readback matched all 1,059,914,133 bytes. The receipt
SHA-256 is `32ae470f944d2b7fc41053acc18846fdb06729d6560bc72a3f4125bc3001d117`.
It identifies the exact vanilla LCARS ZIP, product and tooling source archives,
launcher source and APK, supplemental notices, public signing materials and
the pinned local boot animation. Artwork rights, hardware tests, and hosted
download verification for this exact set remain open.

A [separate neutral artwork candidate](../manifests/current-neutral-artwork.json)
has its own private ten-file delivery set. It includes the original artwork
generator source and the same open-source launcher, notices, and public keys.
It replaces the custom animation in the ROM and omits its standalone archive.
The product image and root `vbmeta` have distinct hashes. The other three
delivery images and locally reconstructed LCARS Recovery match the branded
candidate exactly. The offline checks do not establish device acceptance.

The refreshed neutral staging set adds the LCARS operator tools source archive
from `c24806ba89a351e052c92f75fe7b9eb68c523918`. An extracted copy of this
archive reproduced the two writer proof files and passed its host tests. All
eleven delivery files matched the refreshed receipt. Its SHA-256 is
`a9969aeb354d7316b31f6dba53859ea292e745f5520c5600bc587999a648d0ad`.

The current **neutral r2** staging set includes the corrected Known Issues page,
the [patch and image coverage inventory](../manifests/neutral-r2-release-coverage.json)
and `jarvis2-lcars-recovery-708e088-source.tar.gz`. The r2 archive changes only
the Known Issues payload and its manifest entry. All five images, the LCARS
plug-in and notices match the previous neutral archive. New verification also
reconstructed the same seven install inputs from the stock OTA and validated
all 13 AVB bindings and the saved slot A fit.

Use the r2 ZIP and preflight hashes from the
[neutral receipt](../manifests/current-neutral-artwork.json). The earlier ZIP
and its archive-bound writer proofs identify the earlier archive hash. The
r2 download set has 13 files including its private receipt and checksum list.
The trusted receipt SHA-256 is
`32fb9a2d94c4de28c733c2d992de49830542e38efee1b40b478bc34d04385c3c`.

The latest private neutral r2 delivery also includes the
[Linux x86-64 layout-reader companion](CANDIDATE_INSTALLATION.md#native-layout-reader-for-linux-x86-64).
It packages the native executable, 11 shared libraries, Soong notices and
exact source pins. Use the 14-file delivery receipt with SHA-256
`74e8ad9c14543d12c6853a8871a09bb022a0ed67ae20294f6e91ace307195f6f`.
The ROM ZIP still has the same r2 hash.

The refreshed 14-file set supplies
`jarvis2-lcars-operator-tools-19b7c97.tar.gz` as the source companion for
inspection, preflight and writer review. The extracted source reproduced the
[read-only Recovery inspection](CANDIDATE_INSTALLATION.md#inspect-an-existing-recovery-session)
against the saved layout fixture and independently generated the same offline
r2 writer inputs. The exact staging receipt SHA-256 is
`a8b108b549a9094bb1030b38e2e45496453fc42ea952e79f50f9aaffd04625c3`.

The latest 14-file set supplies `jarvis2-lcars-operator-tools-98de404.tar.gz`.
It adds the [read-only backup command](CANDIDATE_INSTALLATION.md#back-up-an-existing-qualified-recovery-session)
alongside inspection, offline verification and writer tools. The saved-layout
rehearsal matched the seven historical rollback images byte for byte and
passed the r2 preflight. The updated staging receipt SHA-256 is
`1fc678e64b9f7b58fa144075850b9179f19881788da285375e875e2a1a897e31`.

The private r2 set now contains 15 files, including
`jarvis2-r2-native-userspace-source.tar.gz`. The archive carries the exact
[18 selected native source trees and the two WebView inputs](USERSPACE_NOTICES.md#selected-native-source-materials-for-neutral-r2).
All 24 archive members passed readback. The ROM ZIP and earlier source
companions retain their hashes. The staging receipt SHA-256 is
`7f59bc13693175b309b440bd39723f500fbb4630fc6731efec0d410c59b16560`.

The private 17-file set adds the [APEX source inventory](USERSPACE_NOTICES.md#apex-source-and-license-inventory-for-neutral-r2)
and the exact pinned Cronet source archive. The inventory connects all 31 r2
packages to their build metadata. The existing ROM ZIP and source companions
retain their hashes. Complete corresponding-source review and hardware
qualification remain open. The staging receipt SHA-256 is
`ba116e1d4230ff3ca2322270ec4f35c7348e817ed60189f2d1b60fb8c4d1c5ca`.

The 18-file private set also includes
`jarvis2-r2-apex-notices.tar.gz` with the
[APEX and VNDK notices](USERSPACE_NOTICES.md#apex-notice-companion).
The archive and all earlier assets passed readback. The private receipt
SHA-256 is `c5433b7970ba4296fba95246cc1db88724acd0cda8215a4d8a4a042a53f0f7a0`.

The 19-file private staging set adds
`libexif-c6eff752051d-source.tar.gz`. Its source reproduced the packaged
VNDK binary outside the original GNU build ID. All 1,332,927,819 bytes in
the revised set passed full readback. The receipt SHA-256 is
`2156ec7bbd474c0842dfb8f96505bef4553a6eb9ef2b3cfe8001dd49ca951bc2`.
[Rebuild and staging evidence](USERSPACE_NOTICES.md#reproducing-the-vndk-libexif-library)

The 21-file private staging set adds `libnl-7523b7d9f2c3-source.tar.gz`
and `libxml2-9ec1e3881001-source.tar.gz`. Both source archives reproduce
their VNDK libraries outside the original build IDs. All 1,337,793,537 bytes
passed full readback. The new receipt SHA-256 is
`cc4b7aaba041c4b4f457af47c387513c72243edd65ec189300de4b48553d564b`.
[Rebuild and staging evidence](USERSPACE_NOTICES.md#reproducing-the-vndk-libnl-and-libxml2-libraries)

The 22-file private staging set adds the pinned
`bionic-e4df46f213d8-source.tar.gz` used by the `libnl` replay. All
1,343,929,128 bytes passed full readback. The receipt SHA-256 is
`8b5729ad8d2a1d56f9578fde8c5490d5b7acc0d751ec1f9fa4ad339328dfcfec`.
