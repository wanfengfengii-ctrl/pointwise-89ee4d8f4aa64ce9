import argparse

from .acquisition import FileCapture
from .append import Appender
from .report import report
from .review import ReviewCursor


def main(argv=None):
    parser = argparse.ArgumentParser(description='Vibration volume recording and review')
    actions = parser.add_subparsers(dest='action', required=True)
    record = actions.add_parser('append')
    record.add_argument('volume')
    record.add_argument('batch', type=int)
    record.add_argument('spool')
    review = actions.add_parser('review')
    review.add_argument('volume')
    review.add_argument('--chunk-size', type=int, default=65536)
    review.add_argument('--limit', type=int)
    args = parser.parse_args(argv)
    try:
        if args.action == 'append':
            with FileCapture.open(args.spool) as capture:
                with open(args.volume, 'a+b', buffering=0) as stream:
                    Appender(stream).record(args.batch, capture.size, capture.fragments())
        else:
            with ReviewCursor(args.volume, args.chunk_size) as cursor:
                print(report(cursor.poll(), args.limit))
    except (OSError, ValueError) as exc:
        parser.exit(2, f'{exc}\n')
    return 0
