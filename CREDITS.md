# Jarvis2 OS credits

Jarvis2 OS is an unofficial project. These credits describe the components, research and tools used for version 1.1.0.

## Android and LineageOS

The [Android Open Source Project](https://source.android.com/) provides Android 14 and the recovery framework. [LineageOS](https://lineageos.org/) provides the LineageOS 21 TV base, [TV Settings](https://github.com/LineageOS/android_packages_apps_TvSettings) and [Updater](https://github.com/LineageOS/android_packages_apps_Updater). Jarvis2 OS adapts these projects for the 2026 onn 4K Pro.

## Home screen

The bundled launcher is [LeanBitLab’s LTvLauncher 2026.11.23](https://github.com/leanbitlab-org/LtvLauncher/tree/f9db652edaac2da3ea2e6a1ed220d1396ccea82b). It builds on [osrosal’s FLauncher fork](https://github.com/osrosal/flauncher) and [etienn01’s original FLauncher](https://gitlab.com/flauncher/flauncher). Thanks to all three projects and their contributors.

[Launcher GPLv3 license](https://github.com/leanbitlab-org/LtvLauncher/blob/f9db652edaac2da3ea2e6a1ed220d1396ccea82b/LICENSE) · [Build instructions](docs/LAUNCHER_SOURCE_BUILD.md) · [Source and dependency inventory](manifests/launcher-source-bundle.json)

### Material Icons

Material Icons © 2019 Google LLC. All rights reserved. The launcher uses the [Material Icons font from Flutter’s font archive](https://storage.googleapis.com/flutter_infra_release/flutter/fonts/3012db47f3130e62f7cc0beabff968a33cbec8d8/fonts.zip) under [Creative Commons Attribution 4.0 International](https://creativecommons.org/licenses/by/4.0/). Flutter removed unused icons when building the APK.

## Audio and Bluetooth references

- [Spark-NV](https://github.com/Spark-NV/ONN4k-TrueHD) created the original TrueHD module, kernel helper and Settings overlay.
- [kushmint](https://github.com/kushmint/ONN4k-Lossless-Audio/blob/132a28b2c724eea05a8d5c5f436f672b2bcc7812/README.md#credits) added DTS-HD MA and DTS:X passthrough, fixed TrueHD bypass and added US device support.
- [u/androiduser420](https://www.reddit.com/r/OnnStreamingTV/comments/1xzgyhi/magisk_module_onn_4k_pro_jarvis_v2_full_lossless/) shared the module and documented supported formats on US and Canadian units.
- [LibrePods contributors](https://github.com/librepods-org/librepods) provided the [ear-detection packet reference](https://github.com/librepods-org/librepods/blob/89356c08cea3db0b6b54792d9329d09a87cc85fa/android/app/src/main/java/me/kavishdevar/librepods/data/Packets.kt#L90-L110) used in [Jarvis2 wear detection](apps/RemoteSettings/src/app/jarvis2/remote/WearState.java).

The HDMI work informed early experiments. Version 1.1.0 uses Android’s automatic surround mode and does not bundle the Magisk module. See [media compatibility](docs/MEDIA_COMPATIBILITY.md) for playback limits.

## Installation tools

The [first-install tool](tools/first-install-active.py) uses [payload-dumper-go by ssut and contributors](https://github.com/ssut/payload-dumper-go) to extract OTA images. The installer runs on the user’s computer alongside Android SDK Platform-Tools.

## Notices and source records

[Project notice](NOTICE) · [Component licenses](docs/LICENSING.md) · [Userspace notices](docs/USERSPACE_NOTICES.md) · [Kernel sources](docs/KERNEL_SOURCE_PROVENANCE.md) · [1.1.0 attribution check](docs/DEVELOPMENT.md#110-attribution-check)
