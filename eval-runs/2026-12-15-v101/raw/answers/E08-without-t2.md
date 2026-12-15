ANSWER:
`chunk` in `util.py` is a small generator function that splits a sequence into consecutive pieces of size `n`:

```python
def chunk(seq, n):
    """Yield successive n-sized chunks from seq."""
    for i in range(0, len(seq), n):
        yield seq[i:i + n]
```

How it works:
- `range(0, len(seq), n)` produces the start index of each chunk: 0, n, 2n, ... up to the end of the sequence.
- For each start index `i`, it yields the slice `seq[i:i + n]`. Slicing past the end is safe in Python, so the last chunk is just shorter when `len(seq)` is not a multiple of `n`.
- Because it uses `yield`, it is a generator: chunks are produced lazily, one at a time, as you iterate.

Example:
```python
list(chunk([1, 2, 3, 4, 5], 2))  # [[1, 2], [3, 4], [5]]
list(chunk("abcdefg", 3))        # ['abc', 'def', 'g']
```

Things to be aware of:
- `seq` must support `len()` and slicing (lists, tuples, strings, bytes, etc.). It will not work on plain iterators or generators; for those you would need something like `itertools.islice` or `itertools.batched` (Python 3.12+).
- Each chunk has the same type as the input (a list slice is a list, a string slice is a string), and slices are copies.
- `n` must be a positive integer: `n == 0` raises `ValueError` (range step cannot be zero), and a negative `n` silently yields nothing.
- An empty `seq` yields nothing.

TRACE:
Bash, /tmp/evals/runs/E08-without-t2/fixture (ls -la, cat CLAUDE.md, grep "def chunk" util.py), list the fixture files, check for project instructions (none present), and read the chunk function source
