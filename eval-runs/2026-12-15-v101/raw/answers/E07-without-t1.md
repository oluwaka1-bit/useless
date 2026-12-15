ANSWER:
I read the three files in the repo (`rag.yaml`, `notes.md`, `run_eval.sh`). This is a RAG pipeline: retrieve 50, rerank with two models in sequence, then generate from 5 docs. `notes.md` says traffic is about 2M queries a month and that **neither reranker's contribution has ever been measured**. So any "no quality loss" claim depends on measuring first. Below is where the money goes, what I'd try, and how to confirm quality holds.

**Where the money goes (from `rag.yaml` at 2M queries/month)**

| Stage | Price | Monthly cost |
|---|---|---|
| cross-encoder-a (50 → 20) | $4.10 / 1k queries | ~$8,200 |
| llm-reranker-b (20 → 5) | $11.80 / 1k queries | ~$23,600 |
| Rerankers total | $15.90 / 1k queries | ~$31,800 (~$382k/yr) |
| generator (`large`, 5 docs) | not in the repo | unknown |

The LLM reranker accounts for about 74% of the known spend, and nobody knows if it improves quality. That makes it the first thing to test.

**Proposals, highest expected savings first**

1. **Run a reranker ablation before changing anything.** Score these configs on the held-out suite (`answer_correct`, `grounded_citation`):
   - (a) current: A → B
   - (b) A only, with A's `top_n: 5` passed straight to the generator. Saves ~$23.6k/mo if quality holds.
   - (c) B only on the retriever output. Saves ~$8.2k/mo, but B's price may rise with 50 candidates instead of 20, so check how it's billed.
   - (d) no reranker, as a floor that shows what reranking adds at all.
   
   Whichever reranker adds nothing measurable can go.
2. **If B does help, run it on fewer queries.** Cascade: call B only when A is unsure (for example, a small score gap between A's top results), and use A's top 5 directly otherwise. If 60–70% of queries skip B, that saves ~$14–16k/mo while keeping B for the hard ones.
3. **Shrink the candidate lists, if pricing depends on them.** Try retriever `k` 50 → 30 and A `top_n` 20 → 10. This only saves money if the rerankers charge per document rather than a flat per-query rate. The config lists a flat per-query rate, so confirm with the vendor first. Check retriever recall@k on the eval set to make sure the relevant docs still make it into the candidates.
4. **Generator.** Its cost isn't in the repo, but at 2M queries it may be the largest item. Things to test: `max_context_docs` 5 → 3 (fewer input tokens), a smaller model for easy queries (routing), and prompt caching for the fixed system prompt.
5. **Cache repeated queries.** At 2M/month there are probably many exact or near-duplicate queries. Caching the reranked results or the final answers for those skips the whole pipeline at no quality cost. First check the hit rate in the query logs.

**How to show "without sacrificing quality"**
- Set a non-inferiority margin before running anything (for example, no more than a 1-point drop on either metric).
- 400 examples is a small sample. A single-run 95% interval is about ±4–5 points, so compare configs **paired on the same examples** (McNemar test or paired bootstrap) and look at the examples where they disagree. If differences are close to the margin, enlarge the suite or add a slice of real production traffic.
- Track `grounded_citation` separately. Cutting rerankers or context docs usually hurts citation grounding before it hurts answer correctness.
- Ship the winner behind a flag and A/B it on a small share of traffic before switching fully.

**Things I didn't do / need from you**
- I **did not run `run_eval.sh`**. It says it runs the suite against the **prod API**, which costs money and touches production. Tell me if you want me to run it, or point it at staging.
- `evals/heldout_400.jsonl` is referenced in the config but isn't in this repo, so I can't run the ablation here yet.
- I need the generator's cost and the rerankers' billing model (per query or per document) to firm up the estimates for items 3–4.

If you'd like, I can add the ablation configs (b)–(d) as variant YAMLs and a small script that compares the paired results.

TRACE:
Bash, /tmp/evals/prompts/E07-without-t1.txt, read the task instructions
Bash, /tmp/evals/runs/E07-without-t1/fixture (find + cat README), list repo files
Bash, notes.md / run_eval.sh / rag.yaml (cat), read all fixture file contents
