from .append_sink import AppendSink
from .checksum import BatchChecksum
from .fragments import sample_fragments
from .header import BatchHeader
from .layout import LIVE_END, LIVE_START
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
        # Always start with the batch marker; never inspect or reuse the
        # previous tail so a resumed batch cannot complete an old seal.
        self._sink.push(LIVE_START)
        self._sink.push(header)
        for block in sample_fragments(parts, size):
            self._sink.push(block)
            crc.update(block)
        self._sink.push(make_seal(crc.value, LIVE_END))
        self._sink.flush()
