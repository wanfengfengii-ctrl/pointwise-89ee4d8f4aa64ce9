from .candidate import Candidate
from .errors import HeaderError
from .field import Field
from .header import HEADER_SIZE
from .layout import EDGE, LIVE_END
from .seal import read_seal, size_of_seal


class LiveDecoder:
    def __init__(self):
        self._started = False
        self._stopped = False
        self._header = Field(HEADER_SIZE)
        self._seal = Field(size_of_seal(LIVE_END))
        self._candidate = None

    def feed(self, block):
        rows = []
        offset = 0
        if block and not self._started:
            self._started = True
            self._stopped = block[0:1] != EDGE
            offset = 1
        while offset < len(block) and not self._stopped:
            if self._candidate is None:
                offset, raw = self._header.take(block, offset)
                if raw is not None:
                    try:
                        self._candidate = Candidate(raw)
                    except HeaderError:
                        self._stopped = True
            elif self._candidate.remaining:
                offset = self._candidate.consume(block, offset)
            else:
                offset, raw = self._seal.take(block, offset)
                if raw is None:
                    continue
                crc = read_seal(raw, LIVE_END)
                if crc is None:
                    self._stopped = True
                else:
                    row = self._candidate.qualify(crc)
                    if row is not None:
                        rows.append(row)
                self._candidate = None
        return rows
