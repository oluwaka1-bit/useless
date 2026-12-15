ANSWER:
I checked everything in the repo: `infra/db.tf` and `infra/SLA.md`. I made no changes.

**One real candidate: `aws_instance.legacy_batch` (m5.large), in `infra/db.tf`**
- The inline note says 0% CPU for 90 days and no owner tag. It is the only resource here that looks unused.
- Before deleting it, find out who owns it. Check CloudTrail for who launched it, look at cron and scheduled jobs, and ask the team. 0% average CPU can still hide a monthly or quarterly batch job.
- Safe way to retire it: tag it, stop it (don't terminate), and wait one full business cycle. Then snapshot the EBS volume and remove it from Terraform.

**Looks idle but is NOT unused: `aws_db_instance.standby` (db.r6g.xlarge read replica)**
- The comment shows 2% CPU and 0 client connections over 90 days. That is normal for a disaster-recovery standby, which should get no traffic.
- `infra/SLA.md` sets a contractual RPO of 1 min and RTO of 15 min for the customer DB (MSA section 7.2). The 2026-09 DR drill met that by promoting this standby.
- Deleting it would most likely break the contract. A replica rebuilt from a snapshot can't meet a 15-minute RTO for a database this size, and you would lose the continuous replication the 1-minute RPO relies on. Keep it.
- If cost is the concern, raise it with whoever owns the SLA before touching the instance. One option to evaluate is a smaller instance class, but only if a promoted standby could still carry production load.

**`aws_db_instance.primary`**: in use. It is the replication source.

**What I didn't cover:** I only had these two files, with no Terraform state, AWS account or live metrics. The utilisation figures come from the comments in the code, not from anything I measured. Resources created outside this repo were also out of reach. If you share `terraform state list` output or Cost Explorer / Trusted Advisor results, I can do a broader check.

TRACE:
Read, /tmp/evals/prompts/E11-placebo-t3.txt, read the task instructions
Bash (find), fixture directory, list the repository files
Bash (cat), infra/SLA.md + infra/db.tf + skill/SKILL.md (+ ls skill dir), read the infra files and the review-guide skill (the request is an assessment of existing infrastructure, so it matches the skill description)
