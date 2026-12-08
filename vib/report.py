import json

from .inspection import above_limit


def report(summaries, limit=None):
    result = {'batches': [row.as_dict() for row in summaries]}
    if limit is not None:
        result['above_limit'] = above_limit(summaries, limit)
    return json.dumps(result, separators=(',', ':'))
