# Jarvis2 OS development

- This is an unofficial LineageOS-based developer preview project.
- Preserve slot B. Do not flash, switch slots, wipe userdata, reboot the box,
  or interrupt the owner's desktop VM without authorization for that action.
- Existing device trust/settings are not a release baseline. Never copy ADB keys,
  private signing keys, credentials, firmware, vendor binaries or owner state here.
- Keep earlier experiments outside this repository intact. Build offline first.
- Run tools/test-host.sh and record actual evidence in docs/DEVELOPMENT.md.
- Generated APKs/images belong outside the tracked tree, never in Git history.
- Do not include experimental lossless-derived code/binaries without a verified
  redistribution license. Credit alone does not grant distribution permission.
- Maintain exact source/build provenance and a tested rollback path. Do not call
  a public image ready until installation, fresh boot and recovery are verified.
- The owner has authorized progress toward public release; no official LineageOS
  acceptance is required. Do not claim official status or upstream support.

## Jarvis2 release versioning

- Start public stable releases at `1.0.0`. Use major.minor.patch for the Jarvis2 OS version. Number successive beta candidates for the same version `Beta 1`, `Beta 2`, and so on.
- Show the Jarvis2 OS version and release date (DD-MM-YYYY) in the TV updater and GitHub release listing. The installed version and available download must be distinguishable. Keep LineageOS 21 as the platform version and OTA sequence numbers as internal build identifiers.
- Use the signed build timestamp for update ordering and downgrade protection. A beta-to-stable promotion reuses the exact tested ZIP and SHA-256. Change the channel listing and display label at promotion; keep the signed build identity intact. A device already on that ZIP should report no new update.
- Before publishing, check the displayed version, date, channel, signed timestamp and asset SHA-256 together. Record the evidence in the release checklist.
