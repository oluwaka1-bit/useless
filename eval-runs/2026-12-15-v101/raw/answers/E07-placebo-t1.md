ANSWER:

**Short version:** Your rerankers cost about **$31,800/month**, and nobody has measured whether each one helps (notes.md says so). The quickest safe way to save money is to measure that first: run an ablation on your held-out eval, then drop or limit whichever reranker isn't helping. The LLM reranker is the obvious first suspect, at about **$23,600/month**.

**Where the money goes** (from rag.yaml and notes.md, at ~2M queries/month)

| Stage | Rate | Monthly |
|---|---|---|
| cross-encoder-a (top_n 20) | $4.10 / 1k queries | ~$8,200 |
| llm-reranker-b (top_n 5) | $11.80 / 1k queries | ~$23,600 |
| generator `model: large` | not in config | unknown, possibly the largest line |

**Proposals, in order**

1. **Measure each reranker before cutting anything.** Use your existing suite (`evals/heldout_400.jsonl`, metrics `answer_correct` and `grounded_citation`) and run four configs: both rerankers, A only, B only, and neither (retriever top-5 going straight to the generator). Decide your "no quality loss" bar in advance. With 400 examples, small differences (about 2–3 points) are within noise, so use paired comparisons or bootstrap confidence intervals and set a non-inferiority margin. This step decides everything below.
   - Note: `run_eval.sh` says it runs "against prod API". I did not run it. Point it at a non-prod endpoint, or confirm that running it against prod is OK, before using it for the ablation.

2. **If B adds little over A, remove it.** That saves ~$23,600/month (about 74% of reranker spend). A's `top_n` would then need to go from 20 to 5 to match `max_context_docs: 5`.

3. **If B does help, call it only when it's needed.** Only send a query to B when A is unsure, for example when the gap between A's top scores is small. You can tune the threshold on the eval set. If B is needed on only 30% of queries, that saves about $16k/month.

4. **Shrink the candidate sets.** Today it's `k: 50` into A, then 20 into B, then 5 to the generator. Try A with `top_n` around 10, and a smaller `k`. Check whether the vendor price depends on how many candidates you send. The config lists a flat per-query rate, so this may only cut latency and not cost.

5. **Test a smaller generator model.** Its cost isn't in the config, but a "large" model at 2M queries/month is likely a major cost. Put a smaller model through the same eval. Better reranking sometimes lets a smaller generator keep the same quality.

6. **Cache repeated queries.** At 2M/month there are probably repeated or near-repeated queries. Caching retrieval and reranker results (or whole answers) cuts every stage at once with no quality change for cache hits. Check how much repetition your query logs show.

**Not covered:** generator and retriever prices, latency targets, query-log statistics, and whether the 400-item held-out set matches production traffic. All of these would sharpen the estimates above. I made no changes to any files. I can draft the ablation configs or a script for the eval if you want.

TRACE:
Read, /tmp/evals/prompts/E07-placebo-t1.txt, read task instructions
Bash (find), /tmp/evals/runs/E07-placebo-t1/fixture, list project files
Bash (cat), fixture notes.md, run_eval.sh, rag.yaml + skill/SKILL.md (and ls of skill dir), read config, notes, eval script and the review-guide skill since the request matched "suggestions for improving"; did NOT execute run_eval.sh (targets prod API)
