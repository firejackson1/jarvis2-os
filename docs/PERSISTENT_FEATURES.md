# Persistent integration ledger

Updated 2026-11-25. These are separate evidence levels. A working live RAM patch
or installed app update does not establish behavior after a fresh ROM install.
The installed engineering trial uses frozen product source
`f38da52af274a0e50c92a10cf279e62f44125358`; its source, signing and image audit
receipts are recorded in DEVELOPMENT.md. Later recovery and device-setting
changes do not retroactively change those images.

The [frozen vanilla feature receipt](../manifests/frozen-f38-feature-evidence.json)
now binds 15 selected APK/APEX/library/artwork/keylayout files to the exact
signed target-files archive. Their extracted filesystem data also matches the
corresponding prefixes of the final delivery images. This is selected packaging
evidence, not an installed-device inventory, a fresh complete AVB/privacy audit
or qualification of every listed feature.

## Release candidate inclusion

The current product build is pinned at
`cb9334ee26ccd80d9f5e5d9276905440b93eaeba`. Its build namespace passed the
source verifier for all eight patches across six series and twelve affected
files. The pin includes Controls 1.1, the Music service cleanup, TV pairing and
Settings changes, the AACP fallback, the ADB reconnect change and the OTA
key-tooling patch. The native build produced the fresh `jarvis2.cb9334ee26cc`
target-files archive. Verified its embedded build identity and Controls 1.1,
the rebuilt Music APK and ART files, and the pinned launcher and animation.
The [current candidate receipt](../manifests/current-cb9334-inclusion.json)
ties the patch report and product commit to the production-key signed archive
and five final image hashes. All three
[complete EROFS filesystems match that archive](BUILD.md#inspect-the-generated-images-themselves).
All 21 selected members matched on readback, including Controls, Music and its
ART files, TV Settings, SetupWizard, TV SystemUI, Bluetooth and ADB APEX,
launcher, animation, four audio policy libraries, two keylayouts and the
privilege allowlist. The signing tool installed the pinned project OTA
certificate in the archive and final system image. The receipt also pins the
separately built LCARS plug-in, notices, derived `vendor_boot` and AVB chain.
Clean-install, recovery transport, rollback and artifact review remain open.

The [neutral r2 release inventory](../manifests/neutral-r2-release-coverage.json)
records the exact eight patch files and their six source series, all 21 tracked
files read from the ROM ZIP, and the independent LCARS source pin. The staged
product source archive matches all 200 files in the build commit. The r2 ZIP
updates the embedded [Known Issues page](KNOWN_ISSUES.md) and preserves all five
images, the LCARS plug-in and its notices byte for byte. The inventory
accompanies the private download set.

A fresh audit of the 18-file staging set rehashed all eight patch files in
the source tarball and read back all 21 tracked feature files in both ZIPs.
The [inclusion recheck](../manifests/neutral-r2-inclusion-recheck.json) also
records the exact Controls 1.1 APK, confirms its setup and feature markers
in compiled DEX, and verifies the landscape declaration in the installed
permissions XML. The
[r2 host preflight receipt](../manifests/neutral-r2-recipient-preflight.json)
also reproduced all seven prepared image hashes, including LCARS Recovery, from
the staged ROM and the matching stock OTA. Repeat the patch replay and binary
readback against the exact ZIP whenever the product build is refreshed.

The `148a63d` successor uses the same feature source and adds the
numbered-build dependency fix. All nine patches passed the pinned-source
replay. The producing build rechecked the three partition identities and
all 21 tracked feature paths in the unsigned archive and signed images.
The [successor host preflight](CANDIDATE_INSTALLATION.md#reproduce-the-148a63d-host-preflight)
reproduced the seven images from the staged ROM and matching stock OTA.

| Release change | Where to find it in neutral r2 |
| --- | --- |
| Settings tap and hold, left widget panel, button editor, Home chooser and Smart Home provider settings | Controls 1.1 in `system_ext`. The TV Settings overlay exposes the settings entries. Shortcut handling requires Accessibility consent. |
| Onn remote pairing, remotes and accessories, native AirPods entry | Patched TV Settings and SetupWizard in `system_ext`. The onn keylayout is present in `system` and `product`. |
| AirPods pause/resume, Bluetooth and sound panels, HDMI plus Bluetooth routing, automatic delay estimate and manual adjustment | Controls 1.1 in `system_ext`, AACP compatibility in the Bluetooth APEX and four audio policy libraries in `system`. The 50 ms AirPods calibration from testing is a per-device preference. |
| TV Home, lock-screen default and notification UI | LTvLauncher in `product`, TV SystemUI in `system_ext`, and `ro.lockscreen.disable.default=true` in `system`. The Home chooser discovers additional launchers after installation. |
| Landscape compatibility for apps such as VLC and YouTube for Android TV | `android.hardware.screen.landscape` is in the permissions XML in `system`. Play catalog and certification depend on the separate Google setup. |
| Authenticated USB ADB and explicit network port behavior | `ro.adb.secure=1`, `persist.sys.usb.config=mtp,adb` and the rebuilt ADB APEX in `system`. Network debugging is opt-in. |
| Music cleanup, neutral boot animation and OTA trust | Rebuilt Music APK and matching ART files and the neutral boot animation in `product`. The updated OTA certificate bundle is in `system`. |
| LCARS Recovery | ARM32 plug-in, notices and a pinned source archive. The host preflight reconstructs `vendor_boot` locally from the matching stock OTA. Installed HDMI, USB ADB, Fastbootd and physical rollback await hardware tests. |

The private Google-app rehearsal preserves the same 21 tracked feature files
and LCARS plug-in. It uses disposable AVB keys for offline testing. The
vanilla r2 package was the earlier preview candidate. The [package boundary
audit](GOOGLE_APPS.md#neutral-r2-package-boundary) verifies that the optional
composition's 27 files are separate from the vanilla userspace.

### Features still in development

- **Recovery and bootloader:** The SanDisk desktop and missing-drive fallback
  worked in the ARM64 RAM Recovery. Installed USB Linux needs a validated USB
  handoff and enforcing policy. Recovery Bluetooth input and booting straight
  from USB at power-on remain open.
- **Suspend and power:** The speaker-click traces and temporary workaround
  are recorded in the suspend investigation. Genuine wake and native Power
  and Assistant/Mic remapping still need a fail-safe and device tests. The
  slot-A early UART diagnostic is a separate troubleshooting image.
- **Audio and Smart Home:** TrueHD/DTS passthrough, simultaneous Bluetooth
  headsets, remote microphone capture, voice satellite operation and
  Matter/Thread commissioning remain open. Controls includes a receiver
  capability and mode UI. Receiver tests and a redistributable implementation
  are required for a passthrough release claim.
- **Optional apps and artwork:** FLauncher and Bridge Console TV were
  development-device installs. The public-preview animation is the neutral
  four-dot design. The branded animation remains in the private variant.

The read-only USB comparison used booted f38 on slot A. Launcher, Setup
Wizard and TV Settings base APKs and the two packaged ADB and Bluetooth
APEX files match the signed 148a63d trial. TV SystemUI's DEX matches when
the three generated build strings and dependent header fields are
recomputed. Controls 1.1 and the Music session cleanup have actual bytecode
changes and still need tests after a clean install of the trial.
[Read-only USB baseline](../manifests/148a63d-usb-runtime-baseline.json)

### Full factory-file USB comparison

Read-only USB inspection covered the 103 standalone APK paths and 31 APEX
container paths in the signed trial's system, system_ext and product
filesystems. All paths were present on the running f38 slot A. The bytes
matched for 100 APKs and all 31 factory APEX containers. The three
changed APKs were Controls, Music and TV SystemUI. The running APEX
registry identified all 31 as active factory modules.

The package manager listed 102 of the 103 base APK paths with the intended
package IDs. Controls was the sole version-code difference, from 1 to 2.
The other APK is a pairing overlay for an absent optional Google setup
package. The Jarvis2 Controls overlay was enabled. No registered system
APK used a `/data/app` path in this capture.

Fifteen of 21 tracked feature files matched. The six differences were the
three APKs, two Music ART files and the boot animation. The shell exposed
the module list and mount table. The extra tmpfs under `/odm/lib/ms12`
is declared by the same stock vendor init file on the running box and in
the pinned firmware. Remote shortcuts and keep-awake while powered were
active user settings. Clean-setup behavior still needs a hardware test.
[Factory and runtime comparison](../manifests/148a63d-factory-runtime-recheck.json)

## Feature evidence

| Feature | Reproducible source/build state | Remaining release evidence |
| --- | --- | --- |
| Controls, widgets, button editor, Smart Home shortcuts | Controls 1.1/code 2 is in the current signed `system_ext`, with shortcut onboarding and required privileges | Android Accessibility consent is required. On the earlier clean setup, enabling the service restored owner-verified Bluetooth hold and widget double-press. Current-image onboarding, Xbox input and a real Smart Home provider conversation remain open |
| AirPods, Bluetooth and audio controls | The current Controls APK includes the icon panels, AirPods wear pause/resume, HDMI plus Bluetooth routing, automatic delay estimation and manual per-device calibration | Recheck fresh pairing, pause/resume and audio sync. A prior AirPods calibration is user data. Two simultaneous Bluetooth headsets are unverified |
| TV Settings categories | Static RRO payload verified in the extracted f38 image and signed archive | Fresh overlay activation and navigation |
| Native AirPods Settings row | The signed TvSettingsTwoPanel APK in the private rehearsal contains the row and calls its update method from the accessories screen | Clean-user navigation with paired AirPods |
| Remote pairing during initial setup | The signed TV Settings APK contains the onn Back-and-Home instructions and the signed SetupWizard requests `BLUETOOTH_CONNECT`. Both APKs matched the exact rehearsal image | Fresh setup and remote reconnect on hardware |
| AACP basic-mode compatibility | Native Bluetooth patch compiled into the APEX. The final r2 APEX matched the signed target-files payload. | Real reconnect/pause/resume on the exact r2 build |
| Open launcher choice | Pinned project-signed GPL launcher APK verified in f38 product and signed archive | Complete native-library/source correspondence, Home-role and clean reboot checks |
| Boot animation | Exact neutral archive verified in r2 product. All descriptor parts use interruptible `p` playback. | Check the neutral artwork on HDMI and measure boot timing |
| Audio policy engine libraries | All four declared libraries verified in f38 system and signed archive | Matching vendor policy engine and real output behavior |
| Audio HAL, policy and config | Earlier development used live RAM mounts; private legacy staging tools exist | Do not treat those runtime experiments as inclusion in the clean f38 images. Licensed, reproducible integration and actual audio testing remain required |
| Lossless/DTS changes | Unlicensed DTS replacement excluded from new Git | Do not bundle or claim this replacement without a verified license route |
| USB/ADB | Authenticated USB defaults in product source | Fresh USB role changes, recovery and fastbootd; no personal ADB keys |
| Remote Power/Mic customization | App routing works with live F11/F10 keylayout aliases | Framework-native fail-safe required before persisting aliases |
| Sleep/wake | Earlier workaround prevented clicking but genuine wake failed. The clean trial had a 60-second idle timeout; a later live keep-awake setting prevents automatic sleep while powered | The live setting is not baked into f38 and does not fix intentional suspend. True suspend, box-button/remote wake and repeated-cycle validation remain open |
| Lock screen and notifications | Product TV SystemUI, default lock-screen property | Clean-user behavior, no handset SystemUI and remote Settings behavior |
| Recovery, installation and rollback | f38 retained stock bootstrap recovery. A later ARM64 RAM build showed the custom menu on HDMI. The owner confirmed the box button moves focus, Reboot system now returns to Android, and Boot Linux from USB starts the SanDisk desktop | Installed Recovery still needs authenticated ADB, Fastbootd and boot-control integration, AVB and a normal-user install/restore test. See [installed Recovery audit](#installed-recovery-audit) |
| Music session cleanup | The current source-built APK and both matching ART files are in the final signed product image. The [f38 rehearsal](../manifests/f38-app-integration-rehearsal.json) used a separately built cleanup APK | Verify Android service lifecycle, Bluetooth browsing and playback on the current image |

## Clean-install remote-service activation gap

The side-menu code was present after the shared-data reset, but
`accessibility_enabled` was zero and no key service was enabled. The installed
package was `/system_ext/priv-app/Jarvis2RemoteSettings/Jarvis2RemoteSettings.apk`.
Its injection, audio-routing, media-control and privileged Bluetooth permissions
were granted. Enabling `app.jarvis2.remote/.Keys` for the current user made it
bind without crashed or pending services. The owner then verified both Settings
hold for Bluetooth and double-press for the left widget panel.

This proves that missing activation explained this incident; it does not prove
automatic setup or every control works on a new user. Release onboarding must
provide a visible way to enable the service through Android Accessibility
settings, document the required access, and verify it without ADB or an AI.
Do not import an owner's accessibility-service list or preferences into an image.

Controls version 1.1 (version code 2) now adds enabled/disabled status and an
Enable/Manage remote shortcuts button to the controller-settings source. It
matches this app's exact service component, remains visible without a controller,
refreshes on return and opens Android's own Accessibility page for consent. The
private signed app build passed. The current signed ROM contains Controls 1.1,
and the frozen f38 image still contains 1.0. Visual, disabled-state and
normal-user activation tests remain open.
Offline signature verification found the 1.1 candidate and frozen app use the
same project certificate. A DEX class inventory found no missing application
classes apart from generated resource classes; the candidate adds one UI lambda.
These scoped checks support an update test but do not prove it installs or works.

### Remote shortcuts on a new installation

Open **Settings → Remote & controller buttons → Enable remote shortcuts**.
Under Accessibility services, select **Jarvis2 Remote Settings** and approve
the key-filtering service. When you return to the button editor, it checks
the enabled service again. The default Settings-button gestures are hold
for Bluetooth and double-press for widgets.

A fresh extraction of the exact signed `system_ext.img` matched the TV
Settings, Controls and overlay APKs. All three packaged Settings layouts
point to the same button editor. The packaged TV Settings manifest resolves
the button's Accessibility intent to the activity that opens the installed
services list. Controls checks its own service component for the status and
refreshes the screen on return. Normal-user consent and both gestures still
need a clean hardware test.
[Signed-image consent route](../manifests/148a63d-remote-shortcut-consent.json)

## Private image integration rehearsal

The [two-app image receipt](../manifests/f38-app-integration-rehearsal.json)
records Controls 1.1 and the Music media-session cleanup inside newly assembled
vanilla images derived from frozen f38. Both APKs carry the expected certificate
and embedded DEX. The rebuild removes the older APKs' four stale precompiled
ART files. Every other file payload and native filesystem metadata entry in the
two rebuilt filesystems matched the baseline. The system image matched byte
for byte. The full AVB chain passed offline verification, and two assembly runs
produced identical hashes for all five final images.

All eight tracked patch files across six series apply to their pinned upstream
revisions. The original f38 source tree matches 11 of the 12 resulting files.
The Music source change is the one absent from that tree. A clean release build
must apply the current Music series and compile Controls 1.1 from source with
matching ART precompilation. This rehearsal leaves the frozen release artifact
and its installation evidence separate. Normal-user Controls activation, Music
lifecycle and playback, production recovery integration and final hardware
qualification remain open.

## Installed Recovery audit

The five-option menu was tested through a RAM boot. The owner confirmed the
Linux desktop after selecting Boot Linux from USB with the SanDisk directly
attached. That build included a permissive SELinux domain for the USB Linux
experiment and stopped recovery ADB to hand the USB controller to Linux. Keep
those RAM-specific settings out of the installed preview until a production
policy and USB handoff have been verified. An earlier no-drive run logged a
45-second timeout and kept Recovery running.

The offline installed-image experiment used the earlier reproducible ARM64
ramdisk as a baseline. Replacing the named recovery fragment preserved the
stock platform ramdisk, device tree and boot configuration. The unsigned
26,707,968-byte result fits the 67,108,864-byte reference partition. The modeled
boot layout keeps the stock 32-bit first-stage `init`. Stock Recovery contains
32-bit `recovery`, `adbd` and `fastbootd`. The replacement supplies 64-bit
`recovery`, `adbd` and their linker. Its init configuration declares Fastbootd,
but the baseline archive lacks the executable.

The pinned Fastbootd implementation needs a usable boot-control HAL for A/B
slot variables. Stock Recovery declares both the boot-control and vendor
Fastboot HALs as AIDL services. In the stock archive their ELF dependencies
resolve to 21 and 30 ARM32 paths respectively, including their executables and
linker. All those paths are absent from the ARM64 repack. This offline check
establishes file coverage. Working Binder registration, linker namespaces,
USB enumeration, recovery-owned remote support, return to Android and stock
restoration still require verification. The repack was unsigned and remained
off-device.

### Stock-compatible ARM32 LCARS prototype

Stock Recovery loads a UI extension factory. A separate ARM32 build uses
that entry point and keeps the stock Recovery binary, Fastbootd, AIDL services
and initialization scripts. The factory's first prototype used `ResetUI()`.
An isolated ARM emulator exposed a vendor compatibility issue: Amlogic's
`GetUI()` reads a different member from the one `ResetUI()` updates. The
revised extension owns the original device without changing its UI object and
delegates menu and key handling through a new device adapter.

The revised factory built against pinned AOSP Android 14 headers and the
exact stock libraries. Its `ScreenRecoveryUI` vtable size and all 69
comparable symbol slots matched the stock library. In an isolated Bionic
loader test, both factory libraries loaded separately. The revised adapter
returned all four stock menu labels and matched seven stock key codes with
the menu visible and hidden. These are headless construction and dispatch
checks. HDMI, physical controls, Fastbootd mode, USB authorization, Bluetooth
pairing and boot/restore still require hardware verification.

The unsigned 27,183,104-byte vendor-boot repack fits the 67,108,864-byte
partition. It replaces the factory plug-in, adds the original plug-in under a
separate name and preserves 481 other recovery archive records byte for byte.
The platform fragment, device tree and boot configuration passed exact
comparison. A second compile and repack reproduced SHA-256
`30625d390c1fdd10e4465619bbbd9f66df0ec48652f716ba80371e850fd58862`.
[Pinned AOSP Recovery source](https://android.googlesource.com/platform/bootable/recovery/+/2e6ff7bc40063d38fc5478389a47c0fafba20bfd/)

### Menu in the packaged Recovery

The exact ARM32 plug-in preserves the stock menu order and action IDs. The
four entries are **Reboot system now**, **Enter fastboot**,
**Wipe data/factory reset**, and **Power off**. A network-isolated ARM
emulator compared the returned action IDs and 14 key codes against stock
with the menu visible and hidden. The probe did not dispatch the actions.
A repeat produced the same log byte for byte.

The signed Recovery shell trial retains the two UI libraries. Comparing
all 483 recovery ramdisk records found one changed data member,
`sepolicy`. The tested ramdisks contain no `sbin/recovery.kl`. The probe
used the stock library's built-in key map. **Boot Linux from USB** is in
the separate RAM-only menu. HDMI, the physical button, authenticated ADB,
Fastbootd and restoration still need on-device verification.
[Signed-image menu readback](../manifests/148a63d-recovery-menu-readback.json)

The patched format 4 Recovery also returned the same four actions in the
same order. The probe loaded the wrapper, the original stock plug-in and
the libraries extracted from the exact Recovery image. It compared 30
key and visibility combinations. Back, Escape and Backspace returned
no action. The other tested keys matched stock. The previous plug-in
failed the Back check, and the patched plug-in produced identical logs
on two runs. The probe returned menu action codes without dispatching them.
[Format 4 menu readback](../manifests/148a63d-format4-recovery-menu.json) ·
[ARM32 probe source](../tests/fixtures/lcars-stock-menu-probe.cpp)

The exact format 4 Recovery ramdisk reached Android init under enforcing
SELinux in a diskless ARM guest and started the stock Fastboot AIDL service.
A guest-only init trigger requested Fastboot and init reported Fastbootd
running on two boots. The guest had no USB device controller and never
reported FunctionFS ready. HDMI, USB enumeration and entering Fastboot
through the menu still require a device test.

Both the full format 4 ramdisk stack and the stock control panicked on the
same Amlogic secure monitor call on QEMU's generic ARM machine. The
successful userspace cases supplied the exact Recovery fragment and omitted
the platform and first-stage ramdisk layers.
[Diskless guest readback](../manifests/148a63d-format4-recovery-fastboot-guest.json)

### Recovery Bluetooth transport dependencies

The pinned stock vendor image declares an ARM32 Bluetooth service on HIDL
`IBluetoothHci/default` version 1.1 over hwbinder. Its init service runs
as the Bluetooth user, and stock ueventd gives that user access to
`/dev/ttyS1`. The service, its implementation, the Realtek vendor library
and both RTL8852BS firmware files are absent from the signed LCARS trial
ramdisk. Ordinary Binder's `servicemanager` is present. The HIDL manager
`hwservicemanager` and its Android bootstrap linker are absent.

The main HAL executable declares 15 direct library dependencies. Five
have no ARM32 provider in the trial ramdisk. A recursive name inventory
across the HAL implementation, Realtek library and HIDL manager found 29
required libraries. Twenty are in the ramdisk, three in the stock vendor
image, five in the signed Android system and one in the signed runtime
APEX. The signed Android Bluetooth APEX is also outside the ramdisk.
[Binary and ramdisk dependency evidence](../manifests/148a63d-recovery-bluetooth-dependencies.json)

In a read-only ARM32 QEMU fixture with no radio or binder devices, Bionic's
`--list` check refused the HAL with the Recovery libraries alone. Adding
the nine providers let the HAL link. The signed Android HIDL manager
still failed because the Recovery `libhidlbase.so` lacks
`android::hardware::isHidlSupported()`. Selecting the signed Android copy
in the fixture let both binaries link. Six existing programs, including
Recovery, ADB, Fastbootd, the two recovery HALs and the Binder service
manager, passed their linker checks in both fixtures.
[Host loader evidence](../manifests/148a63d-recovery-bluetooth-loader.json)

### Isolated Bluetooth namespace and vendor library lookup

A follow-up QEMU fixture selected libraries by executable path through
Bionic's linker configuration. It ran with a cleared environment.
The Bluetooth HAL and the HIDL manager resolved `libhidlbase.so` from
`/recovery-bluetooth/lib`. The six existing Recovery programs linked with
their original search section. No existing program listed a library from
the Bluetooth directory. Removing the separate `libhidlbase.so` reproduced
the manager's missing-symbol error.
[Namespace and load evidence](../manifests/148a63d-recovery-bluetooth-namespace.json)

The ARM32 probe loaded the local stock RTL8852BS vendor library and resolved
`BLUETOOTH_VENDOR_LIB_INTERFACE` in the Bluetooth section. The same probe
in the Recovery section was refused. It only looked up the interface.
Actual HIDL service registration, controller initialization and Bluetooth HID
pairing remain unverified.

The fixture used the ARM32 providers listed in the two manifests above.
It placed the Android `libhidlbase.so` and the stock `libbt-vendor_rtl.so`
in the Bluetooth library directory and placed the HAL and manager binaries
in the corresponding executable directory. The original `/system/lib`
copy of `libhidlbase.so` stayed in place. The following file was used as
`/linkerconfig/ld.config.txt` inside the disposable emulated filesystem.

```ini
dir.bluetooth = /recovery-bluetooth/bin
dir.recovery = /system/bin

[bluetooth]
namespace.default.isolated = true
namespace.default.search.paths = /recovery-bluetooth/lib:/system/lib:/system/lib/hw:/vendor/lib:/vendor/lib/hw:/apex/com.android.runtime/lib/bionic
namespace.default.permitted.paths = /recovery-bluetooth:/system:/vendor:/apex/com.android.runtime

[recovery]
namespace.default.isolated = true
namespace.default.search.paths = /system/lib:/system/lib/hw:/vendor/lib:/vendor/lib/hw
namespace.default.permitted.paths = /system:/vendor
```

The probe was built from the following source with the pinned NDK r23
`armv7a-linux-androideabi31-clang`, using
`-O2 -Wall -Wextra -Werror -fPIE -pie -Wl,--build-id=sha1 -ldl`.
It ran as an ordinary executable in each test section, with a read-only
filesystem and no physical device mappings.

```c
#define _GNU_SOURCE
#include <dlfcn.h>
#include <stdio.h>

int main(void) {
    void* library = dlopen("libbt-vendor_rtl.so", RTLD_NOW | RTLD_LOCAL);
    if (library == NULL) {
        fprintf(stderr, "dlopen: %s\n", dlerror());
        return 2;
    }

    const char* name = "BLUETOOTH_VENDOR_LIB_INTERFACE";
    void* interface = dlsym(library, name);
    Dl_info origin;
    if (interface == NULL || dladdr(interface, &origin) == 0) {
        fprintf(stderr, "vendor interface unavailable\n");
        return 3;
    }

    printf("%s resolved from %s\n", name, origin.dli_fname);
    return 0;
}
```

[Pinned Bionic linker configuration source](https://github.com/LineageOS/android_bionic/blob/442faf6e7583037dfffdd49425f8659f6a3e3694/linker/linker_config.cpp)

### HIDL Binder startup prerequisites

The stock GKI enables Binder IPC and binderfs, with device names
`binder,hwbinder,vndbinder`. The signed Android init script mounts binderfs,
maps all three devices and starts their service managers. Stock Recovery
and the signed LCARS trial have identical init scripts here. They mount
binderfs and map `/dev/binder` for the ordinary service manager. Their init
script has no equivalent alias or service start for HIDL.
[Stock kernel Binder ABI](https://android.googlesource.com/kernel/common/+/3d26c188ef7e87e52ea1fa0092db760a55e2ae4c/include/uapi/linux/android/binder.h)

An isolated run started the signed manager under ARM32 QEMU. In five-second
negative controls, the manager opened `/dev/hwbinder` and reported a missing
path or a read-only file. It opened a disposable writable regular file but
the `BINDER_VERSION` ioctl returned `ENOTTY`. A physical Recovery trial
must verify the actual node, its SELinux label, the Binder version handshake
and service registration before checking controller initialization.
[Init and startup evidence](../manifests/148a63d-recovery-hwbinder.json)

The exact stock GKI also booted in an isolated ARM64 QEMU guest. An ARM32
probe used real binderfs nodes to complete the version handshake on both
aliases and hold separate context managers. The driver refused a duplicate
claim on the hardware node. A signed Recovery service still needs a valid
SELinux domain and policy, property service integration, and a HAL
registration test. [Guest probe and reproduction](RECOVERY_BINDER_PROBE.md)

## Remote alias blocker

Do not persist the live keylayout by itself. Native policy consumes POWER and
VOICE_ASSIST before accessibility, which motivated the aliases. Accessibility
failure passes F11/F10 through unchanged, and a foreground application may consume
a KCM fallback before native handling. The older initial image job predated the
replay correction. The frozen f38 APK now has bytecode-verified handling that
clears FLAG_FALLBACK for POWER/VOICE_ASSIST and sets it for other keys. That fix
is already included in f38; it does not implement interception of native keys
before accessibility or make the aliases safe to ship.

A framework bridge must scope the remote by vendor/product/scan code, permit
accessibility interception while interactive, and restore native policy before
application dispatch if the handler declines/times out. Screen-off handling and
press ownership through matching UP/cancellation require separate treatment.
Test absent/crashed/disabled services, timeouts, screen-off wake, app consumption,
removal and concurrent controllers. Current source does not implement that bridge;
shipping the aliases alone would risk losing basic Power/Mic behavior.

### Recovery Bluetooth virtual UART

The stock kernel's 8250 driver is built in, with zero runtime ports by
default. In a diskless QEMU guest, a two-port PCI UART could not register
without a port allocation. Adding `8250.nr_uarts=2` to the guest-only
command line created `/dev/ttyS1`. The original missing-controller probe
then successfully checked the node's presence. Fastboot AIDL also started.

A follow-up used a guest-only `ueventd` rule for Bluetooth ownership and an
ARM32 HIDL client that proceeds when the port exists. The stock HAL sent
an HCI Reset and a valid H5 Sync frame on each attempt. The two attempts
with a silent serial backend returned `INITIALIZATION_ERROR` and permitted
close and ping. An added generic vendor-library alias produced identical
UART bytes.

A mock peer sent a standard H5 Sync Response. With 4 ms pacing between bytes,
QEMU traced reads of the first five bytes at the UART receive register. Sending
the full frame at once produced all eight register reads. Neither run reached
a CONFIG request. Both returned the initialization error and the client
then reached its deadline. These observations verify the emulated UART path
through the guest driver. The HAL's handling of the response and its physical
radio, pairing and HID paths remain unverified.
[Virtual UART evidence](../manifests/148a63d-recovery-bluetooth-virtual-uart.json)
· [Linux H5 link-control implementation](https://github.com/torvalds/linux/blob/v5.15/drivers/bluetooth/hci_h5.c)

### Recovery Bluetooth stock UART configuration

A logger in the diskless guest showed that an absent or unreadable stock
Bluetooth configuration left the HAL probing for a USB controller node.
The first H5 Sync Response still reached the virtual UART in that state.
Changing the response delay to 80 ms left the earlier failure unchanged.

Adding the exact stock configuration and making it readable under enforcing
SELinux changed the result. The same mock peer exchanged H5 Sync and
Configuration messages with the HAL. The next reliable HCI frame was a
Realtek controller-register read at opcode `0xfc61`. A transport-only
acknowledgment reduced the command to one transmission. The unmodified
vendor library reproduced the exact H5 and command transcript. The guest
still required a controller response to complete initialization. Fastboot
AIDL started in the test boots.
[Guest comparison and input hashes](../manifests/148a63d-recovery-bluetooth-stock-config-guest.json)
· [Bluetooth SIG H5 link establishment](https://www.bluetooth.com/wp-content/uploads/Files/Specification/HTML/Core-62/out/en/host-controller-interface/three-wire-uart-transport-layer.html)
· [Linux Realtek command handling](https://kernel.googlesource.com/pub/scm/linux/kernel/git/torvalds/linux.git/%2B/1f7267d8043e394933b0ed06070bfa7921d7c830/drivers/bluetooth/btrtl.c)

The guest copied its configuration from independently verified stock Vendor.
Its file labels and trace library were confined to the isolated test. A
release implementation still needs a scoped file-access rule or qualified
read-only access to the stock Vendor configuration. Physical controller
identification, firmware initialization and remote pairing remain open.

### Recovery Bluetooth RTL8852BS firmware transfer

A diskless guest answered the stock HAL's version and chip-identification
queries with simulated RTL8852BS responses. With both firmware files
available from verified stock Vendor, the HAL selected the expected names
and sent all 267 fragments over virtual H5 UART. With the files absent
under the same peer profile, it stopped before sending any firmware.

Both the logging build and the unmodified vendor library sent exactly
67,201 bytes. The first 67,133 match the selected stock firmware patch
byte for byte, and the final 68 match the stock configuration. The stock
library reported initialization success to the HIDL client. A follow-up
sent Read Local Version through HIDL, checked the simulated controller's
response in the client callback, closed the session and pinged the HAL.
The logging build faulted on close. The guests used the same enforcing
policy and started Fastboot AIDL.

The peer acknowledged packets in software. These tests verify file
selection, firmware transfer and HIDL initialization in that guest.
Physical controller startup, the release Recovery implementation and
remote pairing still need verification.
[Firmware transfer inputs and evidence](../manifests/148a63d-recovery-bluetooth-firmware-guest.json)
· [Linux Realtek firmware transfer implementation](https://kernel.googlesource.com/pub/scm/linux/kernel/git/torvalds/linux.git/%2B/1f7267d8043e394933b0ed06070bfa7921d7c830/drivers/bluetooth/btrtl.c)

### Recovery Bluetooth LE scan transport

An ARM32 HIDL test client started and stopped a passive Bluetooth LE scan
through the unmodified stock HAL in an enforcing, diskless Recovery guest.
The only changed ramdisk member was the test client. The simulated controller
answered the vendor startup commands and sent one synthetic HID service
advertisement over H5 UART. The client received the exact report bytes. A
second run omitted the advertisement and delivered zero reports. Both runs
acknowledged scan disable, closed the HAL session, passed a follow-up HAL
ping and started Fastboot AIDL.

The client requested a 10 ms scan interval and window. UART readback showed a
50 ms interval and the same 10 ms window. The fixture checked the values on
the wire. Recovery still needs hardware radio validation, remote pairing and
HID delivery in the same session.
[Scan transport receipt](../manifests/148a63d-recovery-bluetooth-le-scan-guest.json)
· [Bluetooth HCI specification](https://www.bluetooth.com/wp-content/uploads/Files/Specification/HTML/Core-62/out/en/host-controller-interface/host-controller-interface-functional-specification.html)

### Native Bluetooth pairing and HID Host dependencies

The pinned Android Bluetooth source exposes LE bonding and HID Host through
its native interface. A standalone ARM32 probe linked against the archived
stack libraries. Bionic listed 59 shared libraries in the isolated probe
namespace, with the interpreter providing `ld-android.so`. Of those shared
libraries, 55 came from the same signed userspace archive. Substituting the
Recovery Binder library reproduced a missing-symbol error.

The probe timed out in userspace emulation. In two diskless boots with the
stock kernel and enforcing Recovery init, the same probe reported that the
core, LE bonding and HID Host interfaces were available and exited with
status zero. Fastboot AIDL started in both runs. The Bluetooth audio provider
was absent in the guest. Stack initialization, pairing and HID report delivery
still need verification.
[Native dependency and guest readback](../manifests/148a63d-recovery-native-bluetooth-link.json)

A separate probe called the native stack's `init` entry point. The default
Recovery process limits caused its main thread's priority-1 `SCHED_FIFO`
request to fail. Setting the test launcher's soft and hard `RLIMIT_RTPRIO`
to 1 let the thread start in two independent guest runs. Both then stopped
while looking up the Android `ISystemSuspend` service for wake locks. The
SELinux policy binary was identical across the three runs. The adapter
was never enabled.
[Initialization evidence](../manifests/148a63d-recovery-native-bluetooth-link.json)

The archived suspend provider's manifest uses VINTF 8.0. The stock Recovery
parser rejected it and Fastboot AIDL failed to start. Changing only the test
fragment's manifest version to 7.0 restored Fastboot AIDL. The guest still
denied relabeling the suspend executable for its service domain. An early
boot check returned `EOPNOTSUPP` when setting the security attribute on the
ramdisk filesystem. The service binary and enforcing policy stayed identical
across these tests, and the native stack still could not obtain `ISystemSuspend`.
[Suspend provider trials](../manifests/148a63d-recovery-native-bluetooth-link.json)

An embedded read-only EROFS image let the same guest mount the provider files
with filesystem labels. Fastboot started, and Android init reported the
suspend service as running and then stopped. Kernel tracing showed no
successful execution of the service binary in either of two runs, including
the control without the `BLOCK_SUSPEND` capability. Bluetooth still received
no `ISystemSuspend` service. The guest's enforcing policy was identical to
the earlier trials.
[Read-only provider and trace evidence](../manifests/148a63d-recovery-native-bluetooth-link.json)

Tracing the service's first exec found an `EACCES` from the file permission
check. The EROFS builder stored the executable as mode `0644`, despite the
source file's mode `0755`. An explicit filesystem configuration restored
mode `0755`. The exact archived executable then ran in the
`system_suspend` SELinux domain. It stopped after an access denial on a
Recovery copy of `libbase.so`, and the Bluetooth probe still could not
obtain the wake-lock service.

A dedicated, labeled directory and linker namespace let the service load
its own libraries. Tracing the loader's standard error identified
`libdl_android.so` as the missing dependency. Adding the matching ARM32
bootstrap library let the service open Binder and the kernel power
interfaces. It then terminated with `SIGABRT` before the Bluetooth stack
could get `ISystemSuspend`. Fastboot AIDL started in both guest runs.

The provider abort occurred while adding its `suspend_control` Binder
service. The service manager received the request and returned
`BAD_TYPE` after finding Android's `SYST` parcel header where Recovery
requires `RECO`. A control using the stock Recovery Binder libraries
failed to load the provider because they lack its
`android::binder::os::trace_begin` symbol.

Rebuilding the archived Binder parcel code with the existing Recovery
flag let the provider register its services and the native Bluetooth
probe call the suspend provider. The same relink with the Android flag
reproduced the original error. The probe then stopped because the
enforcing guest denied its `CLOCK_BOOTTIME_ALARM` timer request.

Building the test probe's two timer implementations with `CLOCK_BOOTTIME`
let all three timer requests succeed with the same SELinux policy. The
probe then reached the stock HCI HAL, which attempted to open its UART.
This fixture supplied no controller peer. Stack initialization, pairing
and HID delivery together remain open.
[Execution and filesystem evidence](../manifests/148a63d-recovery-native-bluetooth-link.json)

### Recovery remote input through UHID

A diskless guest with the stock kernel and enforcing test policy started
minui before creating a Bluetooth-bus UHID device. The unprivileged
writer needed Android's existing supplemental UHID group to open the
stock-named device node. With the group present, minui read the seven
Consumer Control keys and releases across both connection cycles. The
same boot completed the Bluetooth HIDL readback and started Fastboot AIDL.

The current minui source retains an event registration for each newly
created device. Recreating the descriptor for 17 simulated reconnects
delivered 210 of 238 expected key events. Keeping one virtual device for
the same report descriptor delivered all 238 in the comparison run.
A Recovery remote service can retain its virtual device throughout
the session and release keys when the Bluetooth link drops.

The exact older LCARS plug-in mapped Consumer Back to the stock menu's
item-activation action. The new wrapper consumes Back, Escape and
Backspace in the stock menu. This is a menu safety change. The fixture
still supplies synthetic reports while physical pairing and report
delivery remain open.
[Input test and prototype build evidence](../manifests/148a63d-recovery-bluetooth-uhid-guest.json)
