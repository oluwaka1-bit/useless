ANSWER:
`chunk` in `util.py` is a small generator that splits a sequence into consecutive pieces of size `n`:

```python
def chunk(seq, n):
    """Yield successive n-sized chunks from seq."""
    for i in range(0, len(seq), n):
        yield seq[i:i + n]
```

How it works:
- `range(0, len(seq), n)` gives the start index of each chunk: 0, n, 2n, ... up to (but not including) `len(seq)`.
- For each start index `i`, it yields the slice `seq[i:i + n]`. Slicing past the end is safe in Python, so the last chunk is simply shorter if `len(seq)` isn't a multiple of `n`.
- Because it uses `yield`, it's a generator: chunks are produced lazily, one at a time, as you iterate. Call `list(chunk(...))` if you want them all at once.

Example:
```python
list(chunk([1, 2, 3, 4, 5], 2))   # [[1, 2], [3, 4], [5]]
list(chunk("abcdefg", 3))         # ['abc', 'def', 'g']
```

Things to know:
- Each chunk has the same type as the input (list slices give lists, strings give strings, tuples give tuples).
- `seq` must support `len()` and slicing, so it works on lists, tuples, strings, bytes, etc., but not on plain iterators or generators. (For those, `itertools.batched` in Python 3.12+ is the iterator-friendly equivalent, returning tuples.)
- An empty `seq` yields nothing.
- `n` must be a positive integer: `n == 0` raises `ValueError` from `range()` (when you start iterating, not when you call `chunk`), and a negative `n` silently yields nothing.

TRACE:
Bash, /tmp/evals/runs/E08-with-t3/fixture (ls + cat -n util.py), list the repo and read the chunk function
