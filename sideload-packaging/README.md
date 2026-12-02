# Reconstruct the vanilla Jarvis2 sideload ZIP

Start with the [payload and ZIP reconstruction guide](PAYLOAD.md). It checks the sixteen locally assembled partition images, generates the unsigned Android A/B payload, and reproduces the signed ZIP using the published signatures. Use Python 3.11 or newer and the pinned LineageOS 21 host tools on Linux.

The expected ZIP SHA-256 is `e3358d9afb7fe940dfeb2f634ee5169437fe92de49c07e88b0922265dcc83b14`. A match establishes byte-for-byte reconstruction. Hardware sideload, first boot and rollback of this candidate are pending.

## Maintainer signing procedure

For an independent check of the outer signature, a maintainer with the original release key can run `python3 package.py PAYLOAD ANDROID_TREE PUBLIC_CERT PRIVATE_KEY OUTPUT_ZIP` on the signing host. This takes the verified signed payload and a fresh output filename. Allow room for two copies of the ZIP. The tool checks both the payload and final ZIP hashes.
