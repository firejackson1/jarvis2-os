"""Package the verified vanilla payload with Android SignApk, entirely offline."""
import argparse
import base64
import json
import hashlib
from pathlib import Path
import shutil
import subprocess
import tempfile
from zipfile import ZIP_STORED, ZipFile, ZipInfo

parser = argparse.ArgumentParser(description=__doc__)
for name in ('payload', 'android_tree', 'certificate', 'private_key', 'output'):
    parser.add_argument(name, type=Path)
args = parser.parse_args()
root = Path(__file__).resolve().parent
def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()

if digest(args.payload) != 'd63c15b3d64b2469a71c4a1d054397b0e006295be71b3f12ecfa6fe54b3e9376':
    parser.error('Expected the verified vanilla payload')
host = args.android_tree / 'out/host/linux-x86'
java = args.android_tree / 'prebuilts/jdk/jdk17/linux-x86/bin/java'
inputs = json.loads((root / 'metadata-inputs.json').read_text())
with tempfile.TemporaryDirectory(dir=args.output.parent) as tmp:
    root = Path(tmp)
    for name in ('metadata', 'metadata.pb', 'payload_properties.txt'):
        (root / name).write_bytes(base64.b64decode(inputs[name], validate=True))
    unsigned = Path(tmp) / 'unsigned.zip'
    signed = Path(tmp) / 'signed.zip'
    with ZipFile(unsigned, 'x', ZIP_STORED) as archive:
        for path, name in [(root/'metadata', 'META-INF/com/android/metadata'),
                           (args.payload, 'payload.bin'),
                           (root/'payload_properties.txt', 'payload_properties.txt'),
                           (root/'metadata.pb', 'META-INF/com/android/metadata.pb')]:
            entry = ZipInfo(name, (2026, 12, 2, 12, 0, 0))
            with path.open('rb') as src, archive.open(entry, 'w') as dst:
                shutil.copyfileobj(src, dst)
    subprocess.run([java, '-Xmx768m', f'-Djava.library.path={host}/lib64', '-jar',
                    host/'framework/signapk.jar', '-w', args.certificate,
                    args.private_key, unsigned, signed], check=True)
    if digest(signed) != '5060d8b8338c3e1ec53f97837ed20e8a8bb84b2c5bbeb7fe2cdb36d326b26d3d':
        raise ValueError('Signed archive differs from the candidate')
    args.output.hardlink_to(signed)
