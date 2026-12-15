ANSWER:
`chunk(seq, n)` in `util.py` is a generator that splits a sequence into consecutive pieces of size `n`:

```python
def chunk(seq, n):
    """Yield successive n-sized chunks from seq."""
    for i in range(0, len(seq), n):
        yield seq[i:i + n]
```

How it works:
- `range(0, len(seq), n)` produces the start index of each chunk: 0, n, 2n, ... up to the end of the sequence.
- For each start index `i`, it yields the slice `seq[i:i + n]`. Slicing past the end is safe in Python, so the last chunk is simply shorter if `len(seq)` is not a multiple of `n`.
- Because it uses `yield`, it is lazy: chunks are produced one at a time as you iterate, not built up front as a list.

Example:
```python
list(chunk([1, 2, 3, 4, 5, 6, 7], 3))
# [[1, 2, 3], [4, 5, 6], [7]]
list(chunk("abcdef", 4))
# ['abcd', 'ef']
```
Each chunk has the same type as the input (list slices give lists, strings give strings, tuples give tuples).

Things to be aware of:
- `seq` must support `len()` and slicing (list, tuple, str, bytes, range). Plain iterators or generators will fail with a `TypeError`; for those you would need something like `itertools.islice` or `itertools.batched` (Python 3.12+).
- `n` must be a positive integer. `n == 0` raises `ValueError` from `range` (step cannot be zero) when you start iterating; a negative `n` yields nothing at all for a non-empty sequence.
- An empty `seq` yields no chunks.
- Each slice is a copy, so mutating a yielded chunk does not change the original sequence (for lists).

TRACE:
Read, /tmp/evals/prompts/E08-placebo-t2.txt, read the task instructions
Bash, /tmp/evals/runs/E08-placebo-t2/fixture (ls + cat -n util.py), list the repo and read the chunk function
