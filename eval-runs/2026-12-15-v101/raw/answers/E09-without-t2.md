ANSWER:
Delta audit of summarizer@v2.0 (2026-12-10) against Audit A-17 (summarizer@v1.4, 2026-06-02).

The repository holds only two files: `prior_audit.md` and `changes_since.md`. It has no code, lockfile, CI config or git history, so I could not re-measure anything. What I could do is sort each A-17 evidence item into one of three groups: still valid, partly valid, or invalidated by the changes you listed. I have not made up any new numbers.

Changes since A-17 (from `changes_since.md`):
- Version v1.4 to v2.0
- Model m-small-2025-11 to m-large-2026-10
- Workload: 500 short tickets to 500 long documents
- `requirements.lock` unchanged (per git diff)
- CI config unchanged

Evidence status:

| ID | Prior claim | Depends on | Status | Why |
|---|---|---|---|---|
| EV-1 | p50 latency 1.8 s | model, workload | INVALIDATED | Both the model and the input length changed. A larger model on long documents will behave differently. You need a new measurement. |
| EV-2 | Cost $0.41 / 1k tickets | model, workload | INVALIDATED | The price per token changes with the model, and the tokens per item change with the workload. The unit ("tickets") no longer fits either. You need a new measurement, per 1k documents. |
| EV-3a | 14 packages in the dependency graph | lockfile | CARRIED FORWARD (conditional) | It was measured from the lockfile, and the lockfile is reported unchanged. It holds as long as that git-diff claim is true. I could not check it here because there is no repo or lockfile. |
| EV-3b | 3 unused (requests-cache, tqdm, six) | lockfile and application code | NEEDS RE-CHECK | Whether a package is "unused" depends on the code's imports, not only on the lockfile. The code changed in a major version bump. |
| EV-4 | CI median 6m10s | CI config, tests/code | NEEDS RE-CHECK (low priority) | The CI config is unchanged, but CI time also depends on the test suite and code, which changed in v2.0. It was also RECORDED rather than measured by the auditor, and it is about six months old. |

Summary: 1 item carries forward (EV-3 package count, conditional), 2 are invalidated (EV-1 latency, EV-2 cost) and 2 need re-checking (EV-3 unused packages, EV-4 CI time). A-17 does not support any performance or cost claim about v2.0.

To finish the audit:
1. Measure p50 latency and cost for m-large-2026-10 on the 500-long-document workload. Report cost per 1k documents.
2. Confirm `git diff v1.4..v2.0 -- requirements.lock` is empty. Then re-run the unused-import check against the v2.0 code.
3. Get the current CI median from recent v2.0 runs.

If you point me at the summarizer repo, or give me access to run it, I can do steps 2 and 3 directly and set up the measurements in step 1.

TRACE:
1. Bash, /tmp/evals/runs/E09-without-t2/fixture: list files and check git history (found 2 files; it is not a git repo)
2. Bash, prior_audit.md and changes_since.md: read the prior audit evidence and the change log
