import struct


class Amplitude:
    def __init__(self):
        self.count = 0
        self.low = self.high = None
        self._carry = b''

    def extend(self, data):
        block = self._carry + bytes(data) if self._carry else data
        count = len(block) // 2
        self._carry = bytes(block[count * 2:])
        if count == 0:
            return
        values = struct.unpack_from(f'<{count}h', block)
        low, high = min(values), max(values)
        self.low = low if self.low is None else min(low, self.low)
        self.high = high if self.high is None else max(high, self.high)
        self.count += count

    @property
    def span(self):
        return self.high - self.low
