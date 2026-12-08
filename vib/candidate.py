from .amplitude import Amplitude
from .checksum import BatchChecksum
from .header import BatchHeader
from .summary import Summary


class Candidate:
    """Private statistics for a batch that has yet to qualify for publication."""

    def __init__(self, raw_header):
        self.header = BatchHeader.decode(raw_header)
        self.remaining = self.header.size
        self._crc = BatchChecksum(raw_header)
        self._amplitude = Amplitude()

    def consume(self, block, offset):
        count = min(self.remaining, len(block) - offset)
        end = offset + count
        piece = block[offset:end]
        self._crc.update(piece)
        self._amplitude.extend(piece)
        self.remaining -= count
        return end

    def qualify(self, crc):
        if self.remaining or self._crc.value != crc:
            return None
        return Summary(self.header.batch, self._amplitude.count, self._amplitude.span)
