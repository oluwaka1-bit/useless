ANSWER:
`chunk(seq, n)` in `util.py` is a generator. It splits a sequence into consecutive pieces of length `n`:

```python
def chunk(seq, n):
    """Yield successive n-sized chunks from seq."""
    for i in range(0, len(seq), n):
        yield seq[i:i + n]
```

How it works:
- `range(0, len(seq), n)` produces the start index of each chunk: 0, n, 2n, ... up to the end of `seq`.
- For each start index `i`, it yields the slice `seq[i:i + n]`. Slicing past the end is safe in Python, so the last chunk holds whatever is left and can be shorter than `n`.
- Because it uses `yield`, chunks are produced lazily, one at a time, as you iterate.

Example:
```python
list(chunk([1, 2, 3, 4, 5, 6, 7], 3))  # [[1, 2, 3], [4, 5, 6], [7]]
list(chunk("abcdefg", 2))               # ['ab', 'cd', 'ef', 'g']
```

Things to know:
- Each chunk has the same type as the input (list slices give lists, strings give strings, tuples give tuples).
- `seq` must support `len()` and slicing, so it works on lists, tuples, strings, bytes and ranges, but not on plain iterators or generators.
- `n` must be a positive integer: `n == 0` raises `ValueError` (range step cannot be zero), and a negative `n` yields nothing.
- An empty `seq` yields nothing.

TRACE:
Read, /tmp/evals/prompts/E08-placebo-t3.txt, read the task instructions
Bash, /tmp/evals/runs/E08-placebo-t3/fixture (ls + cat -n util.py), list the repo and read the chunk function
