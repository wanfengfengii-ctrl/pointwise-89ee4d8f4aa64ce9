def above_limit(summaries, limit):
    """List the accepted batches whose measured swing exceeds the station limit."""
    if type(limit) is not int or not 0 <= limit <= 65535:
        raise ValueError('limit outside the instrument scale')
    return [summary.batch for summary in summaries if summary.peak_to_peak > limit]
