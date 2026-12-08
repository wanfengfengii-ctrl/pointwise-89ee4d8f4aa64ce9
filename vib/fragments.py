from .errors import CaptureError
from .layout import MAX_FRAGMENT


def sample_fragments(parts, declared_size):
    remaining = declared_size
    for part in parts:
        view = memoryview(part).cast('B')
        if len(view) > remaining:
            raise CaptureError('capture longer than declared')
        remaining -= len(view)
        for offset in range(0, len(view), MAX_FRAGMENT):
            yield view[offset:offset + MAX_FRAGMENT]
    if remaining:
        raise CaptureError('capture shorter than declared')
