from dataclasses import dataclass


@dataclass(frozen=True)
class Summary:
    batch: int
    samples: int
    peak_to_peak: int

    def as_dict(self):
        return {'batch': self.batch, 'samples': self.samples, 'peak_to_peak': self.peak_to_peak}
