from .layout import MAX_FRAGMENT


class VolumeSource:
    """A sequential file handle that can see appends after an empty read."""

    def __init__(self, path, block_size):
        if type(block_size) is not int or not 1 <= block_size <= MAX_FRAGMENT:
            raise ValueError('read size outside 1..65536')
        self._stream = open(path, 'rb', buffering=0)
        self._block_size = block_size

    def read(self):
        return self._stream.read(self._block_size)

    def close(self):
        self._stream.close()
