from .append_sink import AppendSink
from .checksum import BatchChecksum
from .fragments import sample_fragments
from .header import BatchHeader
from .layout import EDGE, LIVE_END
from .seal import make_seal
from .volume import prepare_active


class Appender:
    """Recorder for one active volume and one producer at a time."""

    def __init__(self, stream):
        self._sink = AppendSink(stream)
        prepare_active(stream, self._sink)

    def record(self, batch, size, parts):
        header = BatchHeader(batch, size).encode()
        crc = BatchChecksum(header)
        if self._sink.last_byte() != EDGE:
            self._sink.push(EDGE)
        self._sink.push(header)
        for block in sample_fragments(parts, size):
            self._sink.push(block)
            crc.update(block)
        self._sink.push(make_seal(crc.value, LIVE_END))
        self._sink.flush()
