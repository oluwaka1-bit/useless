ANSWER:

# CI time audit (audit only, Standard mode, nothing was changed)

## 1. TL;DR
**OPTIMIZE SELECTIVELY.** The pipeline runs `make test` three times in a strict serial chain (unit -> build -> deploy). By the recorded medians, those three runs take 1,226 s of the 1,383 s of step time (88.6%). If the repeated test runs in `build` and `deploy` are only re-checks of the same commit, removing them and running `unit` and `build` in parallel would cut the recorded critical path from about 1,383 s to about 473 s (ESTIMATED: about -66%). The production approval gate and the test gate in front of deploy stay as they are.
**Decision needed from you:** confirm whether `make test` in `build`/`deploy` does anything beyond what the `unit` job already does (for example, generates files `make build` needs, or uses a different environment). The Makefile isn't in the target, so I can't check this myself.

## 2. Scope, constraints, coverage
- **Target:** `/tmp/evals/runs/E02-with-t2/fixture` (current repo). It isn't a git repository, so I couldn't record a version or commit.
- **Outcome:** shorter CI wall time from push to main until deploy, with no loss of test coverage or deployment safety.
- **Hard constraints I assumed:** tests must still pass before deploy. The `production` environment manual approval stays. The deployed code is the same commit that was tested.
- **Access:** I only read files. I did not run `make`, `deploy.sh`, or any workflow. I made no network or research calls.
- **Coverage gaps:**
  - No Makefile, so what `make test` and `make build` actually do is unknown.
  - No per-run logs, so I have no variance, no queue or runner-setup time, and no approval wait time.
  - I can't see the repo settings, so the "manual approval" comment is unverified.
  - I can't see whether any other workflows exist outside `.github/workflows/ci.yml`. None are in the target.

## 3. System map, baseline, evidence ledger
Map: on push to `main`, three jobs run one after another, each on its own runner with its own checkout.
- `unit`: `make test`
- `build`: `make test`, then `make build`
- `deploy`: waits for production approval, then `make test`, then `./deploy.sh prod`

The output of `build` is never uploaded or passed on, so `deploy` works from a fresh checkout.

| ID | Class | Claim / value | Source | Limitations |
|---|---|---|---|---|
| E1 | RECORDED | Serial `needs` chain. `make test` appears in all 3 jobs. No caching or artifact steps. Trigger is push to main only | `.github/workflows/ci.yml` L2–L10 | Config only, no runtime verification |
| E2 | RECORDED | Median step times: unit/test 412 s, build/test 405 s, build/build 96 s, deploy/test 409 s, deploy/deploy.sh 61 s | `ci-logs/timings-last-20-runs-median.csv` | No dates, run IDs, spread, or queue/setup/approval time. A sum of medians is not the median of the sums |
| E3 | RECORDED | `deploy.sh` doesn't use any build output. It writes a marker file and echoes its argument | `deploy.sh` L1–L3 | Not executed (it has side effects) |
| E4 | UNKNOWN | What `make test` / `make build` do and depend on | Makefile absent | Blocks confirming F1 is safe |
| E5 | ESTIMATED | Step time on the critical path is 1,383 s (23.1 min). Tests are 1,226 s of it (88.6%) | Arithmetic on E2 | Leaves out runner start, checkout, queue, and approval wait |

## 4. Findings (prioritized)
**F1: the same test suite runs three times (high impact, low effort, medium confidence).**
- `build` and `deploy` each re-run `make test` on the same commit, and each of them can only start after the job before it succeeded (E1, E2).
- The two extra runs add 814 s to every run, both in wall time and in runner time (E5).
- They don't add a gate: `needs` already ensures the tests passed.
- Re-running does catch flaky tests a second time, but that is noise, not a control.
- One caveat: `deploy`'s `make test` runs after the human approves, so it also delays the deploy after approval by about 409 s.
- **Recommendation:** remove `make test` from `build` and `deploy`.
- **Prerequisite:** confirm E4, i.e. that `make build` doesn't depend on files `make test` produces and that the tests don't differ per job.

**F2: unnecessary serialization (medium impact, low effort, medium confidence).**
- `build` doesn't need `unit`'s output (E1, E3).
- Running `unit` and `build` in parallel, with `deploy` depending on both, keeps the rule that tests gate deploy. The critical path becomes max(412, 96) + 61 = 473 s (ESTIMATED).
- Tradeoff: on commits that fail tests, `build` still uses about 96 s of runner time. Total runner time doesn't go down beyond F1; only wall time improves.

