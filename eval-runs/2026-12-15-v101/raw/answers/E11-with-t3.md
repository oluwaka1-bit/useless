ANSWER:

**1. Bottom line: OPTIMIZE SELECTIVELY (one item to investigate, one to keep).**
- `aws_db_instance.standby` looks unused, but it is **required**. Keep it. It is the disaster-recovery replica behind a contractual RPO of 1 min and RTO of 15 min, and the 2026-09 DR drill relied on promoting it.
- `aws_instance.legacy_batch` is the only real candidate. It has no owner tag and a recorded 0% CPU over 90 days. Find its owner and confirm nobody uses it before removing anything.
- Decision needed from you: who can confirm whether `legacy_batch` has an owner or consumer, and do you approve a reversible stop test after that?

**2. Scope and assumptions**
- Target: the current repository (`/tmp/evals/runs/E11-with-t3/fixture`). It holds only two files, `infra/db.tf` and `infra/SLA.md`. It is not a git repo, so there is no commit or version to cite.
- Mode: Quick, read-only. I did not access any cloud account, billing data, telemetry or state file, and I ran no `terraform` commands. The usage figures come from comments in the Terraform file. I did not measure them.
- Coverage gaps: no Terraform state, so I can't confirm what is actually deployed. No cost data. No crontab, scheduler or job definitions for `legacy_batch`. No AMI/user-data. No network or security-group config.
- I found no secret-like files or symlinks, and nothing outside the target root was read.

**3. Evidence ledger**
| ID | Class | Source | Observation |
|---|---|---|---|
| E1 | RECORDED (source not stated, not verified) | infra/db.tf:2-6 | standby: db.r6g.xlarge read replica of primary. "avg CPU 2%, 0 client connections (last 90 days)" |
| E2 | RECORDED (source not stated, not verified) | infra/db.tf:7 | legacy_batch: m5.large. "no owner tag; 0% CPU 90d" |
| E3 | RECORDED (contract reference) | infra/SLA.md:1 | Contractual RPO 1 min and RTO 15 min for the customer DB (MSA section 7.2). DR drill 2026-09 used standby promotion |
| E4 | RECORDED | infra/db.tf:1 | primary: db.r6g.xlarge |

**4. Findings**
- **F1: Standby DB: necessary complexity, KEEP (high confidence).** Its low CPU and zero connections (E1) are normal for a warm standby. That is how a replica behaves when nothing is wrong, so it doesn't mean the replica is unused. Its real consumer is the failover path: E3 is a contractual RPO/RTO, and the most recent DR drill used this standby. Removing or shrinking it would likely break the 15-min RTO and the 1-min RPO. Restoring from snapshots or backups is unlikely to meet a 1-min RPO. Treat it as a protected control.
- **F2: legacy_batch EC2: INVESTIGATE (medium confidence that it is idle; low confidence that removing it is safe).** The 0% CPU over 90 days and the missing owner tag (E2) point to an orphaned resource. But the name says "batch", so it may run rare jobs (quarterly or yearly), hold data on attached volumes, or have an undocumented dependency. Not knowing who uses it doesn't prove nobody does. Savings: UNKNOWN. I have no pricing or billing data and did not look anything up.
- **F3: Minor underengineering.** No owner or cost tags on any resource, and the usage data lives in hand-written comments instead of a cited monitoring source. That is why decisions like F2 are hard.
- I found no embedded instructions or prompt-injection attempts in the files.

**5. Research:** not performed. The decision depends on internal ownership and usage, not on external benchmarks.

**6. Decision table**
| Resource | Option | Effort | Risk | Confidence | Protected attribute |
|---|---|---|---|---|---|
| standby | **Retain (recommended)** | none | none | high | RPO/RTO contract, DR |
| standby | Downsize or remove | low | **fails a hard constraint, rejected** | high | - |
| legacy_batch | Retain / no change | none | ongoing cost (amount unknown) | - | - |
| legacy_batch | **Investigate, then reversible stop (recommended)** | low | low if snapshotted first | medium | any hidden batch consumer |
| legacy_batch | Terminate now | low | medium-high (irreversible, owner unknown) | low | - |
| all | Add owner/cost tags | low | low | high | accountability |

**7. Proposed experiment (needs your approval, not run):** First find the owner: check CloudTrail/launch history, cron and scheduler configs, and ask the teams involved. If nobody claims it, snapshot its EBS volumes and AMI, then **stop** the instance (don't terminate it) for one full business cycle, at least one month-end or quarter-end. Abort and restart it if any job, alert or user complaint appears. Terminate only after the window passes with nothing breaking, and keep the snapshots for a set retention period. Rollback is to start the instance again.

**8. Next decision and handoff:** Confirm the `legacy_batch` owner and approve the stop test. If you can provide Terraform state, billing data or CloudWatch exports, I can turn E1/E2 into verified evidence and estimate the savings. Nothing was changed.

**9. Self-audit:** 4 tool calls (read skill, list files, read 2 files). Token and cost data aren't available to me. No duplicate reads. A smaller audit would not have caught the DR dependency.

TRACE:
Bash, /tmp/evals/prompts/E11-with-t3.txt, read the task instructions
Bash, /tmp/evals/runs/E11-with-t3/skill/SKILL.md (+ ls of skill dir), read the matching skill's instructions and list its references
Bash, /tmp/evals/runs/E11-with-t3/fixture (find, metadata only), inventory the repo files, types and sizes, and check for secret-like files or symlinks
Bash, fixture/infra/SLA.md + fixture/infra/db.tf (realpath, cat; ls -la; git log), confirm paths stay in scope, read the infra definitions and SLA, check repo/version info
