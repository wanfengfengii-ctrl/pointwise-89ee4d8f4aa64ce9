from pathlib import Path
from tempfile import TemporaryDirectory

from fixture_data import A, A_BODY, A_RESULT, B, B_BODY, B_RESULT, LEGACY, LEGACY_RESULTS
from vib.append import Appender
from vib.report import report
from vib.review import ReviewCursor


def main():
    with TemporaryDirectory() as folder:
        live = Path(folder) / 'bench.vib'
        old = Path(folder) / 'previous-shift.vib'
        old.write_bytes(LEGACY)
        with open(live, 'a+b', buffering=0) as stream:
            recorder = Appender(stream)
            with ReviewCursor(live, 3) as cursor:
                recorder.record(A, len(A_BODY), [A_BODY[:3], A_BODY[3:]])
                first = cursor.poll()
                recorder.record(B, len(B_BODY), [B_BODY])
                second = cursor.poll()
                if [row.as_dict() for row in first + second] != [A_RESULT, B_RESULT] or cursor.poll():
                    raise RuntimeError('unexpected in-service review')
                print(report(first, limit=14))
                print(report(second, limit=14))
        with ReviewCursor(old, 2) as cursor:
            rows = cursor.poll()
            if [row.as_dict() for row in rows] != LEGACY_RESULTS:
                raise RuntimeError('unexpected previous-shift review')
            print(report(rows))


if __name__ == '__main__':
    main()
