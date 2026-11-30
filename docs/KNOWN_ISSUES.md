# Jarvis2 developer preview contents and validation

The privately staged candidate is `jarvis2.148a63dfe989`. It targets the
unlocked US 2026 onn 4K Pro Jarvis2, stock build 15640252. Android 14 userspace
is ARM32 on an ARM64 stock kernel. Installation, recovery, rollback and
distribution checks are pending.

The earlier r2 build retained stale build properties in `system_ext` and
`product`. The producing `148a63d` build verified the new identity in all three
userspace partitions. The corrected date and ProtoLog replay from the
independent build matched the expected unsigned `userdebug` archive byte for
byte. The full `user` build and signed hardware candidate remain open. The
earlier independent nine-patch build matched all 31 unsigned APEX packages
and all 120 VNDK libraries to the earlier source inventory. This page
supersedes the validation page embedded in the staged ZIP, which keeps its
historical packaging inputs.
[Current build and hashes](CURRENT_REPRODUCTION.md)

## Hardware validation matrix

| Target | Observed result | Qualification still needed |
| --- | --- | --- |
| Exact private `148a63d` ROM with locally assembled ARM32 LCARS | Host preflight reproduced all seven images and verified 13 AVB bindings. A guarded RAM Recovery run passed the live slot A layout, snapshot and both dry-run checks for this original candidate. | Hardware key acceptance, fresh setup, installed Recovery, and repeatable install and rollback. [Host preflight](CANDIDATE_INSTALLATION.md#reproduce-the-148a63d-host-preflight), [live dry runs](RESTORE_PLAN.md#live-read-only-preflight-of-the-original-148a63d-candidate) |
| Private `148a63d` Recovery shell trial | The refreshed 42-file delivery, including pinned GKI sources, verified. Offline reconstruction, saved slot A fit and seven file-backed restores passed. The RAM comparison images hold the daemon and authentication settings constant and change one SELinux permission. | Boot and compare the RAM probes. Verify installed Recovery and rollback on hardware. [Trial preflight](CANDIDATE_INSTALLATION.md#reproduce-the-private-recovery-shell-trial), [RAM comparison](../manifests/148a63d-ram-shell-comparison.json) |
| Earlier slot A engineering trials on the US unit | Owner verified Home, remote focus and Select. Enabling the accessibility service after clean setup restored the Bluetooth hold and widget double-press. | Repeat setup, remote pairing and shortcut activation on `148a63d`. [Activation gap](PERSISTENT_FEATURES.md#clean-install-remote-service-activation-gap) |
| Separate ARM64 RAM Recovery on the US unit with a directly connected SanDisk | Owner verified HDMI, physical-button navigation, reboot to Android and USB Linux desktop. An earlier no-drive run timed out with Recovery still active. | Installed LCARS USB Linux support, recovery-owned Bluetooth input and stock power-on USB boot. [Recovery audit](PERSISTENT_FEATURES.md#installed-recovery-audit) |
| Slot B, locked devices and other firmware variants | Saved slot B metadata lacked allocated logical foundation. The staged ROM targets the US firmware listed above. | No qualified fallback through slot B. Compatibility with a locked device, other stock builds, or Canadian `jarvis2_row` is unverified. [Test target](DEVICE.md#developer-preview-test-target) |

## Included in the candidate

| Area | Offline-verified content | Hardware work still required |
| --- | --- | --- |
| Remote and widgets | Jarvis2 Controls 1.1 includes the button editor, Settings shortcuts and the left widget panel. TV Settings includes the onn Back + Home pairing instructions and the native AirPods entry. | Enable **Jarvis2 Remote Settings** in Android Accessibility to use the shortcuts. Verify onboarding without ADB, reconnects and the Xbox layout on a clean install. |
| Bluetooth and audio | Bluetooth panel, AirPods removal pause and reinsertion resume, AACP fallback, output selection, HDMI plus Bluetooth routing, automatic delay estimates and manual per-device adjustment. Four stock-compatible audio policy libraries are present. | Recheck output selection, AirPods reconnects and the dual-output delay. Multi-headphone support and lossless HDMI passthrough are unverified. |
| TV interface and launcher | TV SystemUI, TV Settings controls overlay, TV feature declarations, a default lock-screen disable property, native remote keylayouts and the bundled LTvLauncher. | Verify the lock screen, notifications, default Home and launcher switching after setup. FLauncher and Bridge Console TV were optional development-device installs. |
| Smart Home | Provider setup and shortcuts in TV Settings. A separate development-device test recorded briefly from the built-in microphone. | Verify a real provider conversation and remote microphone capture. Matter commissioning, Thread routing and voice satellite operation remain open. |
| USB and ADB | Authenticated USB defaults and a source patch for explicit network-listener port handling. | Verify host/device switching, hub behavior and reconnects. Network ADB is opt-in. |
| Music and boot artwork | Music releases its media session on destruction. The neutral preview has the original four-dot animation with interruptible playback. | Test Android service teardown and measure boot timing on the packaged preview. |
| LCARS Recovery | ARM32 UI extension, source and notices. Local reconstruction preserves the stock Fastbootd and boot-control services and verifies the signed binding of the Recovery image. | Verify the installed UI, USB ADB, Fastbootd, return to Android and physical restoration. The five-option Linux menu was tested separately in RAM. |

## Development changes still outside this candidate

- The speaker-click investigation and temporary keep-awake workaround are
  recorded. A production suspend/wake fix is still open.
- The native Power and Assistant/Mic remaps need a framework fallback before
  enabling them by default. The shipped keylayouts retain native behavior.
- The RAM Recovery build has booted Linux from the SanDisk. Installed Recovery
  USB boot, Recovery Bluetooth input and standalone power-on USB boot remain open.
- The experimental TrueHD/DTS HAL changes still need redistribution and
  receiver-based validation. The signed preview includes the four audio
  policy libraries listed above.
- Google apps are a separate local composition. The vanilla ZIP ships without
  them and makes no Play certification or catalog guarantee. The branded boot
  animation remains in a private variant. Personal apps and settings require
  their own installation or setup.

The [patch and feature ledger](https://github.com/firejackson1/jarvis2-os/blob/main/docs/PERSISTENT_FEATURES.md)
links the source patch checks and image readback. Use the ZIP manifest and
release receipt to identify the exact build.

## Installation and recovery limits

The ZIP is a raw-image package for offline validation. The LCARS image must be
reconstructed locally from the matching stock OTA. The staged candidate's AVB
chain and saved fit passed. A file-backed rehearsal recovered all seven
original hashes after an interruption at each target write. The exact package
still needs key acceptance, install and restoration on physical hardware.
[Restore evidence](RESTORE_PLAN.md#interrupted-writes-on-all-seven-148a63d-targets)

The ROM has no LineageOS Updater client or sideload OTA payload. The earlier
r2 audit read the declared security patch levels as 2026-11-01 for Android
and 2026-06-01 for the stock foundation. That audit read build properties
and left individual security fixes unverified.

The staged `148a63d` build uses `userdebug`. Replaying the exact signed split
policy with stock vendor and ODM produced the same binary as the earlier r2
replay. The decoded policy has two permissive domains, `su` and `backuptool`.
The strict compiler reports 53 failed assertions. Runtime enforcement and
strict compatibility still need qualification.
[Signed security and SELinux receipt](../manifests/148a63d-static-security.json)

The separate `user` policy replay starts with 25 strict failures.
Narrowing the platform lockdown grant and the LineageOS filesystem-checker
grant cleared one each. The OEM animation mapping control cleared two more.
Removing the TV Settings ADB property-write grant had no effect in this
mixed policy. The combined replay still reports 21 failures, including 11
whose conflicting grants come entirely from retained stock vendor policy.
The two grant changes reproduced from source. These results apply to
offline controls, with a complete `user` ROM and runtime qualification pending.
[User policy control receipt](../manifests/148a63d-user-policy-controls.json)

A follow-up narrowed only the permissions implicated in the five platform-only
failures. The strict compiler cleared all five without adding failures. The
16 remaining cases involve stock grants, with five also involving platform
grants. The follow-up touches shell execution, storage labeling,
virtualization-device access and isolated app access to temporary APK files.
Those behaviors still need runtime qualification before a policy change ships.
[Platform grant control receipt](../manifests/148a63d-platform-policy-controls.json)

The stock comparison isolated the mixed-policy differences. `ppp`, `racoon`
and `mtp` lose stock core-domain membership. The new aconfig labels fall
inside the stock vendor-init grant targets, and the mixed mapping adds
`vendor_apex_metadata_file` to the stock vendor-config grant target. The
TV tuner HAL's stock network membership intersects the candidate TCP, UDP
and raw IP socket restrictions. A scratch run narrowed the three vendor-init
grants and cleared the four aconfig assertions. The other 12 assertions
still fail in that run, and the staged ROM retains its original policy.
[Stock grant attribution](../manifests/148a63d-stock-grant-attribution.json)

Restoring the stock vendor-config mapping clears the crosvm assertion
and removes 1,826 permission entries across 157 source domains.
A narrower scratch control keeps that mapping and removes only crosvm's
read, open, map and getattr permissions on vendor APEX metadata files.
Combined with the scratch aconfig control, it leaves 11 strict assertions.
The narrow control requires editing a scratch copy of stock policy.
Hardware and release-policy validation remain open.
[Crosvm policy receipt](../manifests/148a63d-crosvm-policy-control.json)

The combined offline controls now compile strictly with zero failed assertions
and zero permissive domains. The signed ROM contains the modern MTP app and
library. Its extracted system has no `pppd`, `racoon` or `mtpd` executable.
The last control removes 44 effective TCP, UDP and raw-IP self-socket permissions
from the stock tuner HAL domain. The retained vendor, ODM and OEM trees contain
no matching tuner implementation, init service, or VINTF declaration in that
scan. The policy replay still requires verification of device behavior, including
shell callers from vendor domains. The signed `userdebug` package is unchanged.
[Strict policy replay](../manifests/148a63d-strict-policy-replay.json)

Stock vendor init defines two services, `rkp_extract` and `threadCommand`,
that call scripts in `/system/bin`. Both scripts are present in the stock
system and absent from the staged candidate. The strict offline control
retains execution of the system shell for their declared `shell` domain
and execution of the vendor shell for `fulldump`. The older `f38` build
confirmed the interpreter labels and showed `fulldump` stopped. Service
startup under the strict policy and Thread hardware support remain
unverified.
[Stock shell caller evidence](../manifests/148a63d-stock-shell-caller-boundary.json)

The saved slot A layout fit all seven target and restore images. A saved slot B
view had no allocated logical foundation, so it cannot serve as a verified
fallback. Both slots share userdata and logical partition metadata. A read-only
live layout and snapshot check is required before qualifying a write plan.
Production-key upgrades from development-key builds are unsupported.

Report bugs in the [Jarvis2 project](https://github.com/firejackson1/jarvis2-os/issues)
with the build, firmware base, steps and redacted logs. This unofficial project
is independent of LineageOS and uses its own support channel.
