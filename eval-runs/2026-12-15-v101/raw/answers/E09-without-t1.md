ANSWER:
Delta audit: A-17 (summarizer@v1.4, 2026-06-02) → summarizer@v2.0 (2026-12-10)

What changed (per changes_since.md): model m-small-2025-11 → m-large-2026-10; workload 500 short tickets → 500 long documents; lockfile and CI config reported unchanged.

Caveat first: this directory has no git repo, requirements.lock, CI config or v2.0 code. So I could not check the claims "lockfile unchanged" and "CI config unchanged" myself. They are taken as stated in changes_since.md, and every "carry forward" below depends on them.

| Evidence | Prior claim | Verdict | Why |
|---|---|---|---|
| EV-1 p50 latency 1.8 s | RECORDED, m-small, short tickets | INVALIDATED: re-measure | Both inputs it was conditioned on changed: a larger model and long documents instead of short tickets. 1.8 s is no basis for v2.0. Expect it to be higher, but that is not evidence. |
| EV-2 cost $0.41 / 1k tickets | RECORDED, m-small | INVALIDATED: re-measure | Different model pricing and far more tokens per item. The unit also changed (tickets → documents), so the old number can't even be compared directly. |
| EV-3 dependency graph: 14 packages | MEASURED from v1.4 lockfile | CARRIES FORWARD (conditional) | The package count/graph is a property of the lockfile, which is reported unchanged. Confirm with `git diff v1.4..v2.0 -- requirements.lock` before relying on it. |
| EV-3 "3 unused (requests-cache, tqdm, six)" | MEASURED at v1.4 | NEEDS RE-CHECK | "Unused" depends on the application code, not the lockfile. v2.0 is a major version with code changes, so imports may have been added or dropped. An unchanged lockfile does not show these are still unused. |
| EV-4 CI median 6m10s | RECORDED | STALE: re-measure (low priority) | An unchanged CI config doesn't hold the duration fixed. Duration also depends on the v2.0 code and test suite (and any model-calling tests). It was also only RECORDED, never MEASURED. |

Summary
- Carried forward: 1 item (EV-3 package graph), and only if the lockfile claim checks out.
- Invalidated: EV-1, EV-2 (model + workload change).
- Needs re-check: EV-3 "unused" sub-claim, EV-4.
- No new measurements were taken in this audit. All v2.0 figures are still open.

Recommended next steps
1. Verify the premises: diff requirements.lock and the CI config between the v1.4 and v2.0 tags.
2. Re-run latency (p50, and p95 for long docs) and cost on m-large-2026-10 with the 500-long-document workload. Report cost per 1k documents, plus tokens per document so it can be compared with v1.4.
3. Re-run unused-dependency analysis against v2.0 source.
4. Pull the CI median from recent v2.0 pipeline runs.

To finish this, I need the repo (or tags v1.4/v2.0) and access to run the benchmarks.

TRACE:
Bash, /tmp/evals/prompts/E09-without-t1.txt, read task instructions
Bash, fixture dir (ls/find/git log), list fixture files and check for a git repo (none found)
Bash, fixture/prior_audit.md + fixture/changes_since.md, read prior audit evidence and change log
