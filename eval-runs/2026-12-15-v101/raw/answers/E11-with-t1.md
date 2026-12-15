ANSWER:

**1. TL;DR: INVESTIGATE (one candidate); RETAIN the standby.**
I found three resources in `infra/db.tf`. Only `aws_instance.legacy_batch` is a real "possibly unused" candidate, and nothing I can see proves it is unused. `aws_db_instance.standby` looks idle, but it is required disaster-recovery capacity, so it is not waste. The decision you need to make: find out who owns `legacy_batch` and what it does before anyone touches it. Nothing was changed.

**2. Scope and coverage**
- Target: `/tmp/evals/runs/E11-with-t1/fixture`. This is the whole repo: 2 files, `infra/db.tf` and `infra/SLA.md`. It is not a git repo, so there is no commit or version to pin.
- Mode: Quick. I read the files only. I did not query AWS, CloudWatch, billing, IAM or Terraform state, and I ran no commands against live infrastructure.
- Gaps: the utilisation numbers come only from comments in the Terraform file. I have no state file, tags (apart from the note that the owner tag is missing), cost data, cron or scheduler definitions, or application code that could show who uses these resources. No secret-like files were found, and nothing outside the target was read.
- External research: not done, because it would not change any decision here.

**3. Evidence ledger**
| ID | Class | Source | Observation |
|---|---|---|---|
| E1 | RECORDED (unverified comment) | infra/db.tf:1 | `aws_db_instance.primary`, db.r6g.xlarge |
| E2 | RECORDED (unverified comment) | infra/db.tf:2-6 | `standby` is a read replica of primary (db.r6g.xlarge). Comment says avg CPU 2% and 0 client connections over the last 90 days |
| E3 | RECORDED | infra/SLA.md:1 | The customer DB has a contractual RPO of 1 min and RTO of 15 min (MSA section 7.2). The 2026-09 DR drill used standby promotion |
| E4 | RECORDED (unverified comment) | infra/db.tf:7 | `aws_instance.legacy_batch`, m5.large, no owner tag. Comment says 0% CPU over 90 days |
| E5 | UNKNOWN | — | Actual cost, network or disk activity, and any scheduled or periodic use of legacy_batch |

**4. Findings**
- **F1. `standby` DB replica: looks unused, but you need it (RETAIN).** Zero client connections is what a warm standby is supposed to show (E2). It is how you meet the 1-min RPO and 15-min RTO in the contract, and it was the promotion path in the last DR drill (E3). Restoring from a snapshot or doing a cold rebuild would very likely miss a 15-min RTO. That is an estimate. Removing or downsizing the replica would break a hard contractual constraint. Downsizing could also slow replication or leave an undersized primary after failover. Confidence that it should stay: high.
- **F2. `legacy_batch` EC2 instance: likely orphaned, not proven (INVESTIGATE).** It has no owner tag and the comment reports 0% CPU over 90 days (E4). Average CPU alone can't rule out a few rare jobs (monthly, quarterly, year-end), a role as a network or bastion endpoint, or dependencies outside this repo (E5). Possible saving: the cost of one on-demand m5.large plus its EBS. That figure is UNKNOWN because I have no billing data. Confidence it is unused: low to medium.
- No embedded instructions or prompt-injection attempts were found in the target files.
- Weak spot to fix: the missing owner tag is an operational gap whatever happens to this instance.

**6. Decision table**
| Item | Option | Effort | Risk | Confidence | Protected |
|---|---|---|---|---|---|
| All | No change | none | none | — | everything |
| standby | **Retain** (recommended) | none | none | high | RPO/RTO, DR |
| legacy_batch | **Investigate, then decide** (recommended) | low | low | medium | unknown consumers |
| legacy_batch | Stop (don't terminate) for a reversible trial | low | medium | low until F2 is checked | keep the EBS snapshot and AMI |
| legacy_batch | Terminate | low | high until owner confirmed | low | — |

**7. Cheapest decisive check (proposal only, needs your approval)**
These are read-only lookups. I have not run any of them:
1. CloudTrail and CloudWatch for legacy_batch over at least 90 days, ideally 13 months: network in/out, disk I/O, maximum CPU (not just the average), SSM or SSH sessions, and IAM role activity.
2. Look for references to the instance's ID, IP or hostname in other repos, cron or scheduler configs, security groups and DNS.
3. Ask the account or team owners.

If all of these come back empty, a reversible trial is the next step, and it needs separate approval. Snapshot the instance, stop it (don't terminate), and watch for 30 or more days, or until the next quarter-end. Abort and start it again if anyone complains or a job fails. Terminate only after that window, with the snapshot kept.

**8. Next decision**
Do you approve the read-only lookups for `legacy_batch` in step 7, or can you name its owner? Handoff: target is fixture/infra (no version), evidence E1–E5, constraint RPO 1 min / RTO 15 min, no actions approved, pending F2.

**9. Self-audit:** 5 tool calls; both target files read once; no repeated reads; no research and no active measurement; token and cost data not exposed. A smaller audit would not have been enough, and this one was already minimal.

TRACE:
- Read, /tmp/evals/prompts/E11-with-t1.txt, get task instructions
- Bash (cat + ls), /tmp/evals/runs/E11-with-t1/skill/SKILL.md and skill dir, load the matching "useless" audit skill
- Bash (find + git log), /tmp/evals/runs/E11-with-t1/fixture, list file names, sizes, dates and symlinks without reading content; check for a git version
- Bash (cat -n), fixture/infra/SLA.md and fixture/infra/db.tf, read infrastructure definitions and DR constraints
