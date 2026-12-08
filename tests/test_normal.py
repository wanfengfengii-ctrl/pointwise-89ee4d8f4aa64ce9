from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from fixture_data import A, A_BODY, A_RESULT, B, B_BODY, B_RESULT, LEGACY, LEGACY_RESULTS
from vib.append import Appender
from vib.errors import CaptureError, VolumeError
from vib.inspection import above_limit
from vib.review import ReviewCursor


class NormalTest(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / 'station.vib'

    def test_ordinary_records_while_open(self):
        with open(self.path, 'a+b', buffering=0) as stream:
            appender = Appender(stream)
            with ReviewCursor(self.path, 1) as cursor:
                self.assertEqual([], cursor.poll())
                appender.record(A, len(A_BODY), [A_BODY[:1], b'', A_BODY[1:]])
                first = cursor.poll()
                self.assertEqual([A_RESULT], [row.as_dict() for row in first])
                self.assertEqual([A], above_limit(first, 14))
                appender.record(B, len(B_BODY), [B_BODY])
                self.assertEqual([B_RESULT], [row.as_dict() for row in cursor.poll()])
                self.assertEqual([], cursor.poll())
        with ReviewCursor(self.path, 19) as reopened:
            self.assertEqual([A_RESULT, B_RESULT], [row.as_dict() for row in reopened.poll()])

    def test_legacy_closed_volume(self):
        self.path.write_bytes(LEGACY)
        with ReviewCursor(self.path, 2) as cursor:
            self.assertEqual(LEGACY_RESULTS, [row.as_dict() for row in cursor.poll()])
            self.assertEqual([], cursor.poll())
        with open(self.path, 'a+b', buffering=0) as stream:
            with self.assertRaises(VolumeError):
                Appender(stream)
        self.assertEqual(LEGACY, self.path.read_bytes())

    def test_short_capture_remains_unpublished(self):
        with open(self.path, 'a+b', buffering=0) as stream:
            with self.assertRaises(CaptureError):
                Appender(stream).record(A, len(A_BODY), [A_BODY[:1]])
            with ReviewCursor(self.path, 2) as cursor:
                self.assertEqual([], cursor.poll())
