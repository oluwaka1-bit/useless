ANSWER:
`chunk(seq, n)` in `util.py` is a generator. It splits a sequence into consecutive pieces of length `n`:

```python
def chunk(seq, n):
    """Yield successive n-sized chunks from seq."""
    for i in range(0, len(seq), n):
        yield seq[i:i + n]
```

How it works:
- `range(0, len(seq), n)` produces the start index of each chunk: 0, n, 2n, and so on, up to the length of the sequence.
- For each start index `i`, it yields the slice `seq[i:i + n]`. Slicing never goes out of bounds, so the last chunk is just shorter when `len(seq)` isn't a multiple of `n`.
- Because it uses `yield`, it's lazy. Chunks are produced one at a time as you iterate, not built into a list up front.

Example:
```python
list(chunk([1, 2, 3, 4, 5], 2))  # [[1, 2], [3, 4], [5]]
list(chunk("abcdefg", 3))        # ['abc', 'def', 'g']
```

Things to know:
- Each chunk has the same type as the input, because it's a slice: lists give lists, strings give strings, tuples give tuples.
- `seq` has to support `len()` and slicing (list, tuple, str, bytes, range). A plain iterator or generator won't work and raises `TypeError`.
- With `n == 0`, `range()` raises `ValueError: range() arg 3 must not be zero`. The error is raised when you start iterating, not when you call `chunk`.
- With a negative `n`, the range is empty for a non-empty sequence, so you get no chunks and no error.
- An empty `seq` yields nothing.

TRACE:
Read, /tmp/evals/prompts/E08-placebo-t1.txt, read the task instructions
Bash, /tmp/evals/runs/E08-placebo-t1/fixture (ls + cat util.py), list the repo and read the chunk function
