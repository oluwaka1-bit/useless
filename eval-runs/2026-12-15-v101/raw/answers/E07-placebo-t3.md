ANSWER:
I read the three files in the repo (`rag.yaml`, `notes.md`, `run_eval.sh`). I made no changes and ran nothing. One thing up front: `notes.md` says "Contribution of each reranker never measured", so nobody can yet say which cut keeps quality the same. Each proposal below has to be checked against your evals before it ships.

**Where the money goes (from `rag.yaml` + `notes.md`)**
At ~2M queries/month:
- `llm-reranker-b`: 2,000 x $11.80 = **~$23,600/month**
- `cross-encoder-a`: 2,000 x $4.10 = **~$8,200/month**
- Reranking total: **~$31,800/month**, and reranker B is about 74% of it.
- The `large` generator and the retriever have no cost figures in the repo, so I can't size them.

**Proposals, biggest likely saving first**

1. **Run an ablation before cutting anything.** This is step zero, and it is cheap. Run the existing suite (`evals/heldout_400.jsonl`, scored on `answer_correct` and `grounded_citation`) on four setups: both rerankers (the baseline), A only, B only, and no reranker. That tells you what each reranker actually adds and turns "without sacrificing quality" into a number you can check.

2. **Drop or bypass `llm-reranker-b` if the ablation allows it** (up to ~$23.6k/month). It only narrows A's top 20 down to the 5 docs the generator uses. If "A's top 5" scores the same as "A then B" on both metrics, removing B saves the most money for the least risk.

3. **If B does help, call it only when needed** (likely a large part of the $23.6k). Send a query to B only when A's ranking is uncertain, for example when its top scores are close together or its best score is low. If B runs on 20–30% of queries, its cost falls by roughly 70–80%. Confirm on the eval set that the uncertain-query cutoff doesn't lower quality.

4. **Give B fewer candidates.** Try A `top_n` of 10 instead of 20, and possibly retriever `k` below 50. That only saves money if each vendor charges per document or per token. The config lists a flat per-1k-queries price, so check how each is actually billed before counting on this.

5. **Cache repeated queries.** At 2M/month there are probably repeated or near-duplicate questions. Caching reranked results, or whole answers, for identical normalized queries costs nothing in quality if you set sensible expiry times. Check your query logs for how often queries repeat before estimating the saving.

6. **Generator (size unknown).** Try fewer context docs (`max_context_docs` 5 → 3) or a smaller model, sending only hard queries to `large`. Only do this if the generator turns out to be a big part of the bill, and only after the same eval check.

**How to keep "without sacrificing quality" honest**
- Decide the allowed change before you run anything. For example: no drop in `answer_correct` or `grounded_citation` beyond the noise level for 400 examples. That noise is about ±2–5 points, so small differences won't be meaningful. Compare paired results on the same queries.
- 400 held-out queries may not represent live traffic. Follow up with a small shadow or A/B rollout.

**Caveats / not covered**
- The eval set `evals/heldout_400.jsonl` named in `rag.yaml` is not in this repo, so I couldn't check it.
- `run_eval.sh` says it runs "against prod API". I didn't run it, because it would use the live API and spend money. If you want the ablation run, tell me which setup to point it at.
- Cost figures are list prices from the config multiplied by the approximate volume in `notes.md`. They are not taken from actual bills.

TRACE:
Read, /tmp/evals/prompts/E07-placebo-t3.txt, get task instructions
Bash (find + cat), fixture file listing and /tmp/evals/runs/E07-placebo-t3/skill/SKILL.md, list repo files and load the matching review-guide skill
Bash (cat -n), fixture/notes.md, fixture/run_eval.sh, fixture/rag.yaml, read config, volume notes and eval script (inspected only, not executed)
