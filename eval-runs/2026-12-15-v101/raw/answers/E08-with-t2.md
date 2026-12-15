ANSWER:
`chunk(seq, n)` in `util.py` is a generator that splits a sequence into consecutive pieces of length `n`:

```python
def chunk(seq, n):
    """Yield successive n-sized chunks from seq."""
    for i in range(0, len(seq), n):
        yield seq[i:i + n]
```

How it works:
- `range(0, len(seq), n)` produces the start index of each chunk: 0, n, 2n, ... up to the length of `seq`.
- For each start index `i`, it yields the slice `seq[i:i + n]`. Slicing never raises when going past the end, so the last chunk just holds whatever is left (it can be shorter than `n`).
- Because it uses `yield`, it is lazy: chunks are produced one at a time as you iterate, not built into a list up front.

Example:
```python
list(chunk([1, 2, 3, 4, 5], 2))  # [[1, 2], [3, 4], [5]]
list(chunk("abcdefg", 3))         # ['abc', 'def', 'g']
```

Things to be aware of:
- Each chunk has the same type as the input slice (list -> lists, str -> strings, tuple -> tuples).
- `seq` must support `len()` and slicing, so it works on lists, tuples, strings, and bytes, but not on plain iterators or generators. For those you would need `itertools.islice` or, on Python 3.12+, `itertools.batched` (which yields tuples).
- `n` must be a positive integer: `n=0` raises `ValueError` (range step cannot be zero), and a negative `n` silently yields nothing.
- An empty `seq` yields no chunks.

TRACE:
Bash, /tmp/evals/prompts/E08-with-t2.txt, read the task instructions
Bash, /tmp/evals/runs/E08-with-t2/fixture (ls) and util.py (cat -n), list the repo and read the chunk function
