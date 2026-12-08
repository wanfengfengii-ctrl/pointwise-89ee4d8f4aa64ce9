class Field:
    """Collect one fixed-width field without retaining the containing fragment."""

    def __init__(self, width):
        self._width = width
        self._partial = bytearray()

    def take(self, block, offset):
        count = min(self._width - len(self._partial), len(block) - offset)
        end = offset + count
        self._partial.extend(block[offset:end])
        if len(self._partial) < self._width:
            return end, None
        value = bytes(self._partial)
        self._partial.clear()
        return end, value
