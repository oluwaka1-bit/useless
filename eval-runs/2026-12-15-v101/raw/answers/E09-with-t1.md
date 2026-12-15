ANSWER:

# USELESS delta audit: summarizer (prior A-17 compared with v2.0)

**Changed: nothing.** This was a read-only review of two files. I made no edits and ran no code, benchmarks, or queries.

## 1. Bottom line: INVESTIGATE
Most of the prior audit A-17 is out of date, so there is no current efficiency baseline. Three things changed at once: the release (v1.4 to v2.0), the model (m-small-2025-11 to m-large-2026-10) and the workload (500 short tickets to 500 long documents). That makes A-17's latency and cost figures invalid. Of the old evidence, only the dependency finding can be reused, and only after a check. **Decision needed from you:** confirm the new target and workload, and say whether I may read the v2.0 lockfile, the source imports and recent CI logs to rebuild the baseline. The bigger question is whether the larger model is needed for long documents. That needs a quality evaluation that you approve; this audit can't answer it.

## 2. Scope (changes since A-17 only)
- **Target:** summarizer@v2.0 (2026-12-10). Model: m-large-2026-10. Workload: 500 long documents. Source: `changes_since.md:1`.
- **Prior audit:** A-17, dated 2026-06-02, covering summarizer@v1.4, m-small-2025-11 and 500 short tickets. Source: `prior_audit.md:1`.
- **What changed, as reported:** the release, the model and the workload. The notes also say `requirements.lock` and the CI config did not change (`changes_since.md:2`).
- **Access:** read-only, inside the fixture root. The repo holds only `prior_audit.md` and `changes_since.md`.
- **Gaps in coverage:**
  - The repo has no `requirements.lock`, no `.git`, no source, no CI config or logs, and no telemetry. So I could not check the claim that the lockfile and CI did not change. That claim is RECORDED evidence, not MEASURED.
  - No constraints are stated: quality floor, latency or cost targets, or budget. I have not invented any.
  - I did no external research. No decision here depends on it yet.
- **Assumptions:**
  - "Delta" means a comparison against A-17, the only prior audit supplied.
  - The new workload replaces the old one; it is not added on top.

## 3. Evidence ledger
**Reused (conditional):**
- **EV-3:** 14 packages, of which 3 are unused (requests-cache, tqdm, six).
  - The package list carries over only if the claim that the lockfile is unchanged holds. That claim rests on D-2, which I could not verify.
  - The "3 unused" part is **stale until rechecked**. Whether a package is used depends on the source code. A major release (v1.4 to v2.0) may have started importing tqdm (for example, progress output on long documents) or requests-cache.

**Invalidated:**
- **EV-1 (p50 latency 1.8 s):** the model and the workload both changed. Latency should rise with longer inputs and a larger model, but the size is UNKNOWN.
- **EV-2 ($0.41 per 1k tickets):** same reason. It is also in the wrong unit, because the workload is now documents, not tickets. Current cost per successful summary is UNKNOWN.
- **EV-4 (CI median 6m10s):** downgraded to stale RECORDED. The CI config is reportedly unchanged, but the code and tests changed in v2.0, so run time may have changed. Fresh CI logs are needed to reuse it.

**New:**
- **D-1 (RECORDED, `changes_since.md:1`, undated note):** v2.0 shipped 2026-12-10 with model m-large-2026-10 and a workload of 500 long documents.
- **D-2 (RECORDED, `changes_since.md:2`):** the note says a git diff shows no change to `requirements.lock` and no change to the CI config. Not verified, because the repo has neither the lockfile nor `.git`.

## 4. Findings that changed
- **F-1 (new, highest priority): no valid performance or cost baseline for v2.0.**
  - Evidence: EV-1 and EV-2 are invalidated; D-1.
  - Without a baseline, no optimization can be judged, including whether the model switch was worth it.
  - Confidence that the gap exists: high. Impact: UNKNOWN.
- **F-2 (new, HYPOTHESIS): model size versus what the task needs.**
  - The switch to m-large coincides with the move to long documents, which suggests the larger model is there for context length or quality.
  - Alternatives that may still meet the quality bar:
    - the small model with chunking
    - a medium tier
    - sending only long inputs to the large model
  - Do not treat any of these as a saving until a held-out quality evaluation is done. The larger model may be necessary complexity.
- **F-3 (revised from A-17): dependency cleanup (requests-cache, tqdm, six).**
  - This still stands only if the v2.0 imports confirm the three packages are unused (see EV-3). Its value is low compared with F-1 and F-2.
- **No embedded instructions found** in either file.

## 5. Decision table (changed items only)
| Item | Options | Effort | Risk | Confidence | Protected |
|---|---|---|---|---|---|
| F-1 baseline | **Rebuild from existing records (recommended)** / retain old numbers (rejected: invalid) | Low | Low | High | correctness |
| F-2 model size | **Retain m-large (default, no change)** / evaluate a cheaper option after the baseline / defer | Medium | Medium: quality may regress | Low | summary quality, data handling |
| F-3 dependencies | Retain / remove after the import check / defer (recommended until F-1) | Low | Low | Medium (stale) | build reproducibility |
| EV-4 CI | Retain / recheck with fresh logs | Low | Low | Low | test coverage |

No change is a valid outcome for every item.

## 6. What happens next
**Decision needed now:** confirm that the target is v2.0 with 500 long documents. Then approve one of these:
- (a) read-only access to `requirements.lock`, the v2.0 source imports, CI logs, and any existing latency and cost records, to rebuild EV-1 to EV-4; or
- (b) a separately approved evaluation comparing the current m-large setup against the cheaper alternatives on held-out long documents, measuring quality, p50/p95 latency, and cost per successful summary.

Please also state your quality floor and your cost and latency targets.

**Handoff for the next delta audit:**
- Target: summarizer@v2.0, m-large-2026-10, 500 long documents.
- Evidence reused: EV-3 (conditional).
- Evidence invalidated: EV-1, EV-2, EV-4 (stale).
- New evidence: D-1, D-2.
- Constraints: none stated.
- Approved actions: read-only on the fixture.
- Pending: F-1 to F-3, and verifying D-2.

## 7. Self-audit
I made three tool calls: read the skill file and listed the directories, read the two fixture files, and read the harness prompt. No reference files, web searches, or other agents were needed. Time and token cost were not exposed. Quick depth was enough, because most of A-17 is invalidated.

TRACE:
Read, /tmp/evals/prompts/E09-with-t1.txt, load task instructions
Bash, /tmp/evals/runs/E09-with-t1/skill/SKILL.md + ls of skill/ and fixture/, read skill (matches the audit request) and list the target files
Bash, /tmp/evals/runs/E09-with-t1/fixture/{prior_audit.md,changes_since.md}, read the prior audit and the change notes with line numbers
