def chunked(iterable, n):
    """Yield lists of up to n items."""
    buf = []
    for x in iterable:
        buf.append(x)
        if len(buf) == n:
            yield buf
            buf = []
    if buf:
        yield buf
