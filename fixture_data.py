from struct import pack
from zlib import crc32

A = 71
B = 72
A_BODY = pack('<hhh', -5, 4, 10)
B_BODY = pack('<hhhh', -3, 7, -1, 10)
A_RESULT = {'batch': A, 'samples': 3, 'peak_to_peak': 15}
B_RESULT = {'batch': B, 'samples': 4, 'peak_to_peak': 13}
LEGACY = bytes.fromhex(
    '564942310d0a56420011000000060000009cff32000600e04209d7c35a0d'
    '5642001d0000000800000000000080ff7f0100cbacf366c35a0d'
)
LEGACY_RESULTS = [
    {'batch': 17, 'samples': 3, 'peak_to_peak': 150},
    {'batch': 29, 'samples': 4, 'peak_to_peak': 65535},
]


def damaged_bytes(fault):
    body = pack('<hh', 1, -1)
    magic = b'QB' if fault == 'magic' else b'VB'
    size = 0xffffffff if fault == 'length' else len(body)
    flag = int(fault == 'reserved')
    header = pack('<2sBII', magic, flag, 91, size)
    crc = crc32(header + body) ^ int(fault == 'crc')
    return header + body + pack('<I', crc) + b'\xa4\x59\x7e'
