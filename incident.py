import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from capture_cut import start_case
from fixture_data import A_RESULT, B, B_BODY, B_RESULT, damaged_bytes
from vib.append import Appender
from vib.review import ReviewCursor


def dictionaries(rows):
    return [row.as_dict() for row in rows]


def run_case(path, cut, chunk_size, damage=None):
    start_case(path, cut)
    prefix = path.read_bytes()
    with ReviewCursor(path, chunk_size) as cursor:
        first = dictionaries(cursor.poll())
        if damage is not None:
            with open(path, 'ab', buffering=0) as stream:
                stream.write(damaged_bytes(damage))
        with open(path, 'a+b', buffering=0) as stream:
            Appender(stream).record(B, len(B_BODY), [B_BODY[:1], B_BODY[1:]])
            later = dictionaries(cursor.poll())
            again = dictionaries(cursor.poll())
    with open(path, 'rb') as stream:
        prefix_kept = stream.read(len(prefix)) == prefix
    with ReviewCursor(path, chunk_size) as reopened:
        full = dictionaries(reopened.poll())
    return {'initial': first, 'resumed': later, 'idle': again, 'reopened': full,
            'prefix_kept': prefix_kept}


def expected(cut):
    first = [A_RESULT] if cut == 'after-seal' else []
    return {'initial': first, 'resumed': [B_RESULT], 'idle': [],
            'reopened': first + [B_RESULT], 'prefix_kept': True}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--cut', choices=['before-seal-end', 'after-seal', 'in-body'], required=True)
    parser.add_argument('--chunk-size', type=int, default=3)
    parser.add_argument('--damage', choices=['magic', 'length', 'reserved', 'crc'])
    args = parser.parse_args()
    with TemporaryDirectory() as folder:
        got = run_case(Path(folder) / 'station.vib', args.cut, args.chunk_size, args.damage)
    want = expected(args.cut)
    print(json.dumps({'observed': got, 'expected': want}, sort_keys=True))
    if got != want:
        print('VIB_SEAL_RESUME_MISMATCH')
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
