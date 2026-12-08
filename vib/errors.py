class CaptureError(ValueError):
    """The sample source disagrees with its capture declaration."""


class VolumeError(ValueError):
    """The volume cannot be opened for the requested operation."""


class HeaderError(ValueError):
    """A batch header is outside the supported recording format."""
