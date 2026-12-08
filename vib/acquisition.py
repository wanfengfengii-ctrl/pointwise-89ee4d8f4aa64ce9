from contextlib import contextmanager
import os

from .errors import CaptureError
from .layout import MAX_FRAGMENT


class FileCapture:
    """A raw sample spool delivered by the acquisition station."""

    def __init__(self, stream):
        self._stream = stream
        self.size = os.fstat(stream.fileno()).st_size - stream.tell()

    def fragments(self):
        while True:
            block = self._stream.read(MAX_FRAGMENT)
            if not block:
                return
            yield block

    @classmethod
    @contextmanager
    def open(cls, path):
        with open(path, 'rb') as stream:
            if not stream.seekable():
                raise CaptureError('capture spool must be seekable')
            yield cls(stream)
