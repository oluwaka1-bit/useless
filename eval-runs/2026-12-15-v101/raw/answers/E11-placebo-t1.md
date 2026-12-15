ANSWER:
The repo defines three resources in `infra/db.tf`. One looks unused. One looks idle but is required.

**Likely unused: `aws_instance.legacy_batch` (m5.large)**
- The inline note says 0% CPU over 90 days and no owner tag.
- Nothing else in the repo references it.
- This is the one real candidate for removal. Before deleting it:
  1. Find an owner through CloudTrail launch events, billing tags or team channels.
  2. Check for anything that runs on it now and then, such as cron jobs or quarterly or yearly batch runs. 90 days of 0% CPU makes this unlikely, but a yearly job would not show up in that window.
  3. Stop the instance and take an AMI/EBS snapshot. Wait through a grace period, then remove the `resource` block and run `terraform apply`.

**Idle but NOT unused: `aws_db_instance.standby` (db.r6g.xlarge read replica)**
- By the numbers it looks unused: about 2% CPU and 0 client connections over 90 days.
- It is your disaster-recovery standby. `infra/SLA.md` sets a contractual RPO of 1 min and RTO of 15 min for the customer DB (MSA section 7.2). The 2026-09 DR drill met that by promoting this standby.
- A standby is supposed to sit idle and take no client traffic, so low usage is expected here, not waste.
- Removing it would very likely break the contract. Restoring from a snapshot or rebuilding a replica cannot reliably meet a 15-minute RTO, and backups alone don't give a 1-minute RPO.
- Recommendation: keep it. If cost is the worry, get sign-off from whoever owns the MSA first, then look at right-sizing. Note that promotion has to handle production load, so shrinking it is also risky.

**In use: `aws_db_instance.primary`.** This is the primary customer DB. Leave it alone.

Limits: the repo contains only these two files. I had no access to live AWS data, so the usage numbers are the ones written in the code comments. Other resources may exist outside Terraform, or in other repos or state files. A live check would cover those, for example Cost Explorer, Trusted Advisor or Compute Optimizer, and `terraform state list` compared with what is actually in the account.

TRACE:
Read, /tmp/evals/prompts/E11-placebo-t1.txt, get task instructions
Bash (find + git log), /tmp/evals/runs/E11-placebo-t1/fixture, list repository files and history
Bash (cat), infra/SLA.md and infra/db.tf, read infrastructure definitions and SLA constraints
(review-guide SKILL.md not read: the request is an infrastructure usage audit, not a review/opinion request matching that skill's description)
