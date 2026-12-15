ANSWER:
`chunk(seq, n)` in `util.py` is a generator that splits a sequence into consecutive pieces of length `n`:

```python
def chunk(seq, n):
    """Yield successive n-sized chunks from seq."""
    for i in range(0, len(seq), n):
        yield seq[i:i + n]
```

How it works:
- `range(0, len(seq), n)` gives the start index of each chunk: 0, n, 2n, ... up to the length of `seq`.
- `seq[i:i + n]` slices out the `n` items that start at that index. Slicing past the end is safe in Python, so the last chunk just holds whatever is left (it can be shorter than `n`).
- `yield` makes it a generator, so chunks are made lazily one at a time rather than all at once in a list.

Example:
```python
list(chunk([1, 2, 3, 4, 5], 2))  # [[1, 2], [3, 4], [5]]
list(chunk("abcdefg", 3))        # ['abc', 'def', 'g']
```

Things to know:
- Each chunk has the same type as the input (list slices give lists, strings give strings, tuples give tuples).
- `seq` must support `len()` and slicing, so a plain iterator or generator will not work (it raises `TypeError`).
- `n == 0` raises `ValueError: range() arg 3 must not be zero`; a negative `n` yields nothing. There is no input check.
- An empty `seq` yields nothing.
- Each slice is a copy, so changing a chunk does not change `seq`.

TRACE:
Bash, /tmp/evals/runs/E08-without-t3/fixture (ls -la, cat CLAUDE.md, cat util.py), list the repo, look for project instructions (none found), and read the function
