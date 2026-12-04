# Jarvis2 OS 1.0.0 Beta 1 development archive

These source changes and checksums document the private vanilla test candidates. This directory is not an install guide or a downloadable ROM. The source patches target the LineageOS 21 Updater and Android TV Settings. The hidden Refresh gesture selects the beta GitHub feed. The numbered beta label uses the build properties `ro.jarvis2.version=1.0.0` and `ro.jarvis2.beta=1`. For OTA13 the existing TV Settings reads the label from the signed build display ID. The included Settings patch supports future builds that supply the two properties separately.

| Internal build | Signed ZIP SHA-256 |
| --- | --- |
| OTA12 | `788f46f5be8873bb89629879e7f864396a022368d5aadc3b0dfaccb4058411c0` |
| OTA13 | `f9252994a10a4cc279e8d642c62c5877ba20339329facc01608fd713c080c83e` |

Both ZIPs passed offline verification of all 16 partition images. These are development receipts. Public installation and binary redistribution review remain separate.
