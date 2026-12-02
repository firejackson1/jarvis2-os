# Vanilla recovery sideload candidate

From this directory on Linux with Python 3.11+ and OpenSSL, run `python3 verify-candidate.py /path/to/jarvis2-vanilla-sideload.zip`. Verification is offline and requires no connection to your box.

The tool checks the pinned ZIP identity, whole-file signature and embedded payload. The candidate is an unofficial test build. Hardware sideload and rollback qualification are pending. The repository includes only the public certificate used for verification.

## Starting from stock recovery

An offline test with Android’s recovery verifier rejected the exact candidate ZIP with the stock Jarvis2 OTA certificate store. The same verifier accepted it with the candidate LCARS recovery store, which contains both the stock and project certificates. The project signing certificate’s SHA-256 fingerprint is `121abf966a99cf77d1fc44ff725fb06cbb39d5e12bccd09d0b576566091bfe46`.

Sideloading requires a running recovery that trusts the project key. The recovery image inside the ZIP takes effect only after installation. Bootstrapping that recovery from stock and installing this exact ZIP still require hardware qualification.

## Returning to stock

The candidate LCARS recovery key store passed offline whole-file signature verification for the official US stock OTA (SHA-256 `7d8eeb206b0712db71fc0559ce66e1f9b9e97d7cd7dd9b821880c387d9aa70b2`). Recovery also checks the security patch level before installation. The signed stock `metadata.pb` declares `2026-06-01` and leaves both `downgrade` and `spl_downgrade` false. The preview declares `2026-11-01`. A recovery running the checked LineageOS 21 installer code and reporting that November level rejects the June OTA as a downgrade.

The preview’s `vendor_boot.img` (SHA-256 `c188e956c813c042ba9c9ce1eaa6a49f4e1fa6933a2ba1492214f8e41956066e`) contains a recovery ramdisk whose `prop.default` sets `ro.build.version.security_patch=2026-06-01` and `ro.build.date.utc=1781485397`. These match the stock OTA. If recovery uses those values at runtime, the June-to-June comparison passes this check. Read both properties in the actual recovery session when qualifying rollback. Android Home reports the installed system’s properties.

A return to stock after installing this candidate still requires a hardware-tested procedure. Keep an independent recovery path available during development.

## Slot state after a snapshot merge

Both signed OTA manifests enable Virtual A/B snapshots. When the pinned update engine handles `MergeCompleted`, it asks boot control to mark the other slot unbootable. Record the slot flags before sideload and after merge completion. An old slot cannot serve as the sole rollback plan. The recovery sideload binary contains the completion log message, but the end-to-end first-boot merge on the preview still needs hardware qualification. [Update engine implementation](https://github.com/LineageOS/android_system_update_engine/blob/e2094a19397a14d378c0404e72dad74d98a45632/aosp/cleanup_previous_update_action.cc#L360-L364)

## Replacement build inputs (ota1)

The staged rebuild starts from device revision `148a63dfe989245d725b7a56e660e35faa5c9998` with the `device.mk` change from `eed4c051c071a7a72fc07d60b65d1267cb19449a`. In a clean checkout of the first revision, fetch the latter commit and run `git restore --source=eed4c051c071a7a72fc07d60b65d1267cb19449a -- device.mk`. Verify that `sha256sum device.mk` gives `60748f123818c038bfb79653f3d504cf1c874cc43919ae6b45bcb79aa72ec5d4`.

Use the existing pinned Android checkout and stock inputs. The replacement sets `BUILD_NUMBER=jarvis2.148a63dfe989.ota1`, retains `BUILD_DATETIME=1795601128`, `SOURCE_DATE_EPOCH=1795601128` and `LINEAGE_BUILD_DATE=20261128`, and builds `lineage_jarvis2-ap2a-user`. New image hashes, a signed ZIP and hardware results are pending. The previous package hashes apply only to the withdrawn candidate.

## First-boot care map

For each flavor, use its final raw EROFS partition images, including their AVB footers. Run the [care-map input tool](https://github.com/firejackson1/jarvis2-os/blob/9a8eb31c57bb39947b565151f720dcbbb0b3ef02/tools/care-map-inputs.py) with `dump.erofs` installed, then run the Android host tool `care_map_generator` from the pinned checkout.

```sh
python3 tools/care-map-inputs.py "$IMAGE_DIR" > care_map.txt &&
  care_map_generator care_map.txt care_map.pb
```

For the pinned June US stock OTA, the generated protobuf should match the ZIP entry `care_map.pb` exactly (982 bytes, SHA-256 `f39cfc58689ebdc7e93f4fb91ddf6590e2d0ee3955d04604eff88cbfc675cf35`). The withdrawn preview ZIP omits this entry. Include the newly generated map in the replacement OTA before signing. During hardware qualification, confirm the first-boot verifier reads the corresponding map from `/data/ota_package/care_map.pb` after recovery sideload and any intended factory reset.
