# Release checklist

- [ ] Pin source revisions, tool versions and stock inputs. Rebuild from a clean checkout and record any differences. [Build guide](BUILD.md)
- [ ] Check redistribution rights, notices and corresponding source for every bundled component. [Licensing](LICENSING.md)
- [ ] Run `tools/test-host.sh`. Audit the public source and extracted images for credentials, debugging keys and device-specific data.
- [ ] Verify the full OTA signature, payload signature, partition hashes and AVB chain. Record the ZIP SHA-256. [Packaging](FULL_OTA_PACKAGING.md) · [Signing](RELEASE_SIGNING.md)
- [ ] Test installation from the documented stock build, fresh setup, Android Home after reboot, and recovery access. Record the tested slot and build. [Installation guide](../README.md)
- [ ] Test a data-preserving update from the previous supported release and verify snapshot merge, installed version and boot completion.
- [ ] Test restoration with verified stock images. [Restore plan](RESTORE_PLAN.md)
- [ ] Match the version, release date (DD-MM-YYYY), channel, signed timestamp and ZIP checksum across the Updater, feed and GitHub release. Promote the exact tested ZIP and verify an updated device is not offered the same build again.
- [ ] Publish the supported device, installation instructions, verified results and [known issues](KNOWN_ISSUES.md).
- [ ] Include a plain-text `## Changes` section in the GitHub release notes. Summarize changes since the previous release on that channel and label experimental features. Verify the TV Updater’s Release notes view against the published feed.
