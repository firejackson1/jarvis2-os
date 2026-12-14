# Install Jarvis2 OS

Jarvis2 OS is an unofficial LineageOS 21 (Android 14) build for the **2026 onn 4K Pro** (`jarvis2`). [Credits and acknowledgments](#credits-and-acknowledgments)

## What’s new in 1.1.0

- Pair Bluetooth accessories from the stock-style slide-in settings panel. Customize its title and shortcuts, hold a shortcut to move it with the arrow keys, and add widgets from the left panel.
- Find Home Assistant controls under **Smart Home** in Android TV Settings.
- Try **experimental HDMI bitstream mode** with a compatible receiver. The switch stays disabled on PCM-only TVs.
- Settings and Updater now show the correct installed version.

**Audio passthrough credits.** Our HDMI experiments drew on [Spark-NV’s original TrueHD module](https://github.com/Spark-NV/ONN4k-TrueHD) and [kushmint’s work on DTS-HD MA, DTS:X, TrueHD bypass and US models](https://github.com/kushmint/ONN4k-Lossless-Audio). Thanks to [u/androiduser420](https://www.reddit.com/r/OnnStreamingTV/comments/1xzgyhi/magisk_module_onn_4k_pro_jarvis_v2_full_lossless/) for sharing the module and documenting its use on Jarvis2.

**Media capabilities.** Android reports Dolby Vision, HEVC Main 10, AV1, H.264, and VP9 decoders. HEVC and AV1 advertise HDR10 and HDR10+ profiles. Audio decoders include Dolby Digital, Dolby Digital Plus, AC-4, DTS, DTS-HD, AAC, FLAC, and Opus. HDR output on a TV and Atmos or DTS:X passthrough to a receiver still need playback tests. [Media compatibility](docs/MEDIA_COMPATIBILITY.md) · [Full 1.1.0 release notes](https://github.com/firejackson1/jarvis2-os/releases/tag/v1.1.0)

**Flash at your own risk.** Installing this ROM can erase your data or brick your device. We take no responsibility for bricked devices. If something goes wrong, we’ll try to help, but we can’t promise a fix. [Get help on GitHub](https://github.com/firejackson1/jarvis2-os/issues)

**Unsure about a step?** Give Codex, Claude Code, or Antigravity the [Jarvis2 OS repository link](https://github.com/firejackson1/jarvis2-os) and ask it to walk you through this README one step at a time. Before flashing, check that your model, stock build, and installer results match the guide. If anything differs, stop and ask for help.

## First install from stock · 1.1.0

This procedure is for the **2026 onn 4K Pro (Jarvis2)** with an **already unlocked bootloader** and an unmodified, working **stock build 15640252** on its current slot. Allow for a factory reset: back up your data and have the remote available for setup. Have a verified stock restore set for this exact device before starting. The slots share storage; switching slots is not a rollback procedure.

The signed 1.1.0 vanilla ZIP passed offline signature and partition verification. This active-slot method reached Android Home on hardware with OTA17 on B. A fresh stock-to-1.1.0 install still needs hardware confirmation. HDMI bitstream mode is experimental.

1. **Prepare a Linux computer.** Install Python 3.11 or newer, Git, current Android SDK Platform-Tools (`adb` and `fastboot`), and [payload-dumper-go](https://github.com/ssut/payload-dumper-go/releases). Put the executables on your PATH. Allow at least 4 GiB of free temporary space. Clone the installer and download the **full vanilla release** into the checkout.

   ```sh
   git clone https://github.com/firejackson1/jarvis2-os.git
   cd jarvis2-os
   ZIP=jarvis2-08-12-2026-vanilla-jarvis2.6257c311f0d3.ota20.zip
   curl -fL -o "$ZIP" "https://github.com/firejackson1/jarvis2-os/releases/download/v1.1.0/$ZIP"
   echo "7adc709a0d76e08010769c62a2006c94748d23487b76f8d837afe2f79677b67f  $ZIP" | sha256sum -c -
   ```

2. **Identify the box while stock Android is running.** Enable USB debugging in Developer options, connect a USB data cable, and approve the computer on the TV. Run `adb devices -l`. Set `SERIAL` below to your box’s USB serial. Confirm the three outputs are `jarvis2`, `15640252`, and either `_a` or `_b`. Stop if the model or build differs. The installer cannot establish the stock build from fastbootd alone.

   ```sh
   SERIAL=YOUR_USB_SERIAL
   adb -s "$SERIAL" shell getprop ro.product.device
   adb -s "$SERIAL" shell getprop ro.build.version.incremental
   adb -s "$SERIAL" shell getprop ro.boot.slot_suffix
   ```

3. **Enter userspace fastboot and run the read-only check.** Wait for the fastbootd screen. Confirm the USB serial is listed, then run the installer without write mode. It checks the ZIP, all 16 extracted image hashes, the unlocked state, snapshot status and eight target sizes. The reported slot must match step 2.

   ```sh
   adb -s "$SERIAL" reboot fastboot
   fastboot devices
   python3 tools/first-install-active.py "$ZIP" --serial "$SERIAL"
   ```

4. **Write the release to the current slot.** After preflight succeeds, run the command below. Wait for `Finished flashing slot`. If a write fails, leave the box in fastbootd and resolve the failure or restore the exact stock images before rebooting. Keep the bootloader unlocked.

   ```sh
   python3 tools/first-install-active.py "$ZIP" --serial "$SERIAL" --execute
   fastboot -s "$SERIAL" reboot
   ```

5. **Complete first boot.** If LCARS Recovery reports that Android cannot load, choose **Factory data reset** only when ready to erase apps, accounts and remote pairing. Confirm the reset, then select **Reboot system now** if prompted. Pair the remote and complete TV setup until Home appears.

6. **Verify the installed build.** If you enable USB debugging again and authorize the computer, run the commands below. Expect `jarvis2.6257c311f0d3.ota20`, the slot recorded in step 2, and `1`.

   ```sh
   adb -s "$SERIAL" shell getprop ro.build.version.incremental
   adb -s "$SERIAL" shell getprop ro.boot.slot_suffix
   adb -s "$SERIAL" shell getprop sys.boot_completed
   ```

See [media compatibility](docs/MEDIA_COMPATIBILITY.md) for Dolby Vision, HDR, and surround audio status. See the [documentation index](docs/README.md) for troubleshooting, stock restoration, and build guides.

## Credits and acknowledgments

- **Android TV** — Thanks to [AOSP](https://source.android.com/) and [LineageOS](https://lineageos.org/) contributors for the platform, TV Settings, recovery and Updater.
- **Home screen** — [LeanBitLab’s LTvLauncher](https://github.com/leanbitlab-org/LtvLauncher) builds on [osrosal’s fork](https://github.com/osrosal/flauncher) of [etienn01’s FLauncher](https://gitlab.com/flauncher/flauncher). It uses a subset of Google’s [Material Icons](CREDITS.md#material-icons).
- **HDMI audio** — Spark-NV, kushmint and u/androiduser420 contributed the [passthrough work and documentation](docs/MEDIA_COMPATIBILITY.md#audio-passthrough-credits) that informed our experiments.
- **AirPods** — [LibrePods](https://github.com/librepods-org/librepods) documented the ear-detection packets used as a reference for wear detection.
- **Installation** — [ssut’s payload-dumper-go](https://github.com/ssut/payload-dumper-go) extracts partition images for the first-install tool.

See [project credits, source links and license notices](CREDITS.md).
