# Reconstruct the vanilla Jarvis2 sideload ZIP

Start with the [payload and ZIP reconstruction guide](PAYLOAD.md). It checks the sixteen locally assembled partition images, generates the unsigned Android A/B payload, and reproduces the signed ZIP using the published signatures. Use Python 3.11 or newer and the pinned LineageOS 21 host tools on Linux.

The expected ZIP SHA-256 is `5060d8b8338c3e1ec53f97837ed20e8a8bb84b2c5bbeb7fe2cdb36d326b26d3d`. A match establishes byte-for-byte reconstruction. Hardware sideload, first boot and rollback of this candidate are pending.

## Maintainer signing procedure

For an independent check of the outer signature, a maintainer with the original release key can run `python3 package.py PAYLOAD ANDROID_TREE PUBLIC_CERT PRIVATE_KEY OUTPUT_ZIP` on the signing host. This takes the verified signed payload and a fresh output filename. Allow room for two copies of the ZIP. The tool checks both the payload and final ZIP hashes.
