from contextlib import contextmanager
import json
from pathlib import Path
from struct import pack
import subprocess
import sys
from tempfile import TemporaryDirectory
import tracemalloc

from capture_cut import start_case
from fixture_data import B
from incident import dictionaries
from vib.acquisition import FileCapture
from vib.append import Appender
from vib.review import ReviewCursor

BLOCK = 65536
BODY = 64 * 1024 * 1024
BUDGET = 8 * 1024 * 1024


def reply(rows=None):
    print(json.dumps({'rows': rows, 'peak': tracemalloc.get_traced_memory()[1]}), flush=True)


def actor(role, volume, raw):
    tracemalloc.start()
    if role == 'append':
        with open(volume, 'a+b', buffering=0) as stream:
            with FileCapture.open(raw) as capture:
                recorder = Appender(stream)
                for command in sys.stdin:
                    if command.strip() != 'append':
                        raise ValueError('unexpected recorder command')
                    recorder.record(B, capture.size, capture.fragments())
                    reply()
    else:
        with ReviewCursor(volume, BLOCK) as cursor:
            for command in sys.stdin:
                if command.strip() != 'poll':
                    raise ValueError('unexpected review command')
                reply(dictionaries(cursor.poll()))


@contextmanager
def worker(role, volume, raw):
    command = [sys.executable, '-B', str(Path(__file__).resolve()), role, str(volume), str(raw)]
    with subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True) as process:
        try:
            yield process
        finally:
            process.stdin.close()
            if process.wait() != 0:
                raise RuntimeError(f'{role} worker stopped with status {process.returncode}')


def request(process, action):
    process.stdin.write(action + '\n')
    process.stdin.flush()
    answer = process.stdout.readline()
    if not answer:
        raise RuntimeError('worker did not return a measurement')
    return json.loads(answer)


def measure(folder):
    volume, raw = folder / 'station.vib', folder / 'body.raw'
    start_case(volume, 'before-seal-end')
    prefix = volume.read_bytes()
    pattern = pack('<hhhh', -32768, 0, 32767, 1)
    block = pattern * (BLOCK // len(pattern))
    with raw.open('wb') as stream:
        for _ in range(BODY // BLOCK):
            stream.write(block)
    with worker('review', volume, raw) as review:
        first = request(review, 'poll')
        with worker('append', volume, raw) as append:
            writer = request(append, 'append')
            resumed = request(review, 'poll')
            idle = request(review, 'poll')
    with volume.open('rb') as stream:
        kept = stream.read(len(prefix)) == prefix
    return {'initial': first['rows'], 'resumed': resumed['rows'], 'idle': idle['rows'],
            'prefix_kept': kept, 'append_peak': writer['peak'], 'review_peak': idle['peak'],
            'sum_peak': writer['peak'] + idle['peak']}


def main():
    with TemporaryDirectory() as directory:
        result = measure(Path(directory))
    print(json.dumps(result, sort_keys=True))
    expected = [{'batch': B, 'samples': BODY // 2, 'peak_to_peak': 65535}]
    valid = (result['prefix_kept'] and result['initial'] == result['idle'] == []
             and result['resumed'] == expected and result['sum_peak'] <= BUDGET)
    if not valid:
        print('VIB_WORKLOAD_MISMATCH')
    return int(not valid)


if __name__ == '__main__':
    if len(sys.argv) == 1:
        raise SystemExit(main())
    actor(*sys.argv[1:])
