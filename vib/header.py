from dataclasses import dataclass
from struct import Struct

from .errors import HeaderError
from .layout import BATCH_MAGIC, MAX_BODY

_HEADER = Struct('<2sBII')
HEADER_SIZE = _HEADER.size


@dataclass(frozen=True)
class BatchHeader:
    batch: int
    size: int

    def __post_init__(self):
        if type(self.batch) is not int or not 1 <= self.batch <= 0xffffffff:
            raise HeaderError('invalid batch number')
        if type(self.size) is not int or not 2 <= self.size <= MAX_BODY or self.size % 2:
            raise HeaderError('invalid sample byte length')

    def encode(self):
        return _HEADER.pack(BATCH_MAGIC, 0, self.batch, self.size)

    @classmethod
    def decode(cls, raw):
        magic, reserved, batch, size = _HEADER.unpack(raw)
        if magic != BATCH_MAGIC or reserved:
            raise HeaderError('invalid magic or reserved bits')
        return cls(batch, size)
