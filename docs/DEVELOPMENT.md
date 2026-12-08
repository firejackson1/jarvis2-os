# Build and installation evidence

| Check | Verified result |
| --- | --- |
| First install from stock | The active-slot installer reached Android Home on slot B with OTA17, starting from stock build 15640252. A fresh stock-to-OTA19 install still needs hardware verification. |
| OTA19 package | The full vanilla beta passed offline verification. The [installation guide](../README.md) identifies the package, SHA-256 and expected build. |
| Updater | OTA14 installed through Local update and completed snapshot merge on slot A. See the [beta test record](../development/beta-1/README.md). |
| Stock recovery and rollback | The OEM recovery trust store contained the stock certificate. Sixteen slot A partition backups matched their recorded checksums. See the [restore plan](RESTORE_PLAN.md) before testing rollback. |

For source revisions, build inputs and reproduction results, see the [reproduction guide](CURRENT_REPRODUCTION.md) and [verification manifests](../manifests/).
