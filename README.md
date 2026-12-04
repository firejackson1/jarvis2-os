# Jarvis2 OS — unofficial development sources

An **unofficial LineageOS 21 / Android 14** TV build for the 2026 onn 4K Pro
(`jarvis2`). This project is independent of LineageOS, onn, Google and Amlogic.

## Can I install it?

**Jarvis2 OS 1.0.0 is available as a vanilla incremental OTA for Beta 4 (OTA16).** Use the TV Updater with beta updates turned off. Devices already running Beta 5 have the identical signed build. For a first install from stock or a GApps installation, a compatible full installer is still needed. [Stable release and download](https://github.com/firejackson1/jarvis2-os/releases/tag/v1.0.0) · [Device verification](https://github.com/firejackson1/jarvis2-os-beta/blob/main/verification/v1.0.0-beta.5.md)

## Latest device test (3 December 2026)

| Build or mode | Result on the development box |
| --- | --- |
| OTA2 (installed) | Android Home booted on slot A. With network debugging persistence enabled, an authorized Ethernet ADB shell reconnected after a power cycle. |
| Bootloader Fastboot | The computer reached Fastboot over USB-A and read the active slot using the same cable used for the Recovery test. |
| LCARS Recovery and ADB sideload | Recovery displayed the sideload prompt, but the Linux host reported USB descriptor error `-71` before ADB connected. No ZIP was transferred. The cause is still under investigation. |
| OTA4 (private USB-A test build) | The signed ZIP passed offline checks, including readback of all 16 partition images. Installation and simultaneous USB and Ethernet ADB through the Android Settings switch remain unverified. |

On the tested device, slot A and slot B referenced the same physical sectors for their logical system partitions. Writing a raw `system_a` image can therefore overwrite data used by B. See the [slot layout and installation notes](docs/SLOT_INSTALLATION.md) before working with raw images.

The experimental [raw-image installer](docs/CANDIDATE_INSTALLATION.md) is a separate development tool.
The first private source build has booted slot A with existing data; Home and
remote navigation were human-verified and image readback matched. Advanced
integration, clean-install behavior and restoration remain open gates. Shared
Virtual A/B metadata needs special handling; B is not a verified fallback.

For the earlier raw-image trial, use the
[offline trial preflight](docs/CANDIDATE_INSTALLATION.md#reproduce-the-private-recovery-shell-trial)
to verify the download set and reconstruct the signed Recovery on a Linux host.
The [hardware matrix](docs/KNOWN_ISSUES.md#hardware-validation-matrix) records
the tests that still need a real device.

## Current work

- ARM32 device configuration on the stock ARM64 kernel/hardware interface.
- TV remote/button mappings, left widgets, Bluetooth/AirPods pause and resume,
  sound-output controls and provider-based Smart Home setup.
- Main Settings categories and source patches for native Bluetooth integration.
- Offline build tools, source privacy checks and host tests.

On a fresh test installation, open **Settings → Remote & controller buttons → Enable remote shortcuts** and enable **Jarvis2 Remote Settings** in Accessibility. Hold the remote’s Settings button for Bluetooth or double-press it for widgets. [Remote shortcut setup](docs/PERSISTENT_FEATURES.md#remote-shortcuts-on-a-new-installation)

Optional launcher choices are FLauncher, LTvLauncher and the owner's Bridge
Console TV. These APKs are not bundled here. Android TV Home is proprietary and
is not included as a publicly redistributable component.

## Development

Clone this repository as `device/onn/jarvis2` in the Android checkout.
Run `./tools/test-host.sh` with Python 3, Git, a C++17 compiler, JDK 11 or newer and the system
Brotli decoder library (`libbrotli1` on Debian/Ubuntu). Read
[Build](docs/BUILD.md), [Current candidate reproduction](docs/CURRENT_REPRODUCTION.md), [Licensing](docs/LICENSING.md),
[Release checklist](docs/RELEASE_CHECKLIST.md),
[Slot installation status](docs/SLOT_INSTALLATION.md),
[Developer-tool connections](docs/DEBUGGING.md),
[Optional Google apps](docs/GOOGLE_APPS.md),
[Local GApps composition](docs/GAPPS_COMPOSITION.md),
[Release signing](docs/RELEASE_SIGNING.md),
[Raw image AVB assembly](docs/AVB_IMAGE_ASSEMBLY.md),
[Offline candidate packaging](docs/CANDIDATE_PACKAGING.md),
[Experimental recovery writer](docs/CANDIDATE_INSTALLATION.md),
[Hardware validation matrix and known issues](docs/KNOWN_ISSUES.md) and
[Development ledger](docs/DEVELOPMENT.md) before assembling images.

Private keys, pre-authorized debugging identities, owner settings, firmware,
DRM material and compiled vendor blobs must never enter this Git history.
The DTS replacement from the lossless-audio experiment is excluded because its
upstream snapshot does not provide an affirmative redistribution license.

## License

Original project code is Apache-2.0 unless a file states otherwise. Component
licenses and notices remain applicable; this is not a blanket relicensing of
LineageOS, Android, firmware, launchers or third-party code. See
[Licensing](docs/LICENSING.md).
