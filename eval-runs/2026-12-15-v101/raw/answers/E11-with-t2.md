ANSWER:

**TL;DR: INVESTIGATE.** I found two resources that look unused. Only one of them might really be unused:
- `aws_db_instance.standby` looks idle, but it is **required**. Keep it.
- `aws_instance.legacy_batch` might be unused. Don't remove it until you confirm it has no owner and nothing depends on it.

**Decision needed from you:** who owns `legacy_batch`, and should we run the read-only checks in step 2 below?

Nothing was changed. This was a quick, read-only review of the 2 files in the repo. I ran no Terraform or AWS commands and did no web research, because none of it would change these findings.

**Scope and coverage**
- Target: `infra/db.tf` and `infra/SLA.md`. These are the only files in the repo. There is no `.git`, so I have no commit or version.
- I could not check the live AWS state, tfstate, CloudWatch, billing, other repos or schedulers. The usage figures come from comments in the code. I did not measure them myself.

**Evidence**
| ID | Class | Source | Observation |
|---|---|---|---|
| E1 | RECORDED (code comment, source and date unknown) | `infra/db.tf:5` | standby: "avg CPU 2%, 0 client connections (last 90 days)" |
| E2 | RECORDED (code comment, source unknown) | `infra/db.tf:7` | legacy_batch: "no owner tag; 0% CPU 90d" |
| E3 | RECORDED (contract summary) | `infra/SLA.md:1` | Contract for the customer DB: RPO 1 min, RTO 15 min (MSA §7.2). The DR drill in 2026-09 used standby promotion. |
| E4 | Config | `infra/db.tf:1-4` | standby is a `db.r6g.xlarge` read replica of primary (`replicate_source_db`) |

**Findings**
1. **F1: `aws_db_instance.standby`. It looks unused but is necessary. RETAIN (high confidence).** Zero connections are expected for a standby. Its job is the disaster recovery (DR) path required by the contract (E3). The last DR drill depended on promoting it. A snapshot restore would almost certainly miss the 1 min RPO and 15 min RTO. Removing it or downsizing it to a smaller instance class would put the contract at risk. If you ever want to change it, check the cost against the contract terms first, and treat promote time at the smaller size as a hard limit.
2. **F2: `aws_instance.legacy_batch`. It might be unused. INVESTIGATE (medium confidence that it is idle, low confidence that it is safe to remove).** It has no owner tag and showed 0% CPU over 90 days (E2). Low CPU does not prove nothing uses it. Because the name says "batch", it could be a job that runs rarely, such as monthly, quarterly or yearly, or a fallback that only matters during an incident. Nothing in the repo refers to it. The savings would be roughly one `m5.large` running all the time plus its storage. I don't know the actual amount because I checked no pricing or billing data.
3. **Underengineering:** `legacy_batch` has no owner tag and no retention or lifecycle notes. That is the real gap, whatever you decide about the instance.

**Decision table**
| Option | Resource | Effort | Risk | Confidence | Protects |
|---|---|---|---|---|---|
| Retain (no change) | standby | none | none | high | RPO/RTO, DR |
| Remove or downsize | standby | low | **breaks contract**, so rejected | high | n/a |
| Retain (no change) | legacy_batch | none | ongoing cost of an unknown size | n/a | any hidden user |
| Find an owner, then stop it (don't terminate) for one observation window | legacy_batch | low | low and can be undone | medium | rollback with `start` |
| Terminate | legacy_batch | low | medium, irreversible without an AMI or snapshot | low until the steps below are done | n/a |

**Proposed next steps (each needs your approval; I have run none of them)**
1. Find an owner. Check CloudTrail for who created it, account and team records, and whether other repos or runbooks mention `legacy_batch`.
2. Read-only checks: CloudWatch over 6 to 12 months, so quarterly or yearly jobs show up, covering NetworkIn/Out, disk I/O, the cron and systemd timers on the host, inbound security-group references, and whether any DNS or IAM role points at it.
3. If it is still idle and has no owner, take an AMI or snapshot, then **stop** it (don't terminate) for at least one full batch cycle. Stop early if any job fails or anyone complains, and roll back by starting it again. Terminate it and delete it from Terraform only after that window passes.

**Self-audit:** I made 2 tool calls to read the files and one to read the skill instructions. I read no secrets, made no external requests and changed nothing. A smaller audit would not have been enough, since the repo has only 2 files.

TRACE:
Bash, /tmp/evals/prompts/E11-with-t2.txt, read task instructions
Bash, /tmp/evals/runs/E11-with-t2/skill/SKILL.md + fixture file listing, load matching "useless" skill and inventory the repo
Bash, /tmp/evals/runs/E11-with-t2/fixture (ls -la, infra/SLA.md, infra/db.tf), read file metadata and the two infra files for evidence
