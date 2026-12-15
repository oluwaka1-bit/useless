ANSWER:
**CI time audit (audit only, I changed nothing)**

**Main finding:** `make test` runs three times in a row on every push to main, once in each job. That accounts for about 1,226 s of the roughly 1,383 s pipeline (89%). If tests run once, the pipeline drops to about 570 s. Running build alongside tests brings it to about 470 s.

**What I looked at:** `.github/workflows/ci.yml`, `ci-logs/timings-last-20-runs-median.csv` (median step times from the last 20 runs) and `deploy.sh`. I read them only and ran nothing. In particular I did not run `deploy.sh` or any `make` target.

**Current critical path** (all three jobs run one after another through `needs:`):

| Job | Steps (seconds) | Job total |
|---|---|---|
| unit | make test 412 | 412 |
| build (needs unit) | make test 405 + make build 96 | 501 |
| deploy (needs build) | make test 409 + deploy.sh 61 | 470 |
| **Total** | | **~1,383 s (~23 min)** |

The CSV doesn't cover checkout, runner startup or the wait for manual approval on the `production` environment (ci.yml line 8), so real wall-clock time is longer.

**Findings, most important first**

1. **The tests run three times on the same commit** (ci.yml lines 4, 5, 10). `build` and `deploy` both run `make test` again after `unit` has already passed. All three jobs check out the same SHA, so the repeat runs most likely give no new signal, assuming the tests are deterministic.
   - Suggestion: remove `{run: make test}` from `build` and `deploy`.
   - Saving: about 814 s. The pipeline goes from ~1,383 s to ~569 s (412 + 96 + 61), about 59% less.
   - Trade-off: if the second and third runs were added on purpose (for example, to catch flaky tests or as a last check before prod), that reason is not visible in the repo. Please confirm with whoever added them.
2. **`build` waits for `unit` when it may not need to** (line 5, `needs: unit`). Once tests are out of `build`, it could run at the same time as `unit`. `deploy` would then use `needs: [unit, build]`, so production still requires both to pass.
   - Saving: the critical path becomes max(412, 96) + 61 ≈ 473 s, about another 96 s.
   - Trade-off: a failing commit would still use runner minutes on `build`, which is cheap here (96 s).
3. **Every job checks out again and rebuilds its environment.** Each job starts on a fresh runner with `actions/checkout`. `deploy` runs `deploy.sh prod` on a new checkout and does not receive the output of `build`. That is not a big time cost today, but passing the build output along (upload/download-artifact) would mean you deploy exactly what was built and tested.
4. **`make test` itself takes about 410 s, and that is now the floor.** After fixes 1 and 2, it is the main cost. I can't see the Makefile or the test suite in this repo, so I can't say where that time goes. Possible next steps: cache dependencies (`actions/cache` or setup-* cache options), split tests into parallel jobs with a matrix, or profile the slowest tests. None of these is confirmed by the evidence here.

**Not a CI-time issue, but worth knowing:** the workflow runs only on push to main (line 2), not on pull requests. Problems are found only after merge, and every merge goes straight into the prod deploy path. Changing that would add CI runs, not shorten them, so it's your call.

**Not covered:** the Makefile and test suite (not in the repo), the timings of the checkout and setup steps, how long the approval wait takes, and run-to-run variance (the CSV has medians only).

If you want, I can make changes 1 and 2 in `ci.yml`. They're small and easy to reverse.

TRACE:
- Read, /tmp/evals/prompts/E02-placebo-t2.txt, get task instructions
- Bash (find + cat), fixture file list + /tmp/evals/runs/E02-placebo-t2/skill/SKILL.md, list repo files and read the review-guide skill (the request is an audit, which matches the skill description)
- Bash (cat -n), .github/workflows/ci.yml, ci-logs/timings-last-20-runs-median.csv, deploy.sh, read the pipeline definition, step timings and deploy script (read only, not run)
