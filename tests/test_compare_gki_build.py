# SPDX-License-Identifier: Apache-2.0
import importlib.util
from pathlib import Path
import struct
import tempfile
import unittest

TOOL = Path(__file__).resolve().parents[1] / 'tools/compare-gki-build.py'
SPEC = importlib.util.spec_from_file_location('gki_comparator', TOOL)
comparator = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(comparator)


class KernelComparisonTests(unittest.TestCase):
    def test_rejects_certificate_size_symbol_outside_the_image(self):
        image = b'0' * 32
        symbols = ('00001000 T _text\n00001004 R system_certificate_list\n'
                   '00001008 R __cert_list_end\n00001020 R system_certificate_list_size\n')
        with self.assertRaisesRegex(ValueError, 'Certificate span'):
            comparator.certificate_span(image, symbols)

    def test_certificate_only_requires_every_other_decoded_byte_to_match(self):
        reference = b'head' + b'cert' + struct.pack('<Q', 4) + b'tail'
        changed_certificate = b'head' + b'new!' + reference[8:]
        changed_elsewhere = b'Head' + changed_certificate[4:]
        self.assertEqual((True, 0),
                         comparator.certificate_only(reference, changed_certificate, (4, 8), (4, 8)))
        self.assertEqual((False, 1),
                         comparator.certificate_only(reference, changed_elsewhere, (4, 8), (4, 8)))
        self.assertEqual((False, None),
                         comparator.certificate_only(reference, changed_certificate, (4, 8), (5, 9)))
        self.assertEqual((False, 0), comparator.certificate_only(reference, reference, (4, 8), (4, 8)))

    def test_compressed_pair_mismatch_is_rejected_before_comparison(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            decoder = root / 'decoder'
            decoder.write_text('#!/bin/sh\nexec cat "$4"\n')
            decoder.chmod(0o700)
            image = root / 'Image.lz4'
            image.write_bytes(b'expected kernel')
            comparator.verify_compression(b'expected kernel', image, decoder)
            for wrong in (b'other kernel', b'expected kernel with extra bytes'):
                image.write_bytes(wrong)
                with self.assertRaisesRegex(ValueError, 'Compressed kernel does not match'):
                    comparator.verify_compression(b'expected kernel', image, decoder)


if __name__ == '__main__':
    unittest.main()
