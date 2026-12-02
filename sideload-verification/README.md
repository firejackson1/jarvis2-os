# Vanilla recovery sideload candidate

From this directory on Linux with Python 3.11+ and OpenSSL, run `python3 verify-candidate.py /path/to/jarvis2-vanilla-sideload-spl-test.zip`. Verification is offline and requires no connection to your box.

The tool checks the pinned ZIP identity, whole-file signature and embedded payload. The candidate is an unofficial test build. Hardware sideload and rollback qualification are pending. The repository includes only the public certificate used for verification.
