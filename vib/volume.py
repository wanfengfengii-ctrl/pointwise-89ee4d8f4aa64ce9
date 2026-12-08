from enum import Enum
import os

from .errors import VolumeError
from .layout import CLOSED_VOLUME, LIVE_VOLUME

VOLUME_HEADER_SIZE = len(LIVE_VOLUME)


class VolumeKind(Enum):
    ACTIVE = LIVE_VOLUME
    CLOSED = CLOSED_VOLUME

    @classmethod
    def identify(cls, prefix):
        try:
            return cls(prefix)
        except ValueError as exc:
            raise VolumeError('unrecognized vibration volume') from exc


def prepare_active(stream, sink):
    if stream.seek(0, os.SEEK_END) == 0:
        sink.push(LIVE_VOLUME)
        sink.flush()
    else:
        stream.seek(0)
        if VolumeKind.identify(stream.read(VOLUME_HEADER_SIZE)) is not VolumeKind.ACTIVE:
            raise VolumeError('closed vibration volume is read-only')
    stream.seek(0, os.SEEK_END)
