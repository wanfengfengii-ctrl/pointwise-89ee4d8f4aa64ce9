from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from incident import expected, run_case


class RecoveryTest(unittest.TestCase):
    def check_case(self, cut, chunk_size, damage=None):
        with TemporaryDirectory() as folder:
            result = run_case(Path(folder) / 'station.vib', cut, chunk_size, damage)
        self.assertEqual(expected(cut), result)

    def test_incomplete_seal(self):
        for width in (1, 3, 65536):
            with self.subTest(width=width):
                self.check_case('before-seal-end', width)

    def test_incomplete_samples(self):
        self.check_case('in-body', 7)

    def test_bad_batch_after_completed_seal(self):
        for damage in ('magic', 'length', 'reserved', 'crc'):
            with self.subTest(damage=damage):
                self.check_case('after-seal', 1, damage)
