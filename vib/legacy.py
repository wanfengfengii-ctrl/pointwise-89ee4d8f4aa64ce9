from .amplitude import Amplitude
from .checksum import BatchChecksum
from .errors import HeaderError
from .header import BatchHeader, HEADER_SIZE
from .layout import CLOSED_END
from .seal import read_seal, size_of_seal
from .summary import Summary

SEAL_SIZE = size_of_seal(CLOSED_END)


class ClosedReader:
    """Read batches in a read-only V1 handover volume, frame by frame."""

    def __init__(self, source, start):
        self._source = source
        self._pos = start

    def poll(self):
        rows = []
        end = self._source.size()
        while self._pos + HEADER_SIZE + SEAL_SIZE <= end:
            raw_header = self._read_exact(self._pos, HEADER_SIZE)
            try:
                header = BatchHeader.decode(raw_header)
            except HeaderError:
                break
            frame_end = self._pos + HEADER_SIZE + header.size + SEAL_SIZE
            if frame_end > end:
                break
            checksum = BatchChecksum(raw_header)
            amplitude = Amplitude()
            offset = self._pos + HEADER_SIZE
            remaining = header.size
            while remaining:
                block = self._source.read_at(offset, remaining)
                checksum.update(block)
                amplitude.extend(block)
                offset += len(block)
                remaining -= len(block)
            raw_seal = self._read_exact(self._pos + HEADER_SIZE + header.size, SEAL_SIZE)
            crc = read_seal(raw_seal, CLOSED_END)
            if crc is not None and checksum.value == crc:
                rows.append(Summary(header.batch, amplitude.count, amplitude.span))
            self._pos = frame_end
        return rows

    def _read_exact(self, offset, width):
        pieces = []
        remaining = width
        while remaining:
            block = self._source.read_at(offset, remaining)
            if not block:
                break
            pieces.append(block)
            offset += len(block)
            remaining -= len(block)
        return b''.join(pieces)
