LIVE_VOLUME = b'VIB2\r\n'
CLOSED_VOLUME = b'VIB1\r\n'
BATCH_MAGIC = b'VB'
EDGE = b'\x7e'
# In-service (V2) framing: every batch starts with START and ends with END.
# The two markers are disjoint, so bytes appended for a new batch can never
# complete the seal of a batch interrupted before its own END.
LIVE_START = EDGE
LIVE_END = b'\xa4\x59\x0d'
CLOSED_END = b'\xc3\x5a\x0d'
MAX_BODY = 128 * 1024 * 1024
MAX_FRAGMENT = 64 * 1024
