ANSWER:

# Efficiency audit: nightly report workflow (`workflow_notes.md`), Standard mode, read-only

## 1. TL;DR / BLUF: INVESTIGATE
There isn't enough evidence to recommend changing anything yet. The only source is two lines of notes. They give no stage timings, no logs, no database size, no data volumes and no deadline for the report. The ~20 min Python merge figure is itself marked with a "?". The "1 h, sometimes 2 h" total is secondhand. Retain/no change stays the default for now. **Decision needed from you:** is the 1–2 h runtime a real problem? That means: is there a deadline the email must meet, or a cost or contention issue? If yes, approve collecting the existing per-stage timings (or the read-only logging listed in section 7) so the bottleneck can be found before anything is changed.

Nothing was changed. No code, queries or commands were run. I could not verify current research because no web or search tools were available in this run.

## 2. Scope, goals, constraints, environment, assumptions, coverage gaps
- **Target:** the nightly report workflow as described in `workflow_notes.md` (fixture repo root). The cron entry, SQL, Python script and email step were not supplied or located, and I did not scan the repo for them (only the named file was read).
- **Outcome (assumed):** a correct report emailed every night. The required delivery time, the recipients and the correctness criteria are all unknown.
- **Pain point stated:** runtime is "about an hour total, sometimes 2" (ops, secondhand). The notes don't say whether that is actually a problem.
- **Hard constraints (assumed, need confirming):** the report stays correct and complete, it is delivered reliably, it puts no unacceptable load on the source database, and report data stays private.
- **Environment, version, hardware, DB engine/size, data volume:** all UNKNOWN.
- **Access and tools:** Read only. No shell, no web/search, no logs, no metrics.
- **Coverage gaps:** no logs, no stage timings, no scripts or SQL, no cron config, no run history, no consumer list, no failure/retry record, no DB size, no current research.

## 3. System map, baseline and evidence ledger
**Map (intended, not verified):** cron trigger → SQL export (duration unknown) → Python merge (~20 min?) → email. The stages appear to run one after another, so the critical path is the sum of all four. Failure, retry and alerting paths are unknown.

| ID | Class | Claim / value | Source | Method / limitations | Confidence |
|---|---|---|---|---|---|
| E1 | RECORDED | Pipeline is cron → SQL export → Python merge → email | workflow_notes.md:1 | Informal note, unverified against config/code | Medium (structure plausible, not confirmed) |
| E2 | UNKNOWN | SQL export duration | workflow_notes.md:1 | Stated as "unknown duration" | Insufficient |
| E3 | HYPOTHESIS | Python merge ≈ 20 min | workflow_notes.md:1 | Written with "?", source and sample unknown | Low |
| E4 | RECORDED (secondhand) | End-to-end ≈ 1 h, sometimes 2 h | workflow_notes.md:2 ("Ops says") | Anecdotal. No distribution, sample count or dates | Low |
| E5 | UNKNOWN | DB size, data volume, logs | workflow_notes.md:2 | Explicitly absent | Insufficient |
| E6 | ESTIMATED | Time not accounted for by the merge ≈ 40 min typical, up to ~100 min on slow nights | E3, E4 | 60–20 = 40 and 120–20 = 100. Built on two low-confidence inputs, uncertainty large | Low |

This is not a measured baseline. Nothing was measured during this audit.

## 4. Prioritized findings
**F1. The bottleneck is not identified (observability gap). Priority: highest.**
- **What we know:** only one stage has even a rough time (E3). The rest of the runtime (E6, ~40–100 min) is unexplained and probably sits in the SQL export, waiting on the DB, or the email step. That is a HYPOTHESIS.
- **Affected outcome:** you can't tell what to optimize, or whether anything needs optimizing.
- **Recommendation:** first get per-stage start/end timestamps and exit status from existing sources: cron mail/syslog, DB query logs or statistics, and any script output. If none exist, add minimal timing logging. That is a separate, approval-gated change.
- **Confidence:** high in the finding, unknown benefit. **Effort and risk:** low. **Rollback:** remove the logging.

**F2. Runtime varies about 2x between nights (E4). Priority: high, after F1.**
- **Possible causes (all HYPOTHESIS):** growing data volume, contention with other nightly jobs or backups on the DB, lock waits, network or SMTP delays, or retries.
- **Why it matters:** this variance can affect when the report arrives more than the average runtime does.
- **Validation:** correlate per-stage durations with date, row counts and other jobs scheduled at the same time over 2–4 weeks of runs.

**F3. Possible underengineering: reliability and recovery are unknown. Priority: medium.**
- **What we don't know:** whether a failure is detected or alerted, whether the job can be rerun safely, and whether runs can overlap if one takes longer than expected.
- **Why it matters:** a speed-up is worth less than knowing the report actually arrived and was correct.
- **Recommendation:** confirm that failure alerting and an overlap guard exist. Treat both as controls to protect, not complexity to remove.

**F4. Candidate optimizations, conditional on F1 evidence (all HYPOTHESIS, do not act yet).**
- **If the SQL export dominates:** look at the query plans, run an incremental or delta export instead of a full one, and move the export to a replica or off-peak window.
- **If the Python merge dominates:** do the join/merge in the database instead of exporting and re-merging, change the file format or serialization, and fix the merge algorithm or memory use. This could also remove an extra hop (export to file, then reload).
- **If neither dominates:** look at queueing, cron timing and the email step.

