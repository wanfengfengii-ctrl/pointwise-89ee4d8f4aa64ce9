from zlib import crc32


class BatchChecksum:
    def __init__(self, header):
        self.value = crc32(header)

    def update(self, data):
        self.value = crc32(data, self.value)
