import struct


class Amplitude:
    """Streaming signed little-endian 16-bit min/max in original scale."""

    def __init__(self):
        self.count = 0
        self.low = None
        self.high = None
        self._carry = b''

    def extend(self, data):
        view = memoryview(data)
        if self._carry:
            if not view:
                return
            pair = struct.unpack('<h', self._carry + bytes(view[:1]))[0]
            self._record(pair)
            self._carry = b''
            view = view[1:]
        aligned = len(view) - (len(view) & 1)
        for value in view[:aligned].cast('h'):
            self._record(value)
        if aligned < len(view):
            self._carry = bytes(view[aligned:])

    def _record(self, value):
        self.count += 1
        if self.low is None:
            self.low = self.high = value
        else:
            if value < self.low:
                self.low = value
            if value > self.high:
                self.high = value

    @property
    def span(self):
        if self.low is None:
            return 0
        return self.high - self.low
