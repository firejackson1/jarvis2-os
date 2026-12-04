# Jarvis2 OS 1.0.0 Beta 1 development archive

These source changes and checksums document the private vanilla test candidates. This directory is not an install guide or a downloadable ROM. The source patches target the LineageOS 21 Updater and Android TV Settings. The hidden Refresh gesture selects the beta GitHub feed. The numbered beta label uses the build properties `ro.jarvis2.version=1.0.0` and `ro.jarvis2.beta=1`. For OTA13 the existing TV Settings reads the label from the signed build display ID. The included Settings patch supports future builds that supply the two properties separately.

| Internal build | Signed ZIP SHA-256 |
| --- | --- |
| OTA12 | `788f46f5be8873bb89629879e7f864396a022368d5aadc3b0dfaccb4058411c0` |
| OTA13 | `f9252994a10a4cc279e8d642c62c5877ba20339329facc01608fd713c080c83e` |

Both ZIPs passed offline verification of all 16 partition images. These are development receipts. Public installation and binary redistribution review remain separate.

OTA13 was sideloaded on the project test unit. Android completed boot on slot B with SELinux enforcing. Update engine reported the snapshot merge completed. The live Settings → System → About screen showed “Jarvis2 OS 1.0.0 Beta 1 · AP2A.240905.003” under Android TV OS build.

On OTA13, the system-image Updater downloaded both public GitHub vanilla feed lists. The beta selection survived an app process restart. Switching beta off fetched the stable feed again. Both lists were empty during this test. An OTA ZIP download and install from GitHub remains unverified. About shows the beta version, but the Updater header still shows only the platform version and build date.

## Beta 2 on-device verification

OTA14 was installed through the TV Updater’s Local update option. After reboot, slot A completed the snapshot merge. The bundled Updater displayed “Jarvis2 OS 1.0.0 Beta 2”, “LineageOS 21 · Android 14”, and “03-12-2026”. Enabling beta updates fetched the beta feed, and disabling it fetched the stable feed. Both lists were empty at test time. A GitHub-hosted ZIP installation remains untested.

Tested ZIP SHA-256 `51186deaa3811f66d57647e85349e7b2a1daf73369392efd9d9f8d01a656d2ad`.
