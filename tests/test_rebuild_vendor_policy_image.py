# SPDX-License-Identifier: Apache-2.0
import importlib.util
import io
import os
from pathlib import Path
import tarfile
import tempfile
import unittest
from unittest.mock import patch

TOOL = Path(__file__).resolve().parents[1] / 'tools/rebuild-vendor-policy-image.py'
SPEC = importlib.util.spec_from_file_location('vendor_policy_image', TOOL)
vendor = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(vendor)


class VendorPolicyImageTests(unittest.TestCase):
    def test_archive_keeps_image_metadata_and_replaces_only_policy_contents(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'etc/selinux').mkdir(parents=True)
            target = 'etc/selinux/plat_pub_versioned.cil'
            (root / target).write_bytes(b'stock CIL')
            (root / 'other').write_bytes(b'other contents')
            (root / 'alias').symlink_to('/vendor/other')
            for path in (root, *root.rglob('*')):
                os.utime(path, (1230768000, 1230768000), follow_symlinks=False)

            label = b'u:object_r:vendor_file:s0\0'
            def recorded(mode):
                return {'mode': mode, 'uid': 42, 'gid': 43,
                        'xattrs': {'security.selinux': label.hex()}}

            entries = {'': recorded(0o755), 'alias': recorded(0o644), 'etc': recorded(0o755),
                       'etc/selinux': recorded(0o755), target: recorded(0o640),
                       'other': recorded(0o600)}
            output = io.BytesIO()
            with tarfile.open(fileobj=output, mode='w', format=tarfile.PAX_FORMAT) as archive:
                vendor.write_input_tar(archive, root, entries, b'updated CIL')
            output.seek(0)
            with tarfile.open(fileobj=output, mode='r') as archive:
                alias = archive.getmember('alias')
                self.assertEqual((0o644, 42, 43), (alias.mode, alias.uid, alias.gid))
                self.assertEqual('/vendor/other', alias.linkname)
                self.assertEqual(label, alias.pax_headers['SCHILY.xattr.security.selinux'].encode('ascii'))
                self.assertEqual(1230768000, alias.mtime)
                self.assertEqual(b'updated CIL', archive.extractfile(target).read())
                self.assertEqual(b'other contents', archive.extractfile('other').read())

    def test_erofs_checks_both_reviewed_pairs_and_rejects_mixed_tools(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            fsck, mkfs = root / 'fsck.erofs', root / 'mkfs.erofs'
            fsck.touch()
            mkfs.touch()
            stock = vendor.PIN['filesystem']
            bookworm = stock['debian12']
            for pair in (stock, bookworm):
                with patch.object(vendor.PROFILE, 'digest',
                                  side_effect=[pair['fsck_sha256'], pair['mkfs_sha256']]):
                    self.assertEqual((fsck, mkfs), vendor.reviewed_erofs_tools(fsck, mkfs))
            with patch.object(vendor.PROFILE, 'digest',
                              side_effect=[stock['fsck_sha256'], bookworm['mkfs_sha256']]):
                with self.assertRaisesRegex(ValueError, 'reviewed fsck/mkfs pair'):
                    vendor.reviewed_erofs_tools(fsck, mkfs)

    def test_materialization_rejects_unreviewed_avbtool_before_output(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            avbtool = root / 'tools/external/avb/avbtool.py'
            avbtool.parent.mkdir(parents=True)
            avbtool.write_bytes(b'unreviewed code')
            output = root / 'vendor.img'
            with self.assertRaisesRegex(ValueError, 'AVB tool.*reviewed SHA256'):
                vendor.materialize(root / 'stock.img', root / 'fsck', root / 'mkfs',
                                   output, root / 'tools')
            self.assertFalse(output.exists())

    def test_unrecognized_stock_cil_is_rejected_before_replay(self):
        with self.assertRaisesRegex(ValueError, 'Stock vendor CIL'):
            vendor.replay_policy(b'(allow unrecognized policy (file (read)))\n')


if __name__ == '__main__':
    unittest.main()
