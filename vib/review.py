from .legacy import ClosedReader
from .live import LiveReader
from .source import VolumeSource
from .volume import VOLUME_HEADER_SIZE, VolumeKind


class ReviewCursor:
    def __init__(self, path, chunk_size=65536):
        self._source = VolumeSource(path, chunk_size)
        self._prefix = bytearray()
        self._reader = None

    def poll(self):
        if self._reader is not None:
            return self._reader.poll()
        while len(self._prefix) < VOLUME_HEADER_SIZE:
            block = self._source.read_at(len(self._prefix),
                                         VOLUME_HEADER_SIZE - len(self._prefix))
            if not block:
                return []
            self._prefix.extend(block)
        kind = VolumeKind.identify(bytes(self._prefix))
        self._reader = LiveReader(self._source, VOLUME_HEADER_SIZE) \
            if kind is VolumeKind.ACTIVE \
            else ClosedReader(self._source, VOLUME_HEADER_SIZE)
        return self._reader.poll()

    def close(self):
        self._source.close()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, traceback):
        self.close()
