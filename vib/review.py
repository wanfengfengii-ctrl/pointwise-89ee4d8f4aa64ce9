from .field import Field
from .layout import MAX_FRAGMENT
from .legacy import ClosedDecoder
from .live import LiveDecoder
from .source import VolumeSource
from .volume import VOLUME_HEADER_SIZE, VolumeKind


class ReviewCursor:
    def __init__(self, path, chunk_size=MAX_FRAGMENT):
        self._source = VolumeSource(path, chunk_size)
        self._prefix = Field(VOLUME_HEADER_SIZE)
        self._decoder = None

    def poll(self):
        rows = []
        while True:
            block = self._source.read()
            if not block:
                return rows
            if self._decoder is None:
                end, prefix = self._prefix.take(block, 0)
                if prefix is None:
                    continue
                kind = VolumeKind.identify(prefix)
                self._decoder = LiveDecoder() if kind is VolumeKind.ACTIVE else ClosedDecoder()
                block = block[end:]
            rows.extend(self._decoder.feed(block))

    def close(self):
        self._source.close()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, traceback):
        self.close()
