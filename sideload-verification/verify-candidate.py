"""Verify the pinned Jarvis2 vanilla sideload candidate on Linux with OpenSSL."""
import argparse
import base64
import hashlib
import os
from pathlib import Path
import subprocess
import tempfile
import zipfile

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('archive', type=Path)
args = parser.parse_args()
here = Path(__file__).resolve().parent
cert = here / 'release-cert.pem'
expected_zip = 'e3358d9afb7fe940dfeb2f634ee5169437fe92de49c07e88b0922265dcc83b14'
expected_cert = '121abf966a99cf77d1fc44ff725fb06cbb39d5e12bccd09d0b576566091bfe46'

def require(ok, message):
    if not ok:
        raise SystemExit(message)

der = subprocess.check_output(['openssl', 'x509', '-in', cert, '-outform', 'DER'])
require(hashlib.sha256(der).hexdigest() == expected_cert, 'Unexpected release certificate')
with args.archive.open('rb') as stream:
    require(hashlib.file_digest(stream, 'sha256').hexdigest() == expected_zip, 'Archive SHA-256 mismatch')
    size = os.fstat(stream.fileno()).st_size
    stream.seek(-6, os.SEEK_END)
    footer = stream.read()
    siglen = int.from_bytes(footer[:2], 'little')
    comment = int.from_bytes(footer[4:], 'little')
    require(footer[2:4] == b'\xff\xff' and 6 < siglen <= comment < size - 2, 'Invalid signature footer')
    stream.seek(-siglen, os.SEEK_END)
    with tempfile.NamedTemporaryFile() as signature:
        signature.write(stream.read(siglen - 6))
        signature.flush()
        stream.seek(0)
        with subprocess.Popen(['openssl', 'cms', '-verify', '-binary', '-inform', 'DER',
                               '-in', signature.name, '-content', '/dev/stdin', '-nointern',
                               '-certfile', cert, '-noverify', '-out', os.devnull],
                              stdin=subprocess.PIPE) as proc:
            remaining = size - comment - 2
            while remaining:
                chunk = stream.read(min(remaining, 1024 * 1024))
                require(chunk, 'Truncated signed region')
                proc.stdin.write(chunk)
                remaining -= len(chunk)
            proc.stdin.close()
            require(proc.wait() == 0, 'Whole-file signature verification failed')
    with zipfile.ZipFile(stream) as package:
        props = dict(line.split('=', 1) for line in package.read('payload_properties.txt').decode().splitlines())
        with package.open('payload.bin') as payload:
            actual = hashlib.file_digest(payload, 'sha256').digest()
        require(base64.b64encode(actual).decode() == props['FILE_HASH'], 'Payload hash mismatch')
        require(package.getinfo('payload.bin').file_size == int(props['FILE_SIZE']), 'Payload size mismatch')
print('Verified candidate identity, release signature, payload size and digest.')
