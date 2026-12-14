# Build and installation evidence

| Check | Verified result |
| --- | --- |
| First install from stock | The active-slot installer reached Android Home on slot B with OTA17, starting from stock build 15640252. A fresh stock-to-1.1.0 install still needs hardware verification. |
| OTA19 package | The full vanilla beta passed offline verification. The [Beta 1 release](https://github.com/firejackson1/jarvis2-os-beta/releases/tag/v1.1.0-beta.1) retains the tested ZIP. |
| 1.1.0 full OTA | Verified both signatures, all 16 extracted partition images, care map and AVB chain. Only system, system_ext and vbmeta_system changed from OTA19. |
| HDMI audio | The upstream README at [revision 132a28b](https://github.com/kushmint/ONN4k-Lossless-Audio/blob/132a28b2c724eea05a8d5c5f436f672b2bcc7812/README.md#credits) matched the copy used for [early passthrough experiments](MEDIA_COMPATIBILITY.md#audio-passthrough-credits). The OTA17, OTA19 and OTA20 installer manifests list identical hashes for vendor, vendor_dlkm and odm across all three builds. |
| 1.1.0 hardware upgrade | Local update installed OTA20 from OTA19 on slot B. Android Home appeared on slot A, boot completed, and the snapshot merge finished. LCARS Recovery opened on A and exposed USB ADB. After returning to Android, boot completed and Updater displayed Jarvis2 OS 1.1.0. |
| Updater | OTA14 installed through Local update and completed snapshot merge on slot A. See the [beta test record](../development/beta-1/README.md). |
| Stock recovery and rollback | The OEM recovery trust store contained the stock certificate. Sixteen slot A partition backups matched their recorded checksums. See the [restore plan](RESTORE_PLAN.md) before testing rollback. |

For source revisions, build inputs and reproduction results, see the [reproduction guide](CURRENT_REPRODUCTION.md) and [verification manifests](../manifests/).

The TV release-notes change replayed cleanly with all five Updater patches against the LineageOS 21 Updater source. The feed publisher regression checked that the release’s Changes section reaches the beta feed and excludes the verification section. TV rendering remains to be tested in a build containing the patch.

## 1.1.0 attribution check

The [published OTA20 ZIP](https://github.com/firejackson1/jarvis2-os/releases/tag/v1.1.0) matched SHA-256 `7adc709a0d76e08010769c62a2006c94748d23487b76f8d837afe2f79677b67f`. The extracted product, system, system_ext and vendor images matched the [installer hashes](../tools/ota20-first-install.sha256). The LTvLauncher APK matched the [pinned build](../manifests/launcher-inputs.json). [LeanBitLab’s credits](https://github.com/leanbitlab-org/LtvLauncher/blob/f9db652edaac2da3ea2e6a1ed220d1396ccea82b/README.md#credits-and-license) identify osrosal’s fork and etienn01’s original FLauncher.

The product notice includes GPLv3 and launcher dependency notices. The APK contains an 18,576-byte subset of Google’s Material Icons font. The [pinned Flutter archive](../manifests/launcher-source-bundle.json) and its font license matched their recorded hashes. The license is [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Its URL was absent from the launcher’s Flutter notices and the four partition NOTICE files checked. The [build guide](LAUNCHER_SOURCE_BUILD.md) records the font credit and subsetting. The GitHub release lists the OTA and checksums as assets, with no separate launcher source or notice bundle.
