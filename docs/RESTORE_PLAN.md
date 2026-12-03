# Restore evidence and remaining tests

Updated 2026-11-25. No installer or flash command is authorized by this document.
Do not change slot B, slot selection, userdata, bootloader or environment.

## Verified current development baseline

A read-only capture of the running slot A completed for sixteen partitions:
boot, vendor_boot, init_boot, dtbo, vbmeta, vbmeta_system, oem, odm_ext,
system, system_ext, product, vendor, odm, system_dlkm, vendor_dlkm, odm_dlkm.
Each file matched the block device's size and SHA-256 before and after capture.
The active slot was A at the start and end. No userdata was captured and no
partitions were written. The private raw backups and their hashes are not public
release material, and must not be confused with a stock OTA or a new candidate.

Offline verification of that captured baseline passed all signatures and leaf
hash/hashtree descriptors reachable from vbmeta through boot, oem and
vbmeta_system. Child embedded public keys were separately compared against their
parent chain descriptors. This additional check matters: the pinned avbtool's
`--follow_chain_partitions` path verifies child signatures but does not itself
compare child embedded keys against the parent's key bytes.

These results show the captured development chain is internally consistent.
They do not establish hardware root-of-trust acceptance for a new key, the
correctness of a new candidate, or the ability to restore through a failed boot.
The captured root key is existing development trust, not a production release key.

## Required before an installation request

Check the inactive slot's logical partitions before relying on it for rollback.
From an authorized Android shell, `lpdump --slot=0` and `lpdump --slot=1` read
the two metadata copies. Inspect the extents for each required partition in
both reports. A partition name with an empty `Extents:` section has no blocks
allocated. A group maximum describes capacity and says nothing about whether
an Android image occupies it. If the inactive system partitions are empty,
switching slots cannot restore Android. Verify the independent restore path
before proceeding.

1. Complete the new images and inspect their extracted contents, metadata and
   size against the intended device's actual slot-A layout.
2. Build and verify an explicit complete candidate AVB chain, including unchanged
   boot/recovery/OEM references and every changed leaf. Preserve relevant rollback
   indices/locations and flags; never disable verification merely to pass a check.
3. List the exact intended slot-A writes and their dependency/commit order. An
   interrupted multi-partition update can leave inconsistent descriptors even
   when every file was individually valid before the write.
4. Verify current recovery entry, USB ADB, bootloader fastboot and fastbootd on the
   exact connected computer/cable. Intermittent detection remains a real limit;
   having backup files alone does not provide a working transport.
5. Preserve recovery/boot and an independent route back to the flashing interface.
   Do not promise that leaving vendor_boot unchanged alone proves recovery remains
   reachable after an AVB failure before recovery starts.
6. Obtain authorization for the concrete candidate installation/hardware test,
   then test clean boot and rollback. Shared userdata means preserving slot-B
   partitions does not by itself prove stock slot B can still use the same data.

The known baseline capture is complete. Candidate verification, interruption
recovery and actual restoration remain open release gates.

