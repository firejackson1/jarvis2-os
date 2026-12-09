# Build and installation evidence

| Check | Verified result |
| --- | --- |
| First install from stock | The active-slot installer reached Android Home on slot B with OTA17, starting from stock build 15640252. A fresh stock-to-1.1.0 install still needs hardware verification. |
| OTA19 package | The full vanilla beta passed offline verification. The [Beta 1 release](https://github.com/firejackson1/jarvis2-os-beta/releases/tag/v1.1.0-beta.1) retains the tested ZIP. |
| 1.1.0 full OTA | Verified both signatures, all 16 extracted partition images, care map and AVB chain. Only system, system_ext and vbmeta_system changed from OTA19. |
| 1.1.0 hardware upgrade | Local update installed OTA20 from OTA19 on slot B. Android Home appeared on slot A, boot completed, and the snapshot merge finished. LCARS Recovery opened on A and exposed USB ADB. After returning to Android, boot completed and Updater displayed Jarvis2 OS 1.1.0. |
| Updater | OTA14 installed through Local update and completed snapshot merge on slot A. See the [beta test record](../development/beta-1/README.md). |
| Stock recovery and rollback | The OEM recovery trust store contained the stock certificate. Sixteen slot A partition backups matched their recorded checksums. See the [restore plan](RESTORE_PLAN.md) before testing rollback. |

For source revisions, build inputs and reproduction results, see the [reproduction guide](CURRENT_REPRODUCTION.md) and [verification manifests](../manifests/).
