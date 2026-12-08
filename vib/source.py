from .layout import MAX_FRAGMENT


class VolumeSource:
    """Random-access read view of a volume that keeps receiving appends."""

    def __init__(self, path, block_size):
        if type(block_size) is not int or not 1 <= block_size <= MAX_FRAGMENT:
            raise ValueError('read size outside 1..65536')
        self._stream = open(path, 'rb', buffering=0)
        self._block_size = block_size

    @property
    def block_size(self):
        return self._block_size

    def size(self):
        return self._stream.seek(0, 2)

    def read_at(self, offset, count=None):
        if count is None:
            count = self._block_size
        self._stream.seek(offset)
        return self._stream.read(min(count, self._block_size))

    def close(self):
        self._stream.close()