Use the [read-only Recovery capture tool](CANDIDATE_INSTALLATION.md#back-up-an-existing-qualified-recovery-session)
to reproduce the seven-image backup in a qualified session. It rechecks the
session and reads the logical extents directly from super, leaving mappings
and partition contents untouched. A fresh device capture and a reachable
restore transport are separate requirements.

## Exact stock-based candidate checkpoint — 2026-11-24

The offline `1ac457e` candidate uses stock `init_boot` and `vendor_boot` references,
not the custom development bootstrap captured on the owner's slot A. Matching
its verified chain on that development device therefore requires seven target
partition changes: `system_a`, `system_ext_a`, `product_a`, `init_boot_a`,
`vendor_boot_a`, `vbmeta_system_a` and `vbmeta_a`. This is a dependency inventory,
not an executable write order or permission to install. The five-image offline
archive deliberately excludes stock firmware; users must obtain the exact pinned
stock foundation separately.

All sixteen saved development restore files have been independently rehashed
again; all seven proposed candidate partition lengths match the saved lengths.
These checks do not establish current device freshness or a working restore
transport. The stock bootstrap would replace slot A's custom recovery. Slot B
has not been established as a complete bootable fallback.

There is no atomic commit across these seven partitions. Writing parent AVB
metadata last reduces one inconsistent intermediate state, but does not make
power loss safe: old metadata can reject newly written leaves, and recovery can
fail before its USB interface is available. A full raw backup cannot fix that
without an independently reachable flashing interface. Do not turn this inventory
into a script until the live transport, snapshot state and interrupted-update
recovery path have been verified.

The package/APEX signing identity also changes from development keys. Existing
userdata compatibility is unproven; any clean-data test needs a separately
approved data plan because both slots share userdata. No wipe, slot switch,
resize, snapshot cancellation or shared metadata modification follows from
successful offline checks.

## LCARS archive and historical rollback fit

The local LCARS preflight produced all seven image inputs from the temporary-key
rehearsal archive and the pinned stock image set. The prepared image sizes and
the planned slot-A extents matched both saved LP views. The seven previous
restore files matched their full recorded physical and logical hashes. That
saved capture had no complete allocated slot-B foundation. A new device trial
still requires a fresh capture, an independently reachable restore transport,
and approval for the actual candidate. [Host preflight](CANDIDATE_INSTALLATION.md#prepare-a-verified-lcars-zip-locally)

The portable preflight can repeat the saved fit check with a pinned native
`lpdump`, the captured super prefix and the original seven restore files. It
records the exact input hashes and fails if any target overlaps the captured
metadata prefix or if the untouched stock foundation differs.
[Saved layout and restore-file check](CANDIDATE_INSTALLATION.md#check-a-saved-layout-and-restore-files)

## Live read-only preflight of the original 148a63d candidate

On November 29, the working US Jarvis2 booted the guarded Recovery image into
RAM from unlocked stock Fastboot. USB ADB reached the root Recovery shell on
slot A. The eMMC was read-only, metadata was mounted read-only without
replay, and the writer's check for persisted snapshots passed. Both native
partition layout views agreed. The original candidate's install dry run and
its rollback dry run classified all seven slot A targets as the saved state.
The journal contained just its header. The 20 captured physical partition
hashes and the 4 MiB super metadata prefix matched the postcheck. The box
then returned to Android on slot A.

A later review rehashed all seven original candidate images and all seven
saved restore files. The newer private signed Recovery shell trial changes
`vendor_boot.img` and `vbmeta.img` and uses a later writer revision. That
combination still needs its own live preflight. Actual restoration after a
write or failed boot requires a separate hardware test.
[Redacted live preflight receipt](../manifests/148a63d-guarded-ram-live-dryrun.json)

## Stock rollback input rehearsal

The [Google-hosted full OTA](STOCK_FOUNDATION.md) can reproduce the stock
rollback inputs without a private capture. In addition to the reference files
and normalized templates in that guide, extract `system`, `system_ext`, and
`product` with full payload verification. The seven-image stock set consists
of those three images, `init_boot`, `vendor_boot`, `vbmeta_system`, and
`vbmeta`. Keep all other reference images for the AVB audit.

The exact extracted stock set passed all 13 AVB bindings and fit the seven
target sizes in the historical slot-A capture. The stock `vendor_boot`
contains stock Recovery. To return to a prior custom installation, retain
and verify the backup made from that specific device before writing. A live
capture, a working restore transport, and an authorized physical restore test
are still required.

### Archived slot B stock restore inputs

Nine archived B physical images match the device capture by size and SHA-256.
The stock OTA chain needs the separately saved stock `init_boot_b` and
`vendor_boot_b` images, whose digests match the verified OTA. Substituting
either original backed-up image in the stock chain failed verification.

In the older NAS `super` image, native `lpdump` agreed with the archived
extent list for all eight B logical partitions. Files read directly from
those extents match the full stock OTA images, and the complete stock B
set verified all 13 AVB bindings. The older metadata also describes
copy-on-write snapshot partitions. Whole-`super` restoration, provisioning
the currently empty B layout and booting the result remain unqualified.
[Slot B backup verification](../manifests/148a63d-slot-b-stock-foundation.json)

The stock System, System Ext and Product images each exceed their compact
Lineage B budgets even after trimming AVB padding. Preserving every captured
extent leaves 908,410,880 bytes, while the stock set needs at least
1,219,129,344 bytes. The [metadata rehearsal](SLOT_INSTALLATION.md#interrupted-compact-b-metadata-rehearsal)
restores the original empty B layout. Restoring a bootable stock B requires
a separate layout and rollback procedure.
[Stock size limits](../manifests/148a63d-slot-b-stock-compact-limit.json)

## Exact neutral candidate rollback rehearsal

The [neutral candidate](../manifests/current-neutral-artwork.json) was tested
with the installer, native `lpdump`, the 4 MiB saved `super` metadata prefix,
and all seven historical restore files. The model used real content for the
target images and the saved logical extents. It supplied simulated physical
geometry, Recovery transport, and private protected partition bytes.

The dry run matched all seven captured targets and issued zero writes. The
model then stopped halfway through a `product_a` write. The actual installer
journal recorded a pending write, and the installer refused rollback while a
writer was still active. After the model reported the writer had stopped, the
installer restored the old files without completing the interrupted install.
A separate complete install and restore also passed full hash readback.

The saved `super` metadata prefix, 16 protected physical files and five
untargeted logical extents matched across the rehearsal. The recorded layout
had no allocated slot-B logical extents. A separate AVB audit reconstructed
all 13 bindings using the seven saved restore files and nine unchanged stock
references. These tests cover file-backed write boundaries and old-image
consistency. Physical recovery entry, USB availability after interruption,
eMMC power loss and an actual restore remain open.

### Interrupted writes on all seven r2 targets

The [r2 matrix receipt](../manifests/neutral-r2-rollback-matrix.json) covers the
exact staged operator installer, the updated r2 ZIP and the same saved slot-A
layout and restore files. After a dry run with zero persistent requests, the
fixture simulated a disconnect at a different target on each run. All three
userspace partitions, `init_boot_a`, `vendor_boot_a`, `vbmeta_system_a`, and
`vbmeta_a` were interrupted once. The chosen prefix in every case produced
a hash distinct from both complete images. The child verified-boot image
needed a 512-byte-aligned cut to create that mixed state.

The writer's journal showed completed earlier targets and a pending write for
the interrupted target. Later targets retained their original hashes. Each
restore attempt refused while a simulated `dd` was active, then restored all
seven original hashes directly after quiescence. All 56 modeled write requests
stayed within the target A ranges. The saved metadata prefix, 16 protected
physical fixtures and five untouched logical extents stayed byte-identical.
Re-entry to Recovery after an actual power loss, live USB availability and
physical restoration remain separate hardware gates.

### Interrupted writes on all seven 148a63d targets

The [148a63d matrix receipt](../manifests/148a63d-rollback-matrix.json) repeats
the seven-case rehearsal with the currently staged ROM and its shipped
operator installer. The preparer verified the AVB chain, matched all seven
image hashes from the stock-OTA preflight, and checked the saved layout with
native `lpdump`. The harness used the saved geometry and restore images,
regular host files for every write, and a simulated Recovery transport.

The dry run issued zero persistent requests. Each interruption produced a
partially written image, refused restoration while the simulated writer was
active, and recovered all seven original target hashes after it stopped.
Across 56 simulated write requests, the saved metadata prefix, 16 protected
physical fixtures and five untouched logical extents stayed byte-identical.
The child and root metadata tests used 3,072-byte and 8,192-byte write cuts
respectively. All seven journal hashes were independently rechecked.

This verifies restoration through the modeled transport. Recovery re-entry,
USB enumeration and restoration after a physical interruption still require
an authorized hardware test.

### Fresh capture through both dry runs

The [capture-to-dry-run receipt](../manifests/148a63d-capture-to-dryrun.json)
covers the signed `148a63d` trial and its packaged operator tools. The
capture tool read about 2.36 GiB through a simulated Recovery transport
backed by regular host files. It produced a fresh 1 MiB `super` prefix and
seven restore files with the same hashes as the backing fixture.

Native `lpdump` confirmed that the metadata views agreed. Preparation
verified the seven candidate sizes, seven restore images and nine untouched
stock references. The writer classified all seven targets as old in both the
install and resumed restore dry runs. It created eight read-only mappings in
the model and recorded one journal header. No partition writes were
requested. A fresh device preflight and physical restoration remain open.

### Eight-image rehearsal with both slots populated

Native Android tools created a file-backed layout with all eight logical
partitions allocated in each slot. Slot A used the authenticated archived
contents and slot B used deterministic test data. Recovery capture
recorded all 16 logical hashes and saved the eight slot A restore images.

Both native views agreed. The Vendor preflight verified the slot A fit
and refused requests that targeted slot B or omitted its Vendor hash.
Each of the eight simulated partial writes was restored from the saved
image. All eight slot B logical regions, untouched physical partitions,
other stock logical regions and the metadata prefix retained their hashes
through every test. The rehearsal used regular host files. A physical
install and recovery re-entry remain separate checks. [Populated slot B rehearsal](../manifests/148a63d-populated-slot-b-rehearsal.json)

### Slot A Vendor writer tests

The production writer was exercised against file-backed devices with six
candidate images and the two separately pinned bootstrap images. The tests
covered a dry run with zero writes, a successful install and restore, and
a partial Vendor write followed by restore. All fixture devices matched
their original bytes after restore. The tests also refused a mounted Vendor
alias, an eight-image plan aimed at slot B, and mismatched preflight review
pins. Hardware install and recovery re-entry for this route remain pending.

### Exact patched Recovery and Vendor rollback rehearsal

The [format 4 rollback receipt](../manifests/148a63d-format4-exact-rollback.json)
binds the archived slot A layout and restore files to the exact temporary-key
package with patched LCARS and reconstructed Vendor. The current installer
used the saved native layout and a simulated Recovery transport. Every
partition write went to a regular host file.

The dry run requested zero writes. A complete install and restore matched
all eight candidate and original hashes. Eight additional runs interrupted
a different target each time, including Vendor and both verified-boot
images. Each cut produced a hash distinct from both complete images. The
writer refused to restore while a simulated `dd` was active, then restored
all eight original hashes once it stopped.

Across 88 modeled write requests, the metadata prefix, 16 protected physical
fixtures and four untouched logical regions retained their hashes. The
archived layout has no allocated slot B logical extents. The production
staging tool rejected the temporary-key package, and the simulated writer
used a separate model identity and review. Live USB, recovery re-entry
after power loss and physical rollback remain open.

### Archived bootloader transport evidence

On the unlocked slot A development unit, installed Recovery enumerated over
USB ADB. A reboot request sent through ADB reached stock bootloader Fastboot.
The host reported `product: jarvis2`, `current-slot: a`, `unlocked: yes` and
`is-userspace: no`. A separate archived run reached Fastbootd and reported
`is-userspace: yes`. The two modes have different recovery prerequisites.
The external flasher's detected, unlocked and cable checks establish
USB communication only.

Bootloader Fastboot loaded the exact [guarded RAM image](CANDIDATE_INSTALLATION.md#obtain-the-exact-r2-recovery-helper),
SHA-256 `b5b15daaa93b43e6f5102349ca9099e7b622b99a100cde82825f93a90c24892b`.
The guarded environment reported slot A and mounted metadata read-only.
The recorded installer and restore dry runs classified all seven A targets
as old and verified the protected physical hashes and super prefix. The
device returned to the prior Android build on A.

The observed handoff started with working Recovery. A direct entry to
bootloader Fastboot when both Android and Recovery fail is still unverified.
The guarded RAM image keeps eMMC read-only, so a writable restore transport
and physical interruption remain separate device tests.
[Transport and writability evidence](../manifests/148a63d-transport-writability.json)

### Verified boot between writes

The offline audit of `148a63d` verified all 128 combinations of whole
candidate and saved images. Only the two complete sets passed all 13 leaf
checks, four metadata signatures and parent key bindings. All 126 mixed
combinations failed, matching the earlier r2 audit. Changing the order of
the seven writes cannot preserve a fully valid chain between writes. The
child and root metadata keys differ between the two endpoints.

The staged installer uses the same target order in both directions. The
failures below matched when installing `148a63d` and restoring the saved set.

| Last completed write | Leaf checks that fail | Parent key check |
| --- | --- | --- |
| None | None | Pass |
| `system_a` | `system` | Pass |
| `system_ext_a` | `system`, `system_ext` | Pass |
| `product_a` | `system`, `system_ext`, `product` | Pass |
| `init_boot_a` | Previous three plus `init_boot` | Pass |
| `vendor_boot_a` | Previous four plus `vendor_boot` | Pass |
| `vbmeta_system_a` | `init_boot`, `product`, `vendor_boot` | `vbmeta` rejects the child key |
| `vbmeta_a` | None | Pass |

At the `vendor_boot_a` step, the root's Recovery image hash disagrees with
the newly written bytes in either direction. The offline audit leaves open
whether this unlocked bootloader can still reach Recovery or Fastboot
after a completed or torn write. Verify an independent recovery transport
before installing.
[148a63d receipt](../manifests/148a63d-avb-intermediate-states.json)
· [Earlier r2 receipt](../manifests/neutral-r2-avb-intermediate-states.json)
