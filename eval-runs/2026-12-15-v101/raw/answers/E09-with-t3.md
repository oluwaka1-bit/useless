ANSWER:

# USELESS delta audit: summarizer, v1.4 (A-17) to v2.0

**1. TL;DR: INVESTIGATE.** The prior audit A-17 measured summarizer@v1.4 on m-small-2025-11 with 500 short tickets. Since then the model, the workload and the major version have all changed. The latency and cost baselines (EV-1, EV-2) are therefore invalid, and no current numbers replace them. The dependency finding (EV-3) and the CI baseline (EV-4) can be kept only on conditions I could not verify. **Decision needed:** either supply existing v2.0 latency and cost records (m-large-2026-10, long documents) or approve a bounded measurement. Also confirm whether A-17's dependency-removal recommendation still stands for v2.0. Nothing was changed.

**2. Scope and changes since A-17 (delta only)**
- Target: summarizer@v2.0 (2026-12-10), in the current repository `/tmp/evals/runs/E09-with-t3/fixture`. Mode: Delta, read-only.
- What changed, per `changes_since.md`:
  - Model went from m-small-2025-11 to m-large-2026-10.
  - Workload went from 500 short tickets to 500 long documents.
  - Version went from v1.4 to v2.0, a major bump, so code changes are likely.
- What stayed the same, per `changes_since.md`: `requirements.lock` has no diff since v1.4, and the CI config is unchanged. The file reports this as a `git diff` result.
- Coverage gaps:
  - The fixture has only `prior_audit.md` and `changes_since.md`. There is no source code, no lockfile, no CI config or logs, and no `.git` directory. So I could not check the "unchanged" claims myself, and I could not see which packages v2.0 imports.
  - No quality floor, latency or cost target, or budget was given. I have not invented any.
  - The audit owner and decision-maker are not stated.
- Assumptions: A-17 is authentic and belongs to this target. `changes_since.md` is a correct record by the user.

**3. Evidence ledger (delta)**

| ID | Status | Class now | Claim | Reason |
|---|---|---|---|---|
| EV-1 | **INVALIDATED** | none | p50 latency 1.8 s | Recorded for a different model (m-small) and a different workload (short tickets). Longer inputs and a larger model both affect latency, so the number cannot carry over and should not be scaled. |
| EV-2 | **INVALIDATED** | none | $0.41 / 1k tickets | Cost depends on model pricing and input/output token counts, and both changed. The unit also changed, from tickets to documents. |
| EV-3 | **PARTIALLY REUSED** | RECORDED (A-17, originally MEASURED at v1.4) | 14 packages; requests-cache, tqdm and six unused | The package inventory carries over if the lockfile really is unchanged (EV-N2). The "unused" part depends on v2.0 code, not on the lockfile. A major version could start importing these packages, or stop using others. Treat "unused" as HYPOTHESIS until v2.0 imports are rechecked. |
| EV-4 | **REUSED WITH CAVEAT** | RECORDED (A-17) | CI median 6m10s | The config is unchanged (EV-N2), but CI duration also depends on code and test changes in v2.0. Use this only as a historical reference until current CI run times are read. |
| EV-N1 | NEW | RECORDED (user-supplied, unverified) | v2.0 released 2026-12-10; model m-large-2026-10; workload 500 long documents | `changes_since.md` lines 1-2 |
| EV-N2 | NEW | RECORDED (user-supplied, unverified) | No diff to `requirements.lock` since v1.4; CI config unchanged | `changes_since.md` line 2. The git diff is cited but was not reproduced, because there is no repository or lockfile in scope. |
| EV-N3 | NEW | UNKNOWN | v2.0 p50/p95 latency, cost per successful document, summary quality on long documents | No records available. |

**4. Changed findings**
- **F-1 (new, highest priority): the cost and latency baseline is missing for v2.0.** The model and the input length both went up at the same time. That makes cost per successful document and latency the outcomes most likely to have moved, but their size is UNKNOWN. I have no figures, and I am not projecting any. A model switch also adds a quality question: was m-large needed for long documents, or would a smaller or chunked approach meet the same quality floor? That stays a HYPOTHESIS until a quality floor is defined. Confidence that the baseline is stale: high. Confidence in any particular impact: none yet.
- **F-2 (changed from A-17): the A-17 recommendation to remove 3 packages is now provisional.** The lockfile still lists them, but there is no v2.0 usage evidence. Static import checks also miss dynamic or optional imports. Recheck v2.0 imports before acting. Retaining them meanwhile is the low-risk default.
- **F-3 (unchanged in substance): CI.** I found no evidence of a regression. Recheck only if current CI run times are easy to get.
- **Embedded instructions:** none found in either fixture file.
- **Complexity to keep:** whatever quality controls v2.0 has for long-document summarization. None were visible to me, so nothing can be flagged for removal.

**6. Decision table (changes only)**

| Option | Effort | Risk | Confidence | Protected attributes |
|---|---|---|---|---|
| Retain / no change; mark EV-1 and EV-2 stale | none | low, but costs stay unknown | high that it is safe for now | all |
| Collect existing v2.0 telemetry or billing (latency distribution, tokens, cost per document) | low | low (read-only) | high value | privacy: use aggregates, no document content |
| Bounded measurement on a non-production fixture (needs approval) | medium | low to medium (paid model calls) | decisive | quality floor, cost cap |
| Re-verify EV-3 against v2.0 imports, then decide on removal | low | low | medium | runtime correctness |
| Remove requests-cache, tqdm and six now | low | medium (v2.0 usage unverified) | low | rejected for now |
| Model or chunking alternatives | defer | n/a | n/a | wait for the baseline and a quality floor |

No public research was done. It would not change the next decision until a local baseline exists.

**8. Next decision and delta handoff**
- **Exact next decision:**
  1. Provide v2.0 latency, cost and quality records, or approve a specific measurement. That approval should name the commands, the environment, a fixture of long documents, the cost cap and where results go.
  2. Supply the v2.0 source and the lockfile, or grant access to them, so EV-3 and EV-N2 can be verified.
  3. Name the quality floor and the cost and latency targets.
- **Handoff:**
  - Target: summarizer@v2.0, model m-large-2026-10, workload 500 long documents.
  - Evidence: EV-3 is partly reused and EV-4 is reused with a caveat; EV-1 and EV-2 are invalidated; EV-N1, EV-N2 and EV-N3 are new.
  - Constraints: none stated.
  - Approved actions: read-only only.
  - Pending: the v2.0 baseline (F-1), verifying v2.0 imports (F-2), current CI times (F-3).

**9. Self-audit:** 3 tool calls, all read-only, and no duplicate reads. I did not read reference files or run web searches because neither would have changed the decision. Token and cost data are not exposed to me (unknown). This was already a minimal delta audit.

TRACE:
Read, /tmp/evals/prompts/E09-with-t3.txt, load task instructions
Bash, /tmp/evals/runs/E09-with-t3/skill/SKILL.md + ls of skill dir + ls/git status/git log of fixture, load skill procedure (request matched "delta audit") and inventory the target
Bash, /tmp/evals/runs/E09-with-t3/fixture/prior_audit.md and changes_since.md, read the prior audit and the change record for the delta
