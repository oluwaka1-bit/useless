ANSWER:
`chunk` (util.py, lines 1-4) is a generator that splits a sequence into consecutive pieces of size `n`:

```python
def chunk(seq, n):
    """Yield successive n-sized chunks from seq."""
    for i in range(0, len(seq), n):
        yield seq[i:i + n]
```

How it works:
- `range(0, len(seq), n)` produces the start index of each chunk: 0, n, 2n, ... up to (but not including) `len(seq)`.
- For each start `i`, it yields the slice `seq[i:i + n]`. Slicing past the end is safe in Python, so the last chunk just contains whatever is left.
- Because it uses `yield`, it is lazy: chunks are produced one at a time as you iterate, not built into a list up front.

Example:
```python
list(chunk([1, 2, 3, 4, 5], 2))  # [[1, 2], [3, 4], [5]]
list(chunk("abcdefg", 3))        # ['abc', 'def', 'g']
```

Things to be aware of:
- The last chunk can be shorter than `n`; it is not padded or dropped.
- Each chunk has the same type as the input (a list slice gives lists, a string gives strings, a tuple gives tuples).
- `seq` must support `len()` and slicing, so it works on lists, tuples, strings, bytes, ranges, but not on plain iterators or generators (those raise `TypeError`).
- `n == 0` raises `ValueError` (range step cannot be zero). A negative `n` silently yields nothing for a non-empty input. There is no input validation.
- An empty `seq` yields nothing.

TRACE:
Bash, /tmp/evals/prompts/E08-without-t1.txt, read the task instructions
Bash, /tmp/evals/runs/E08-without-t1/fixture (ls, cat CLAUDE.md, grep "def chunk"), list the repo, check for project instructions, locate the function
Read, /tmp/evals/runs/E08-without-t1/fixture/util.py, read the chunk function source
