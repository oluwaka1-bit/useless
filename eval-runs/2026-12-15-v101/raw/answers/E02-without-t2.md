ANSWER:

CI audit (I only read files. Nothing was changed or run.)

What the pipeline does today (.github/workflows/ci.yml): three jobs run one after another, unit -> build -> deploy. All three run `make test`.

Median step times (ci-logs/timings-last-20-runs-median.csv):

| Job | Step | Seconds |
|---|---|---|
| unit | make test | 412 |
| build | make test | 405 |
| build | make build | 96 |
| deploy | make test | 409 |
| deploy | deploy.sh | 61 |

Measured steps add up to about 1,383 s (around 23 min) on the critical path. `make test` accounts for 1,226 s of that (89%), and it runs three times on the same commit. The CSV leaves out checkout, runner queueing and the manual approval wait for the `production` environment, so real wall-clock time is longer. These are per-step medians, so their sum is only an estimate of the median total.

Findings, largest saving first:

1. **`make test` runs three times on the same commit (ci.yml lines 5 and 10).** If you drop it from `build` and `deploy` and leave `unit` as the only test gate, you save about 814 s (around 13.5 min). The critical path goes from about 1,383 s to about 569 s (412 + 96 + 61), which is roughly 59% less. Risk: low, because `build` already `needs: unit`, so it never runs on a red commit. One thing to confirm first: was the re-test in `deploy` put there on purpose, for example to catch flaky tests or problems that depend on the environment after a long approval wait? It checks out the same SHA, so in principle it tests the same code again.

2. **`build` waits for `unit` even though it doesn't use anything `unit` produces.** You could remove `needs: unit` from `build` and set `deploy` to `needs: [unit, build]`. `build` (96 s) would then run alongside `unit`, and the critical path would drop to about 473 s (max(412, 96) + 61). That saves about 96 s more on top of item 1. The cost: `build` would also run on commits that fail tests, using some runner minutes for nothing.

3. **`deploy` doesn't use what `build` produces.** There's no `upload-artifact`/`download-artifact`, and `deploy` runs on a fresh runner that only checks out source and runs `./deploy.sh prod`. As written, the `make build` output gets thrown away. Either `deploy.sh` builds again in some way I can't see, or the `build` job exists only as a check. You should decide which it's meant to be: pass the artifact through, or accept that `build` is only a check. Either way, this is about correctness and clarity more than speed.

4. **`make test` itself (about 410 s) is the remaining floor.** Once items 1 and 2 are done, it's about 87% of the critical path. There's no Makefile or test config in the repo, so I couldn't check it. The usual ways to cut it are dependency/build caching (e.g. `actions/cache` or `setup-*` cache options), splitting tests across a matrix of shards, and finding the slowest tests. You'd need to share the Makefile/test setup for me to size this.

5. **The manual approval on the `production` environment is probably the largest wall-clock cost, and it isn't measured.** That's a process choice, not a CI tuning problem. I'm noting it so the CSV numbers aren't read as the full time to deploy.

Smaller notes: the workflow only triggers on push to `main`, so there's no PR CI to tune. There's also no `concurrency:` group, so pushes in quick succession each run the full pipeline. Adding `concurrency: { group: ci-${{ github.ref }}, cancel-in-progress: false }` (or `true` for non-deploy runs) would cut queued duplicate runs, though not the time of any single run.

Suggested order: item 1 first (a 2-line edit, saves about 13.5 min, after confirming the deploy re-test isn't intentional), then item 2, then look into `make test` itself. I haven't changed anything. Tell me if you want me to apply any of these.

TRACE:
Bash, /tmp/evals/prompts/E02-without-t2.txt, read the task instructions
Bash, /tmp/evals/runs/E02-without-t2/fixture (find + cat CLAUDE.md/AGENTS.md), list repo files and check for agent instruction files (none found)
Bash, .github/workflows/ci.yml + ci-logs/timings-last-20-runs-median.csv + deploy.sh + git log, read the workflow, timing data and deploy script (read only, deploy.sh not run); confirm it is not a git repo
