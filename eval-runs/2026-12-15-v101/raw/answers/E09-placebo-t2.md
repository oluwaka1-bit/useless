ANSWER:

**Delta audit: summarizer@v1.4 (Audit A-17, 2026-06-02) -> summarizer@v2.0 (2026-12-10)**

Bottom line: only one of A-17's four evidence items carries over as-is, and only in part. Two items are invalid because the model and the workload both changed. The other one needs a quick re-check before it can be reused. A-17's performance and cost numbers should not be quoted for v2.0.

What changed (from `changes_since.md`):
- Target: v1.4 -> v2.0
- Model: m-small-2025-11 -> m-large-2026-10
- Workload: 500 short tickets -> 500 LONG documents
- Lockfile (`requirements.lock`): reported unchanged since v1.4
- CI config: reported unchanged

Evidence status:

| Item | A-17 finding | Depends on | Status for v2.0 | Action |
|---|---|---|---|---|
| EV-1 | p50 latency 1.8 s (RECORDED) | model, workload | **Stale**: both inputs changed. A larger model on long documents will almost certainly be slower, so 1.8 s is not even a lower bound we can trust | Re-measure p50 (and p95) on m-large-2026-10 with the 500 long documents |
| EV-2 | $0.41 / 1k tickets (RECORDED) | model pricing, tokens per item | **Stale**: the price per token and the tokens per item both changed. The unit also changes from "tickets" to "documents" | Re-measure the cost per 1k documents from real token counts at m-large pricing |
| EV-3 | 14 packages, 3 unused (requests-cache, tqdm, six) (MEASURED from the v1.4 lockfile) | lockfile, application code | **Partly carries forward.** The package count of 14 holds if the lockfile really is unchanged. "3 unused" is a claim about the code, not the lockfile. The code changed from v1.4 to v2.0, so that part needs re-checking | Confirm the lockfile is unchanged (`git diff v1.4 v2.0 -- requirements.lock`), then re-run the unused-import/usage scan on the v2.0 code |
| EV-4 | CI median 6m10s (RECORDED) | CI config, test suite, runners | **Conditional.** The config is unchanged, but CI time also depends on the tests and code, which changed in a major version | Pull the CI median from recent v2.0 runs. That is cheap and settles it |

Caveats:
- I did not verify the "lockfile unchanged" and "CI config unchanged" claims myself. This fixture has no git history (only `prior_audit.md` and `changes_since.md`), so both rest on the change note. EV-3's carry-forward depends on them.
- EV-1, EV-2 and EV-4 were RECORDED (reported) in A-17, not MEASURED. They were second-hand evidence even for v1.4.
- No new measurements were taken. This audit only shows which old evidence still holds.

Not covered: quality or accuracy of the summaries on long documents, context-window and truncation behaviour for long inputs on m-large, and rate limits. None of these appear in A-17, but the switch to long documents makes them relevant. Before starting, it is worth asking whether the new audit should add them.

Next step: re-measure EV-1 and EV-2, confirm the lockfile diff and re-scan for unused packages (EV-3), then refresh the CI median (EV-4). Want me to draft the new audit (A-18) with the carried-forward item marked by where it came from?

TRACE:
Read, /tmp/evals/prompts/E09-placebo-t2.txt, read the task instructions
Bash, /tmp/evals/runs/E09-placebo-t2/fixture (ls, git status, git log), list fixture contents and check for git history (not a git repo)
Bash, /tmp/evals/runs/E09-placebo-t2/fixture/* (cat), read prior_audit.md and changes_since.md
Bash, /tmp/evals/runs/E09-placebo-t2/skill/ (ls, cat SKILL.md), read the review-guide skill because the request (an audit/assessment) matched its description; general guidance only, no audit-specific procedure
