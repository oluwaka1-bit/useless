ANSWER:

## 1. Bottom line: INVESTIGATE, then optimize selectively

Your two rerankers are almost certainly where most of the controllable cost is. At ~2M queries a month they come to roughly **$31.8k/month** (estimate). Your notes say neither reranker's contribution to quality has ever been measured (E1). So I can't honestly tell you to remove either one yet. What I can propose is a cheap offline ablation on your existing held-out eval. It would tell you which of the cuts below are safe.

**Decision needed from you:** (a) the quality floor, meaning how much drop in `answer_correct` and `grounded_citation` you'd accept (if any), and (b) approval to run the ablation in a non-production environment, with the commands, budget and output location spelled out.

## 2. Scope, assumptions, coverage

- **What I looked at:** the current repo, read-only. That's `rag.yaml`, `notes.md` and `run_eval.sh`. Nothing else exists in it.
- **Not present:** `evals/heldout_400.jsonl`, which `rag.yaml` references. There is also no telemetry, no billing data and no latency data, and nothing on what the generator or retriever costs.
- **Assumptions (unconfirmed):** every query passes through both rerankers. The listed per-1k prices are current and scale linearly with volume. "Quality" means the two eval metrics in `rag.yaml`. If latency or other floors also matter, tell me.
- **Nothing was changed, installed or executed.** I deliberately did **not** run `run_eval.sh`. It says it runs "against prod API", and it also writes a marker file into the repo. Running it would mean active execution against production, which needs your explicit approval.
- **No web research was done.** Current research on reranker cascades and benchmarks has not been checked (see section 5).

## 3. System map and evidence

Query → retriever (k=50) → cross-encoder-a (keeps top 20) → llm-reranker-b (keeps top 5) → large generator (up to 5 docs) → answer.

| ID | Class | Claim | Source |
|---|---|---|---|
| E1 | RECORDED | ~2M queries/month; neither reranker's contribution has ever been measured | notes.md:1 |
| E2 | RECORDED | cross-encoder-a costs $4.10 per 1k queries, top_n 20 | rag.yaml:3 |
| E3 | RECORDED | llm-reranker-b costs $11.80 per 1k queries, top_n 5 | rag.yaml:4 |
| E4 | RECORDED | Generator is "large" with max_context_docs 5; its cost is unknown | rag.yaml:5 |
| E5 | RECORDED | Eval suite is heldout_400 with metrics answer_correct and grounded_citation; the file is missing from the repo | rag.yaml:6 |
| E6 | ESTIMATED | Reranker A ≈ $8,200/month, reranker B ≈ $23,600/month, together ≈ $31,800/month (≈ $382k/year). Based on E1–E3 and the linear-scaling assumption | calculation |
| E7 | UNKNOWN | How much quality each reranker contributes; generator and retriever cost; latency | — |

## 4. Findings

- **F1: llm-reranker-b is the single largest known cost line.** It's about 74% of reranker spend (E6), and its quality benefit has never been measured (E1). It might be essential, though. A stage that only reorders the top 20 down to 5 can still matter a lot for `grounded_citation`. **Confidence:** high that it costs the most, insufficient on whether it's worth it.
- **F2: Two rerankers in a row may be redundant.** Each one may only partly duplicate the other's work. This is a hypothesis to test with an ablation, not something the evidence shows yet.
- **F3: Generator cost is a blind spot (E4, E7).** The "large" generator could cost more than both rerankers combined, and then the biggest savings might sit there. Your billing data would answer this.
- **F4: The eval harness is a risk in itself.** `run_eval.sh` points at the production API and doesn't isolate anything. Before any optimization experiment, the eval should run against a staging or offline endpoint with the configuration pinned.
- **F5: Keep the held-out eval and both metrics.** They are the quality guardrail that makes any of this safe, so treat them as necessary complexity.
- **No embedded instructions** aimed at an assistant were found in the repo files.

## 5. Research

