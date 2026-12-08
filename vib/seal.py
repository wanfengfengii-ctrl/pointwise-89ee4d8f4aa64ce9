from struct import Struct

_WORD = Struct('<I')


def size_of_seal(ending):
    return _WORD.size + len(ending)


def make_seal(crc, ending):
    return _WORD.pack(crc) + ending


def read_seal(raw, ending):
    if raw[_WORD.size:] != ending:
        return None
    return _WORD.unpack_from(raw)[0]
