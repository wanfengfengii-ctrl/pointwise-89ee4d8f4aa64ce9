from .candidate import Candidate
from .field import Field
from .header import HEADER_SIZE
from .layout import CLOSED_END
from .seal import read_seal, size_of_seal


class ClosedDecoder:
    """Read batches in an already closed V1 volume."""

    def __init__(self):
        self._header = Field(HEADER_SIZE)
        self._seal = Field(size_of_seal(CLOSED_END))
        self._candidate = None

    def feed(self, block):
        rows = []
        offset = 0
        while offset < len(block):
            if self._candidate is None:
                offset, header = self._header.take(block, offset)
                if header is not None:
                    self._candidate = Candidate(header)
            elif self._candidate.remaining:
                offset = self._candidate.consume(block, offset)
            else:
                offset, seal = self._seal.take(block, offset)
                if seal is None:
                    continue
                row = self._candidate.qualify(read_seal(seal, CLOSED_END))
                if row is not None:
                    rows.append(row)
                self._candidate = None
        return rows
