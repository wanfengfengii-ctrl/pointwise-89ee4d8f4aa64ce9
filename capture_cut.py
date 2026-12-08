import io
import os
from pathlib import Path
import subprocess
import sys

from fixture_data import A, A_BODY
from vib.append import Appender

INTERRUPTED = 73
SCRIPT = Path(__file__).resolve()


class CutFile:
    def __init__(self, stream, allowance):
        self.stream = stream
        self.allowance = allowance

    def __getattr__(self, name):
        return getattr(self.stream, name)

    def write(self, data):
        if self.allowance == 0:
            os._exit(INTERRUPTED)
        count = self.stream.write(data[:self.allowance])
        self.allowance -= count
        return count


def record_a(appender, cut):
    copies = 65536 if cut == 'in-body' else 1
    appender.record(A, len(A_BODY) * copies, (A_BODY for _ in range(copies)))


def start_case(path, cut):
    if cut == 'after-seal':
        with open(path, 'a+b', buffering=0) as stream:
            record_a(Appender(stream), cut)
        return
    model = io.BytesIO()
    record_a(Appender(model), cut)
    full_size = model.tell()
    limit = full_size - 1 if cut == 'before-seal-end' else full_size // 3 + 1
    result = subprocess.run([sys.executable, '-B', str(SCRIPT), str(path), cut, str(limit)],
                            capture_output=True, text=True)
    if result.returncode != INTERRUPTED or path.stat().st_size != limit:
        raise RuntimeError(f'capture cut failed (status {result.returncode}): {result.stderr}')


def child(path, cut, limit):
    with open(path, 'a+b', buffering=0) as stream:
        record_a(Appender(CutFile(stream, int(limit))), cut)


if __name__ == '__main__':
    child(*sys.argv[1:])
