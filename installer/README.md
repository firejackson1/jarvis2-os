# Jarvis2 slot A installer source and offline tests

This kit accompanies the unofficial custom-animation candidate with archive SHA-256
`863cd2873b6b6872203d31e31a19ff23c5eb59f19bd414d56613f6d01f5700a9`.
It contains the exact writer and planner used for the recorded incremental slot A upgrade.

From this directory on Linux with Python 3.11 or newer, verify the extracted files
and exercise the writer against temporary file-backed partitions:

```sh
sha256sum -c SHA256SUMS
python3 -B -m unittest discover -v -s tests
python3 -B tools/install-candidate.py --help
```

The tests cover interrupted writes, resume, restore, and refusal when the partition
mapping or the other prerequisites change. On Jarvis2 the recorded installation
changed Product and vbmeta, verified all eight target partitions and booted Android.
A physical restore of this candidate has yet to be demonstrated.

For hardware qualification, prepare the eight candidate images using the separate
preflight bundle. A live run also requires a fresh capture of the target's layout,
an independently verified backup of its original images, a compatible guarded
RAM recovery, pinned host tools and transition proofs bound to that capture.
Never reuse another box's capture, journal or backup. This kit is for offline
rehearsal until the hardware rollback procedure is qualified.
