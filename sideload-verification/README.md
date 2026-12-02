# Vanilla recovery sideload candidate

From this directory on Linux with Python 3.11+ and OpenSSL, run `python3 verify-candidate.py /path/to/jarvis2-vanilla-sideload.zip`. Verification is offline and requires no connection to your box.

The tool checks the pinned ZIP identity, whole-file signature and embedded payload. The candidate is an unofficial test build. Hardware sideload and rollback qualification are pending. The repository includes only the public certificate used for verification.

## Starting from stock recovery

An offline test with Android’s recovery verifier rejected the exact candidate ZIP with the stock Jarvis2 OTA certificate store. The same verifier accepted it with the candidate LCARS recovery store, which contains both the stock and project certificates. The project signing certificate’s SHA-256 fingerprint is `121abf966a99cf77d1fc44ff725fb06cbb39d5e12bccd09d0b576566091bfe46`.

Sideloading requires a running recovery that trusts the project key. The recovery image inside the ZIP takes effect only after installation. Bootstrapping that recovery from stock and installing this exact ZIP still require hardware qualification.
