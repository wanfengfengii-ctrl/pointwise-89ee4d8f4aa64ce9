from .amplitude import Amplitude
from .checksum import BatchChecksum
from .errors import HeaderError
from .header import BatchHeader, HEADER_SIZE
from .layout import EDGE, LIVE_END
from .seal import read_seal, size_of_seal
from .summary import Summary

SEAL_SIZE = size_of_seal(LIVE_END)
_SKIP = object()


class LiveReader:
    """Recover whole V2 batches from a volume still being appended to.

    A batch is published only when its full frame (start marker, legal
    header, declared body and matching seal) can be read. A frame whose
    declared end has not arrived yet parks; if another start marker with a
    complete frame shows up before that declared end, the parked frame is
    known to be truncated and is abandoned so later good batches survive.
    Damaged frames are skipped; scanning resumes at the next marker.
    """

    def __init__(self, source, start):
        self._source = source
        self._scan_pos = start
        self._buffer = b''
        self._buffer_start = start
        self._parked = None

    def _exact(self, offset, width):
        """Read exactly width bytes when the file already holds them."""
        pieces = []
        remaining = width
        while remaining:
            block = self._source.read_at(offset, remaining)
            if not block:
                return None
            pieces.append(block)
            offset += len(block)
            remaining -= len(block)
        return b''.join(pieces)

    def poll(self):
        rows = []
        end = self._source.size()
        while True:
            if self._parked is not None:
                marker, verifiable = self._rescue_parked(end)
                if marker is None:
                    return rows
                self._parked = None
            else:
                marker = self._next_marker(end)
                if marker is None:
                    return rows
                verifiable = False
            outcome = self._try_candidate(marker, end)
            if outcome is _SKIP:
                continue
            if outcome is not None:
                rows.append(outcome)
                continue
            if verifiable:
                # A fully readable frame still failed: it was damaged.
                continue
            # Declared frame runs past EOF. Park it, then look for a later
            # complete marker that proves this frame was actually truncated.
            self._parked = marker
            rescued, can_verify = self._rescue_parked(end)
            if rescued is None:
                return rows
            self._parked = None
            if can_verify:
                outcome = self._try_candidate(rescued, end)
                if outcome is None:
                    self._parked = rescued
                    return rows
                if outcome is not _SKIP:
                    rows.append(outcome)

    def _rescue_parked(self, end):
        """Return (next marker, verifiable) or (None, False) to keep waiting."""
        parked = self._parked
        raw_header = self._exact(parked + 1, HEADER_SIZE)
        if raw_header is None:
            return None, False
        try:
            header = BatchHeader.decode(raw_header)
        except HeaderError:
            self._restart_scan(parked + 1)
            return self._next_marker(end), False
        frame_end = parked + 1 + HEADER_SIZE + header.size + SEAL_SIZE
        if frame_end <= end:
            # The parked span is fully on disk; verify it in place.
            return parked, True
        # Any complete frame starting before the parked frame's declared end
        # proves the parked frame was truncated. Walk past other partial
        # frames until a complete one (or the readable region) is reached.
        while True:
            marker = self._next_marker(frame_end)
            if marker is None:
                return None, False
            if self._is_complete(marker, end):
                return marker, True

    def _is_complete(self, marker, end):
        raw_header = self._exact(marker + 1, HEADER_SIZE)
        if raw_header is None:
            return False
        try:
            header = BatchHeader.decode(raw_header)
        except HeaderError:
            return True
        return marker + 1 + HEADER_SIZE + header.size + SEAL_SIZE <= end

    def _next_marker(self, bound):
        while self._scan_pos < bound:
            if not self._buffer:
                self._buffer = self._source.read_at(self._scan_pos)
                self._buffer_start = self._scan_pos
                if not self._buffer:
                    return None
            index = self._buffer.find(EDGE)
            if index >= 0:
                marker = self._buffer_start + index
                if marker >= bound:
                    return None
                self._advance_scan(marker + 1)
                return marker
            self._advance_scan(self._buffer_start + len(self._buffer))
        return None

    def _advance_scan(self, position):
        self._scan_pos = position
        if self._buffer:
            skip = position - self._buffer_start
            if skip >= len(self._buffer):
                self._buffer = b''
            elif skip > 0:
                self._buffer = self._buffer[skip:]
                self._buffer_start = position

    def _restart_scan(self, position):
        self._scan_pos = position
        self._buffer = b''
        self._buffer_start = position

    def _try_candidate(self, marker, end):
        """Return a Summary, _SKIP, or None when the frame is still partial."""
        raw_header = self._exact(marker + 1, HEADER_SIZE)
        if raw_header is None:
            return None
        try:
            header = BatchHeader.decode(raw_header)
        except HeaderError:
            self._restart_scan(marker + 1)
            return _SKIP
        frame_end = marker + 1 + HEADER_SIZE + header.size + SEAL_SIZE
        if frame_end > end:
            return None
        raw_seal = self._exact(marker + 1 + HEADER_SIZE + header.size, SEAL_SIZE)
        crc = read_seal(raw_seal, LIVE_END)
        if crc is None:
            self._restart_scan(marker + 1)
            return _SKIP
        checksum = BatchChecksum(raw_header)
        amplitude = Amplitude()
        offset = marker + 1 + HEADER_SIZE
        remaining = header.size
        while remaining:
            block = self._source.read_at(offset, remaining)
            checksum.update(block)
            amplitude.extend(block)
            offset += len(block)
            remaining -= len(block)
        result = None
        if checksum.value == crc and amplitude.count == header.size // 2:
            result = Summary(header.batch, amplitude.count, amplitude.span)
        self._restart_scan(frame_end)
        return result if result is not None else _SKIP
