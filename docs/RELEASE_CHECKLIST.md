# Release checklist

- [ ] Pin source revisions, tool versions and stock inputs. Rebuild from a clean checkout and record any differences. [Build guide](BUILD.md)
- [ ] Check redistribution rights, notices and corresponding source for every bundled component. [Licensing](LICENSING.md)
- [ ] For every stable and beta release, compare the final OTA and installer with [CREDITS.md](../CREDITS.md). Credit new contributors, tools and research in the [README](../README.md#credits-and-acknowledgments), verify source and license links, and record any changes to third-party assets. Link the reviewed credits and required source and notice files from the GitHub release.
- [ ] Run `tools/test-host.sh`. Audit the public source and extracted images for credentials, debugging keys and device-specific data.
- [ ] Verify the full OTA signature, payload signature, partition hashes and AVB chain. Record the ZIP SHA-256. [Packaging](FULL_OTA_PACKAGING.md) · [Signing](RELEASE_SIGNING.md)
- [ ] Test installation from the documented stock build, fresh setup, Android Home after reboot, and recovery access. Record the tested slot and build. [Installation guide](../README.md)
- [ ] Test a data-preserving update from the previous supported release and verify snapshot merge, installed version and boot completion.
- [ ] Test restoration with verified stock images. [Restore plan](RESTORE_PLAN.md)
- [ ] Match the version, release date (DD-MM-YYYY), channel, signed timestamp and ZIP checksum across the Updater, feed and GitHub release. Promote the exact tested ZIP and verify an updated device is not offered the same build again.
- [ ] Publish the supported device, installation instructions, verified results and [known issues](KNOWN_ISSUES.md).
- [ ] Before publishing **every stable or beta release on GitHub**, write a nonempty `## Changes` section in the release description. List new features, fixes, and user-visible changes since the previous release on that channel. For a maintenance release, say what was fixed. Mark experimental features and distinguish newly added support from existing capabilities.
- [ ] Update the **What’s new** section at the top of the GitHub README with the release version, channel, feature highlights, and release link. Label beta highlights separately so the current stable release stays easy to find.
- [ ] Generate the Updater feed from that release and check that its notes match the published GitHub entry.