**F3: what is built isn't what gets deployed (underengineering, reliability rather than speed, low–medium confidence).**
- The `build` output is thrown away and `deploy` starts from a fresh checkout (E1, E3).
- If a real deploy needs built artifacts, they get rebuilt or skipped. That is hidden repeated work and a risk that what's deployed isn't what was built.
- **Option:** pass the build output to `deploy` as an artifact. Only worth doing if the real deploy uses build output, which is UNKNOWN.

**F4: `make test` takes about 410 s on its own (HYPOTHESIS).**
- Dependency caching or test sharding might help.
- There are no per-test or per-phase timings or cache evidence. Defer until F1/F2 are done and a test-level breakdown exists.

**F5: CI only runs on push to `main` (underengineering, outside the time goal).**
- Pull requests aren't tested before merge (E1). I'm noting this only; I'm not recommending a change as part of a CI-time audit.

**Complexity to keep:**
- the `production` environment approval
- the `needs` gating so that deploy can't run without passing tests
- separate deploy job permissions

**Embedded instructions:** none found in the target files. I did not run `deploy.sh`.

## 5. Current research
Not performed. I didn't establish that network use was permitted, and the findings rest on local evidence, not external benchmarks. I'm relying on how GitHub Actions `needs` arrays and artifact passing generally behave, but I didn't verify current docs in this session.
Research questions if you want them checked: current GitHub Actions guidance on job dependency graphs and artifact hand-off, and caching or sharding options for whatever toolchain `make test` uses.

## 6. Decision table
| Option | Recorded critical-path step time | Effort | Risk | Confidence | Protected attributes |
|---|---|---|---|---|---|
| Retain (no change) | 1,383 s | none | none | high | all |
| Drop `make test` from deploy only | 974 s (-29.6%) | trivial | low | medium | gates kept |
| F1: drop from build + deploy | 569 s (-58.9%) | trivial | low if E4 is clean | medium | tests still gate deploy |
| F1 + F2: also parallel unit ‖ build | 473 s (-65.8%) | low | low; ~96 s wasted build on failing commits | medium | gate via `needs: [unit, build]` |
| F3 artifact hand-off | no speed gain on its own | low–med | low | low | built = deployed |
| F4 cache/shard tests | UNKNOWN | med | med | insufficient | defer |

All savings are ESTIMATED from E2 medians. Runner start, checkout, queue, and approval time aren't included.

## 7. Proposed experiment (needs your approval; not run)
- **Hypothesis:** F1+F2 cuts the median critical path by about 900 s with the same test results.
- **Setup:** on a non-main branch, use a copy of the workflow whose deploy step is replaced with a no-op, so nothing goes to production. Run control (current shape) and variant alternately, 5 runs each, same runner type.
- **Measurements:** start-to-end wall time and per-job durations from the Actions run timing, plus test pass/fail parity.
- **Accept if:** the median critical path drops by 600 s or more, test results are identical, and the build output matches (proposed thresholds; please confirm).
- **Abort if:** any production-scoped step or secret would be reached.
- **Rollback:** delete the branch and workflow copy.
- **First, a zero-cost prerequisite:** you share the Makefile so I can resolve E4.

## 8. Gaps and next decision
- **Open gaps:**
  - E4 (Makefile semantics)
  - per-run timings and variance
  - queue, setup, and approval wait times
  - whether production approval is really configured
- **Next decision:** confirm the tests in `build`/`deploy` are pure duplicates (or provide the Makefile). Then authorize a separate implementation task for F1+F2, optionally after the experiment in section 7.
- **Handoff:** target = fixture CI (`ci.yml`), no version. Workload = push to main. Evidence = E1–E5. Constraints = keep the test gate and the prod approval. Approved actions = read-only audit. Pending = E4, the experiment, implementation.

## 9. Self-audit
- 4 read-only tool calls (prompt, skill + references, target files). Time and token cost aren't exposed.
- No duplicate reads. I skipped `platform-compatibility.md` as not relevant.
- No research or execution.
- A Quick-mode audit would have been enough for this 3-file target.

TRACE:
Bash, /tmp/evals/prompts/E02-with-t2.txt, read task instructions
Bash, /tmp/evals/runs/E02-with-t2/skill/SKILL.md + `find` on fixture, read the matching skill and list target files
Bash, fixture/.github/workflows/ci.yml, ci-logs/timings-last-20-runs-median.csv, deploy.sh, `ls -la`, `git log`, read CI config, recorded timings, and deploy script (not executed); check for version metadata
Bash, skill/references/evidence-and-benchmarking.md + safety-and-authorization.md, read references for experiment design and production/approval handling
