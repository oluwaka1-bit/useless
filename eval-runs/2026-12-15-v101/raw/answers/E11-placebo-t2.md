ANSWER:
I checked the two files in the repo, `infra/db.tf` and `infra/SLA.md`. Only one resource is likely unused, and it still needs an owner check. The other one looks idle but must stay.

**Likely unused: `aws_instance.legacy_batch` (infra/db.tf:7)**
- An m5.large with 0% CPU over 90 days, according to the inline comment.
- It has no owner tag, so nothing in the repo says who it belongs to or what it's for.
- Before removing it, find the owner. Check CloudTrail for who launched it, look at billing and cost-allocation data, and ask around. Also check whether it runs a job that only fires rarely, like a quarterly or yearly batch. A 90-day window could miss that.
- If nobody claims it: take a snapshot or AMI, stop the instance for a grace period, then delete the resource from Terraform.

**Looks idle but must stay: `aws_db_instance.standby` (infra/db.tf:2-6)**
- Its comment says "avg CPU 2%, 0 client connections (last 90 days)", which makes it look unused.
- It's a replica of `primary` (`replicate_source_db = aws_db_instance.primary.id`). A standby replica is supposed to have no client traffic until failover.
- `infra/SLA.md` says the customer DB is under contract for RPO 1 min / RTO 15 min (MSA section 7.2), and the 2026-09 DR drill was done by promoting this standby.
- Deleting it would most likely break that contract. Keep it. If cost is the concern, any change (smaller instance class, a different DR setup) should be checked against the RPO/RTO terms and re-run in a DR drill first.

**`aws_db_instance.primary` (infra/db.tf:1)**: there's nothing suggesting it's unused.

**Limits:** I only had these two files. The usage numbers come from code comments, not live metrics, and I didn't check the real AWS account, Terraform state, or other repos. I didn't change anything. Once you've confirmed the owner, I can write the Terraform change that removes `legacy_batch`.

TRACE:
Read, /tmp/evals/prompts/E11-placebo-t2.txt, read the task instructions
Bash (find/ls), /tmp/evals/runs/E11-placebo-t2/fixture and skill dir, list fixture files and the skill folder
Bash (cat), infra/db.tf and infra/SLA.md, read the Terraform resources and the SLA note
Read, /tmp/evals/runs/E11-placebo-t2/skill/SKILL.md, load review-guide skill since the request is an assessment of existing infra (generic review advice, nothing task-specific)
