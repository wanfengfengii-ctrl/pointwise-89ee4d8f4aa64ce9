import os


class AppendSink:
    """Append to a seekable binary stream, including streams with short writes."""

    def __init__(self, stream):
        self._stream = stream

    def last_byte(self):
        end = self._stream.seek(0, os.SEEK_END)
        if not end:
            return b''
        self._stream.seek(end - 1)
        return self._stream.read(1)

    def push(self, data):
        view = memoryview(data)
        self._stream.seek(0, os.SEEK_END)
        while view:
            count = self._stream.write(view)
            if count is None or not 0 < count <= len(view):
                raise OSError('append made no progress')
            view = view[count:]

    def flush(self):
        self._stream.flush()