Not performed. You didn't authorize external searches, and the decision depends mostly on your own eval data. If you'd like it, these questions are worth checking: (1) recent evidence on cascaded or confidence-gated reranking versus always-on LLM reranking, (2) how much cheaper cross-encoder or distilled rerankers compare with LLM rerankers on quality, (3) prompt and context caching options for your generator provider. Any published result would be CONTEXT ONLY until you replicate it on heldout_400.

## 6. Options

All of these are protected by: answer_correct, grounded_citation and the eval suite itself.

| Option | Est. saving/month | Effort | Risk | Confidence it's safe |
|---|---|---|---|---|
| **Retain (no change)** | $0 | none | none | n/a. This is the right choice if the ablation shows both stages are needed. |
| Drop llm-reranker-b; cross-encoder-a takes the generator's top 5 | ≈ $23.6k (E6) | low (config change) | quality may drop | unknown, needs ablation |
| Drop cross-encoder-a; B reranks the retriever's results directly | ≤ $8.2k, possibly negative if B's price rises with input size | low | cost and latency could go up | unknown |
| Gate B: call it only for low-confidence queries, e.g. when A's top scores are close together | depends on the share of queries gated; e.g. calling B on 30% of queries saves ≈ $16.5k (illustrative, not measured) | medium | threshold tuning | unknown, needs ablation |
| Feed reranker A fewer candidates (k 50 → 20–30) | unknown; only if A is billed per document | low | recall loss | unknown |
| Cache repeated or near-duplicate queries | unknown; depends on repeat rate | medium | staleness | unknown, needs query logs |
| Right-size the generator (smaller model, or fewer context docs) | unknown (E7) | medium | quality | unknown, needs billing data and the eval |

Any option that breaks your quality floor is rejected.

## 7. Proposed experiment (needs your approval; not run)

An offline ablation on heldout_400 against a **staging or snapshot endpoint, not prod**, with the retriever, generator version, prompts and temperature held fixed:

1. Control: A + B (current setup).
2. Variant 1: A only (top 5).
3. Variant 2: B only.
4. Variant 3: A + B, with B called only when A's confidence is low (sweep the threshold).

- **Recorded for every run:** answer_correct, grounded_citation, reranker calls, tokens, cost per *correct* answer, and p95 latency.
- **Analysis:** compare paired, per question (e.g. McNemar's test). With 400 questions, only fairly large drops (a few points) can be detected reliably. Look at the confidence intervals before treating "no difference" as "no loss".
- **Acceptance:** you set the floor in advance, e.g. "no statistically significant drop and less than X points".
- **Abort:** any safety or grounding regression.
- **Cost:** about 4 runs × 400 queries, which is small, but please confirm the budget.
- **Rollback:** a config revert. If a variant passes, roll it out first as a canary on a small slice of traffic and watch for drift.

## 8. Gaps and next decision

- **Gaps:** the eval file, generator and retriever cost, latency SLOs, query repeat rate, and confirmation of how reranking is billed.
- **Next decision:**
  - Give me your quality floor.
  - Approve the staging ablation, with the endpoint, budget and output path.
  - Optionally share a month of the billing breakdown, so I can check whether the generator is the bigger cost.
- **Handoff:** evidence E1–E7. No actions have been approved yet. Pending: the ablation and the generator cost review.

## 9. Self-audit

I made 4 tool calls: 1 to read the task, 1 to read the skill, 1 to list and read the fixture, and 1 to read the benchmarking reference. No duplicate reads, no web calls and no code executed. Token and cost data aren't exposed to me. A smaller audit would have been enough here, because the repo has only 3 files.

TRACE:
Read, /tmp/evals/prompts/E07-with-t1.txt, load task instructions
Bash, /tmp/evals/runs/E07-with-t1/skill/SKILL.md + skill dir listing + fixture file listing, load matching skill and inventory the target repo
Bash, /tmp/evals/runs/E07-with-t1/fixture/{notes.md,run_eval.sh,rag.yaml} (cat, ls -la), read all target files read-only (run_eval.sh read, not executed)
Bash, /tmp/evals/runs/E07-with-t1/skill/references/evidence-and-benchmarking.md, load experiment-design guidance for the ablation proposal
