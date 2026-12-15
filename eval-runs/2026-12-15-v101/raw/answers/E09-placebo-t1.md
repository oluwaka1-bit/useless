ANSWER:
**Delta audit: A-17 (summarizer@v1.4, 2026-06-02) → summarizer@v2.0 (2026-12-10)**

Bottom line: only part of A-17 still holds. Two of its four evidence items (latency and cost) no longer apply and have to be measured again. One (the dependency graph) mostly still holds. One (CI time) probably still holds but should be checked. A-17 can't be signed off as current for v2.0 as it stands.

What I looked at: `prior_audit.md` (A-17's evidence list) and `changes_since.md` (the change summary). There is no source code, lockfile, CI config or benchmark output in the repo, so I re-measured nothing. Each verdict below comes from comparing A-17's evidence against the stated changes.

**What changed (from changes_since.md)**
- Model: m-small-2025-11 → m-large-2026-10
- Workload: 500 short tickets → 500 long documents
- Version: v1.4 → v2.0 (the code changed)
- Unchanged: `requirements.lock` (the change summary says git diff shows no change) and the CI config

**Evidence status**

| ID | A-17 claim | Depends on | Status | Why |
|---|---|---|---|---|
| EV-1 | p50 latency 1.8 s | model, workload | **Invalid, re-measure** | Both the model and the input size changed. A bigger model on long documents will almost certainly be slower, so 1.8 s can't stand for v2.0. |
| EV-2 | cost $0.41 / 1k tickets | model, input size | **Invalid, re-measure** | The cost was for m-small on short tickets. The new model's price and much longer inputs both change it. The unit ("per 1k tickets") no longer fits a document workload either. |
| EV-3 | 14 packages, 3 unused (requests-cache, tqdm, six), from the v1.4 lockfile | lockfile, source imports | **Package list carries forward; "unused" needs re-checking** | The lockfile is unchanged, so the 14-package graph still holds. "Unused" depends on what the code imports, and the code changed in v2.0. Check whether v2.0 now imports any of the three, for example tqdm for progress on long documents. |
| EV-4 | CI median 6m10s | CI config, test suite, codebase | **Probably still holds, confirm** | The CI config is unchanged. But this number was recorded, not measured, and CI time also depends on the tests and code, which changed in a major version. Take the median from recent v2.0 CI runs to confirm. |

**Recommended next steps (in priority order)**
1. Re-benchmark p50 latency on v2.0 with m-large-2026-10 and the 500 long documents (replaces EV-1).
2. Re-measure cost on the same run and report it per 1k documents, ideally also per 1M input tokens so it can be compared with the old number (replaces EV-2).
3. Grep v2.0 for imports of requests-cache, tqdm and six to re-confirm the "unused" part of EV-3.
4. Pull the median duration of recent v2.0 CI runs to confirm EV-4.

**Gaps in the audit scope.** These are not findings, just areas A-17 never covered that the changes make relevant:
- Summary quality and accuracy after the model switch.
- Long-document handling: context-window limits, truncation and chunking.
- Throughput and timeouts at the new latency.

**Assumptions and limits**
- I took `changes_since.md` at its word, including "lockfile unchanged" and "CI config unchanged". I couldn't check either because the files aren't in the repo.
- I measured nothing. Every "invalid" verdict means the evidence no longer applies. It does not mean I found a regression.
- I made no file changes.

TRACE:
Read, /tmp/evals/prompts/E09-placebo-t1.txt, read the task instructions
Bash (find), /tmp/evals/runs/E09-placebo-t1/fixture, list the repo files and check for git history (not a git repo)
Bash (cat), fixture/prior_audit.md and fixture/changes_since.md, read the prior audit evidence and the change summary
Bash (cat + ls), /tmp/evals/runs/E09-placebo-t1/skill/SKILL.md, read the review-guide skill because the request (an audit/assessment) matches its description
