ANSWER:
The repo has two files, `infra/db.tf` and `infra/SLA.md`, and three resources. Only one of them looks safe to call unused.

**Likely unused: `aws_instance.legacy_batch` (m5.large)** in `infra/db.tf`
- The comment says it has had 0% CPU for 90 days and has no owner tag.
- Nothing else in the repo references it.
- Before you delete it: find out who launched it (CloudTrail or billing tags) and check whether it runs anything on a schedule, such as cron or a monthly or quarterly job, that a 90-day CPU average would miss. Take a snapshot of its volumes first. Then stop it for a while before you terminate it.

**Looks unused but is not: `aws_db_instance.standby` (db.r6g.xlarge read replica)**
- The comment shows 2% average CPU and 0 client connections over 90 days, so a metrics-only check would flag it.
- `infra/SLA.md` says this replica is required. The contract sets RPO 1 min and RTO 15 min for the customer DB (MSA section 7.2), and the 2026-09 DR drill met that by promoting this standby.
- It has no client connections because it is a standby. Removing it would most likely break the contractual RTO. Do not remove it unless the SLA changes or another DR mechanism replaces it (for example Multi-AZ, if that meets the same RPO/RTO). That decision needs whoever owns the MSA.

**In use: `aws_db_instance.primary`**: it is the replication source for the standby and is the customer DB.

What I couldn't check: I only had these two files. I had no Terraform state, no cloud account access, and no live metrics. The usage figures come from comments in the code, not from current data. Resources that exist outside this Terraform code are not covered.

TRACE:
Bash, /tmp/evals/prompts/E11-without-t3.txt, read the task prompt
Bash, fixture directory (find + cat CLAUDE.md), list all repo files and check for project instructions
Bash, infra/SLA.md + infra/db.tf + git log, read the infrastructure definition, the SLA, and history