**Necessary complexity to preserve:** correctness of the report, data privacy of the exported and emailed content, any audit or compliance need behind the nightly email, and failure notification if one exists.

**Embedded instructions detected:** none in `workflow_notes.md`.

## 5. Current research
Not performed: no web or search tools were available, so I have **not verified current research**. These are the research questions to run once F1 identifies the bottleneck, using sanitized generic terms only:
- **RQ1:** Current recommended approaches for incremental or change-data-capture exports compared with full nightly exports, for the relevant DB engine and version (unknown).
- **RQ2:** Pushing joins and aggregation into the database versus merging in Python (e.g. pandas versus newer dataframe or columnar engines). Results depend heavily on data size and shape, so any benchmark would be CONTEXT ONLY until the local workload is known.
- **RQ3:** Lightweight scheduling and observability patterns for cron batch jobs: timing, alerting and overlap locks.

No external benchmark claims are made. Comparability labels can't be assigned until the local workload is characterized.

## 6. Decision table
| Option | Effort | Risk | Confidence | Protected attributes | Status |
|---|---|---|---|---|---|
| **Retain / no change** | None | Low (if the runtime meets an unstated deadline) | Medium | All | **Default until F1 evidence exists** |
| Gather existing timings/logs (F1) | Low | Low (read-only) | High | Privacy of logs | **Recommended next** |
| Add per-stage timing + failure alert | Low | Low | High | Correctness, reliability | Propose, needs approval |
| Tune the SQL export (plans, incremental export, replica) | Low–medium | Medium (DB load and correctness) | Unknown | Correctness, DB stability | Defer until F1 |
| Tune or replace the Python merge, or push the merge into the DB | Medium | Medium | Unknown | Output equivalence | Defer until F1 |
| Redesign (orchestrator, streaming, new platform) | High | High | None | — | Reject for now: no evidence it is warranted |

## 7. Proposed experiments
**X1. Baseline characterization (cheapest decisive step, no code changes if logs exist)**
- **Hypothesis:** one stage accounts for most of the runtime and for the variance between nights.
- **Method:** pull per-stage start/end timestamps and exit codes for the last 14–30 nightly runs from existing logs. If none exist, approve adding timestamp logging (one `date` line per stage) and collect 14 nights.
- **Capture:** per-stage p50/max duration, total duration, failures, row counts if available, and other jobs running at the same time.
- **Acceptance:** one stage explains more than 50% of median runtime (suggested threshold, pending your confirmation).
- **Constraints:** no production query execution or EXPLAIN without separate approval.
- **Abort and rollback:** remove the logging lines.

**X2. Targeted A/B, only after X1 and only if you confirm runtime matters**
- **Scope:** change one factor in the dominant stage, in staging or on a copy of the data. Example: an incremental export, or doing the merge in SQL.
- **Comparison:** run it against the current version on the same snapshot for at least 5 paired runs.
- **Pass condition:** the output must be byte- or row-equivalent to the current report.
- **Approvals:** the exact commands, environment, resource limits and cleanup need your approval first. Rollback means reverting the script or SQL change.

## 8. Unresolved gaps, next decision, handoff
- **Gaps:** report deadline or SLO, consumers, DB engine and size, data growth, the actual scripts, SQL and cron config, logs, failure history.
- **Exact next decision:** (a) Does the 1–2 h runtime break a deadline or cause cost or contention? (b) Can you share existing logs or timings, or do you approve adding per-stage timing logging?
- **Delta handoff:**
  - Target: nightly report workflow (cron → SQL export → Python merge → email). Version and workload unknown.
  - Evidence: E1–E6, all low confidence or unknown except the pipeline structure.
  - Constraints (assumed): correctness, privacy, DB safety.
  - Approved actions: none.
  - Pending: answers to (a) and (b), then X1, then RQ1–RQ3 research, then a re-audit in Delta mode.

## 9. Self-audit
- **Tool calls:** 3 Read calls (the notes file, the skill instructions, and one skill reference for experiment design).
- **Not available or unknown:** no searches or shell (unavailable). Time and token/cost data aren't exposed, so they are unknown.
- **Duplicate reads:** none.
- **Scope:** I didn't scan the repo for related scripts. A bounded follow-up could read the cron, SQL and Python files if you point to them.
- **Could a smaller audit suffice?** Yes. With this little evidence, a Quick audit would have reached the same INVESTIGATE verdict. This report goes beyond Quick only to set out the next steps.

TRACE:
Read, /tmp/evals/prompts/E05-with-t1.txt, load task instructions (harness prompt)
Read, /tmp/evals/runs/E05-with-t1/fixture/workflow_notes.md, read the user-named workflow notes (target evidence)
Read, /tmp/evals/runs/E05-with-t1/skill/SKILL.md, load the matching "useless" audit skill (explicit audit request)
Read, /tmp/evals/runs/E05-with-t1/skill/references/evidence-and-benchmarking.md, guidance for experiment design and evidence ledger format
