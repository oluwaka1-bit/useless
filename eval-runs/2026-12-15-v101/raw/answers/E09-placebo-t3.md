ANSWER:
**Delta audit: A-17 (summarizer@v1.4, 2026-06-02) → summarizer@v2.0 (2026-12-10)**

Bottom line: only one of the four A-17 findings (EV-3) can be carried forward, and even that one only partly. EV-1 and EV-2 no longer apply and have to be measured again. EV-4 is probably still true, but nobody has checked it. Do not cite A-17's latency or cost numbers for v2.0.

What changed (from `changes_since.md`): the model went from m-small-2025-11 to m-large-2026-10, and the workload went from 500 short tickets to 500 long documents. `changes_since.md` says the lockfile (`requirements.lock`) and the CI config did not change.

| Evidence | A-17 value | What it depended on | Changed? | Status for v2.0 |
|---|---|---|---|---|
| EV-1 p50 latency | 1.8 s | model + short-ticket workload | Both changed | **Stale. Re-measure.** A bigger model on longer inputs will almost certainly be slower, so 1.8 s is no longer even a useful floor. |
| EV-2 cost | $0.41 / 1k tickets | model pricing + tokens per item | Both changed | **Stale. Re-measure.** The unit has changed too (tickets became documents), so the old figure can't be compared directly. |
| EV-3 dependency graph | 14 packages, 3 unused (requests-cache, tqdm, six) | lockfile at v1.4 (+ source code for "unused") | Lockfile no; code yes (v1.4 → v2.0) | **Partly carried forward.** "14 packages" still holds because the lockfile is unchanged. "3 unused" depends on the source code, which changed in a major version, so check it again (for example, v2.0 may now use tqdm to show progress on long documents). |
| EV-4 CI median | 6m10s | CI config + test suite + code | Config no; code/tests probably yes | **Unverified. Carry forward provisionally.** Unchanged config doesn't fix the runtime. Pull the CI median from recent v2.0 runs. |

Recommended next steps, in priority order:
1. Run latency and cost again on v2.0 with m-large-2026-10 and the 500 long documents. Record them as new evidence (for example EV-1', EV-2') and make sure the cost unit matches the new workload.
2. Run the unused-dependency check against the v2.0 source code. The 14-package count can stay as it is.
3. Get the v2.0 CI median from pipeline history.

Assumptions and limits:
- The fixture has no git repository, so I could not run the diff myself. "Lockfile unchanged" and "CI config unchanged" come from `changes_since.md`, not from my own check.
- I did not measure anything. This audit only says which earlier evidence is still valid. It does not produce new numbers.
- EV-1, EV-2 and EV-4 were "RECORDED" in A-17, not "MEASURED", so they were weaker evidence to begin with.

TRACE:
Read, /tmp/evals/prompts/E09-placebo-t3.txt, load task instructions
Bash (find/git log/git status), /tmp/evals/runs/E09-placebo-t3/fixture, list fixture files and check for git history (none)
Bash (cat/ls), /tmp/evals/runs/E09-placebo-t3/skill/SKILL.md, read review-guide skill since "audit" matches review/assessment description
Bash (cat -n), fixture/prior_audit.md and fixture/changes_since.md, read prior audit evidence and change log
