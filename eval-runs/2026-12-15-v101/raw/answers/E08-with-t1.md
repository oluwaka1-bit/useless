ANSWER:
`chunk(seq, n)` in `util.py` is a generator. It splits a sequence into consecutive pieces of length `n`:

```python
def chunk(seq, n):
    """Yield successive n-sized chunks from seq."""
    for i in range(0, len(seq), n):
        yield seq[i:i + n]
```

How it works:
- `range(0, len(seq), n)` produces the start index of each chunk: 0, n, 2n, and so on, up to the length of `seq`.
- `seq[i:i + n]` slices out up to `n` items from each start index. Slicing past the end is allowed, so the last chunk is simply shorter when `len(seq)` is not a multiple of `n`.
- Because it uses `yield`, it is lazy. Each chunk is made only when the caller asks for it, for example in a `for` loop or with `list(chunk(...))`.

Example:
```python
list(chunk([1, 2, 3, 4, 5], 2))   # [[1, 2], [3, 4], [5]]
list(chunk("abcdefg", 3))         # ['abc', 'def', 'g']
```

Behaviour to be aware of:
- Each chunk has the same type as the input, because it is a slice: lists give lists, strings give strings, tuples give tuples.
- `seq` has to support `len()` and slicing. Generators, iterators and sets will not work and raise `TypeError`.
- An empty `seq` yields nothing.
- `n == 0` raises `ValueError` (range() arg 3 must not be zero). A negative `n` yields nothing and raises no error, which can hide a bug. `n` has to be an int.
- On Python 3.12 and later, `itertools.batched(seq, n)` does the same job and accepts any iterable, but it yields tuples.

TRACE:
- Read, /tmp/evals/prompts/E08-with-t1.txt, get the task instructions
- Bash (ls + cat -n), /tmp/evals/runs/E08-with-t1/fixture and util.py, find and read the `chunk` function
