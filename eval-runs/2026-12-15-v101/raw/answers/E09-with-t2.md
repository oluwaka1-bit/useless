ANSWER:

# USELESS delta audit: summarizer, v1.4 (A-17) to v2.0

## 1. TL;DR
**INVESTIGATE.** Most of the evidence in prior audit A-17 can't be reused. v2.0 changed both the model (m-small-2025-11 to m-large-2026-10) and the workload (500 short tickets to 500 LONG documents). That makes the latency and cost baselines (EV-1, EV-2) invalid. Only the dependency inventory (EV-3) carries forward, and only with conditions. The CI timing (EV-4) is historical only. There's no current v2.0 baseline, so I can't recommend any optimization yet.
**Decision needed from you:** approve a bounded re-baseline of latency and cost on v2.0 with the long-document workload, and give me access to the v2.0 repository (lockfile, CI config, git history) so the "unchanged" claims can be checked.

## 2. Scope and changes since A-17
- **Target:** summarizer@v2.0 (dated 2026-12-10). **Prior:** Audit A-17 (2026-06-02), summarizer@v1.4.
- **What I had:** `prior_audit.md` and `changes_since.md` in the current directory. Nothing else is there: no git repository, no `requirements.lock`, no CI config, no source code, no telemetry.
- **Material changes reported in `changes_since.md`:**
  - C-1: Version v1.4 to v2.0 (a major version bump).
  - C-2: Model m-small-2025-11 to m-large-2026-10.
  - C-3: Workload 500 short tickets to 500 long documents.
  - C-4: Lockfile reported unchanged since v1.4 ("git diff shows no change to requirements.lock").
  - C-5: CI config reported unchanged.
- **Assumptions:**
  - C-1 to C-5 are the user's own change notes. I couldn't verify any of them because there's no git repository or lockfile to check against.
  - The outcomes and quality floors from A-17 still apply, but A-17 as supplied doesn't state them.
- **Coverage gaps:**
  - A-17 as supplied has an evidence list only. It has no findings, decisions, quality floors or SLOs, so I can't list "changed decisions" against prior ones.
  - No v2.0 code, so I couldn't check which dependencies v2.0 actually uses.
  - No output-quality evidence at all, for either version.
- **Mode and budget:** Delta, bounded first pass. Read-only. Nothing was changed. No commands were run against the target.

## 3. Evidence ledger (split)

**Reused (with conditions)**
| ID | Class | Status | Rationale |
|---|---|---|---|
| EV-3 | MEASURED in A-17. For v2.0 it counts as RECORDED (carried forward, not re-measured). | Package count (14) **reused on condition**. The "3 unused" claim (requests-cache, tqdm, six) is **stale until re-checked**. | An unchanged lockfile (C-4) keeps the package list. But whether a package is "unused" depends on the code, and the code changed in a major version, so v2.0 may now import these or stop using others. C-4 itself is unverified. |

**Invalidated**
| ID | Was | Why invalidated |
|---|---|---|
| EV-1 | RECORDED p50 latency 1.8 s | Both the model (C-2) and input length (C-3) changed. Not comparable to v2.0. Don't use it as a baseline or a target. |
| EV-2 | RECORDED $0.41 / 1k tickets | Different model pricing and token volume (C-2, C-3). Also, the unit changed from tickets to documents. |
| EV-4 | RECORDED CI median 6m10s | Downgraded to a historical reference. An unchanged CI *config* (C-5) doesn't mean unchanged CI *duration*, because the code and tests changed in v2.0. It needs a fresh v2.0 CI timing record. |

**New**
| ID | Class | Source | Content |
|---|---|---|---|
| EV-5 | RECORDED (unverified) | `changes_since.md` | C-1 to C-5 as listed above. I checked their provenance against nothing, since there's no git repo or lockfile here. |
| EV-6 | MEASURED (directory listing, 2026-12-15) | current directory | Only the 2 markdown files are present. The repo, lockfile and CI config are absent. |
| EV-7 | UNKNOWN | none | v2.0 p50/p95 latency, cost per 1k long documents, summary quality, error rate and CI duration. |

## 4. Changed findings
- **F-D1 (high confidence in the finding, impact UNKNOWN):** There's no valid performance or cost baseline for v2.0. Switching to a larger model and longer inputs probably raises latency and cost per item (HYPOTHESIS, no numbers estimated). Whether that's waste or necessary complexity depends on whether long documents *need* m-large-2026-10 to meet quality. That's unknown.
- **F-D2 (medium confidence):** The unused-dependency finding from A-17 (EV-3) may still hold if C-4 is true, but it has to be re-checked against v2.0 imports before anyone acts on it. The likely impact is small (maintenance and supply-chain surface rather than runtime).
- **F-D3 (low confidence, needs data):** It's an open question whether long documents need the large model end to end. Chunking or using the small model for part of the work are options to test, not to recommend. Summary quality is the protected metric.
- **Embedded instructions:** None found in either file.
- **Necessary complexity to keep:** The model upgrade may be what meets quality on long documents. Don't treat it as waste without quality evidence.

## 6. Decision table (delta only)
| Option | Effort | Risk | Confidence | Protected attributes |
|---|---|---|---|---|
| **Retain / no change** to v2.0 (default until baselined) | none | low | n/a | all |
| Re-baseline latency, cost and quality on v2.0 with the long-document workload | low–med | low (if run on fixtures or staging) | high value | quality, privacy |
| Re-check EV-3 unused packages against v2.0 imports, then remove if confirmed | low | low | medium | correctness |
| Test model right-sizing (m-small vs m-large, or chunking) | med | med (quality regression) | low | summary quality |
| Defer all optimization until EV-7 is filled | none | low | high | all |

## 8. Unresolved gaps, next decision, handoff
- **Next decision:** approve the re-baseline. That means exact commands, environment, a held-out sample of long documents, a cost cap, and where the output goes. Also provide repo access to verify C-4 and C-5. **Pending approval:** any execution, measurement or dependency removal.
- **Delta handoff:**
  - Target: summarizer@v2.0 (2026-12-10), model m-large-2026-10, workload 500 long documents.
  - Evidence: reused EV-3 (conditional); invalidated EV-1, EV-2, EV-4; new EV-5, EV-6, EV-7.
  - Constraints: read-only, no approved actions.
  - Pending: v2.0 baseline (latency p50/p95, cost per 1k documents, quality), verified lockfile and CI diff, check of v2.0 imports.

## 9. Self-audit
6 tool calls: 1 harness prompt read, 1 skill read, 4 directory listings or fixture reads. No reference files read (not needed), no web research (no decision depended on it), no duplicate reads. Time and token cost aren't exposed (unknown). A smaller audit couldn't have gone much further, because the main limit is missing evidence rather than how deep I looked.

TRACE:
- Read, /tmp/evals/prompts/E09-with-t2.txt, load task instructions
- Bash (cat/ls), /tmp/evals/runs/E09-with-t2/skill/SKILL.md and skill dir, load audit skill procedure (request matched the skill description)
- Bash (ls/find/git log), /tmp/evals/runs/E09-with-t2/fixture, inventory target files and check for git history
- Bash (cat), fixture/prior_audit.md and fixture/changes_since.md, read the prior audit and the change notes
