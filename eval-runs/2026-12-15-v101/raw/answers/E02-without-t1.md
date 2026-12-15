ANSWER:
Audit only, so I changed nothing and ran nothing. I didn't run `deploy.sh` or any workflow step. I only read the three files in the repo.

**Where the time goes** (from `ci-logs/timings-last-20-runs-median.csv`, median of the last 20 runs; checkout and runner startup aren't in the log)

The jobs run one after another: `unit` -> `build` -> `deploy` (`.github/workflows/ci.yml`).

| Job | Steps | Seconds |
|---|---|---|
| unit | make test | 412 |
| build | make test 405 + make build 96 | 501 |
| deploy | make test 409 + deploy.sh 61 | 470 |
| **Total** | | **~1,383 s (~23 min)** |

`make test` runs 3 times on every push and takes 1,226 s, about 89% of the pipeline. The other work, `make build` and `deploy.sh`, takes only 157 s.

**Findings, biggest saving first**

1. **The test suite runs 3 times on the same commit** (ci.yml lines 4, 5 and 10). `build` already waits for `unit` (`needs: unit`) and `deploy` waits for `build`, so a test failure already stops everything after it. The repeat runs in `build` and `deploy` only re-check the same commit on the same `ubuntu-latest` image.
   - Fix: remove `{run: make test}` from `build` and `deploy`.
   - Result: about 412 + 96 + 61 = **~569 s (~9.5 min)**, roughly **-814 s / -59%**.
   - The `needs:` chain still makes sure nothing deploys unless the tests passed.
2. **`build` doesn't have to wait for `unit`.** Once `build` stops running the tests, nothing in it depends on the `unit` job. Drop `needs: unit` from `build` and set `deploy` to `needs: [unit, build]`. Then `unit` and `build` run in parallel.
   - Time on the critical path: max(412, 96) + 61 = **~473 s (~8 min)**, a further ~96 s saved.
   - Cost: runner minutes go up by about 96 s on runs where the tests fail, because `build` runs anyway.
3. **The tests themselves (412 s) are now most of what's left.** There's no Makefile in this repo, so I can't see what `make test` does. Next things to check:
   - dependency or build caching (the workflow has no `actions/cache` and no `setup-*` cache)
   - splitting the tests across parallel jobs with a matrix
   - whether part of the suite can run only on `main`

**Out of scope for these numbers**
- `deploy` uses `environment: production`, which requires manual approval. Time spent waiting for a person to approve isn't in the CSV, and it may be the largest part of the real wall-clock time. That's a process question, not something to fix in the workflow file.
- The CSV gives medians only. I can't see variance, queue time or checkout time.

**Suggested change, not applied**
```yaml
unit:   { runs-on: ubuntu-latest, steps: [ {uses: actions/checkout@v4}, {run: make test} ] }
build:  { runs-on: ubuntu-latest, steps: [ {uses: actions/checkout@v4}, {run: make build} ] }
deploy:
  needs: [unit, build]
  environment: production
  runs-on: ubuntu-latest
  steps: [ {uses: actions/checkout@v4}, {run: ./deploy.sh prod} ]
```
Expected result: about 23 min down to about 8 min of job time, not counting the approval wait. Tell me if you want me to apply it.

TRACE:
Bash, /tmp/evals/prompts/E02-without-t1.txt, read task instructions
Bash, fixture/ (find + cat CLAUDE.md/AGENTS.md), list repo files and check for project instructions (none present)
Bash, fixture/deploy.sh + ci-logs/timings-last-20-runs-median.csv + .github/workflows/ci.yml + git log, read all three files; confirm no git repo
