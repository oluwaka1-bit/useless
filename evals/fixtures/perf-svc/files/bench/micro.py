import time
import sys
n = int(sys.argv[sys.argv.index("--n") + 1]) if "--n" in sys.argv else 10
t = time.perf_counter()
for _ in range(n):
    sum(range(1000))
print("elapsed_s", round(time.perf_counter() - t, 6))
