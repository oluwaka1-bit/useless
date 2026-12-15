ANSWER:

**Short version:** Almost all of the cost you can see is in the two rerankers, about **$31,800/month**, and three quarters of that is `llm-reranker-b`. `notes.md` says nobody has measured what each reranker adds. So the first step is an ablation on your held-out eval, not a config change. If dropping or gating reranker B leaves `answer_correct` and `grounded_citation` where they are, you save up to about $23,600/month.

**Where the money goes** (from `rag.yaml` and `notes.md`, at ~2M queries/month)

| Stage | Setting | $/1k queries | ~$/month |
|---|---|---|---|
| cross-encoder-a | 50 → top 20 | 4.10 | 8,200 |
| llm-reranker-b | 20 → top 5 | 11.80 | 23,600 |
| generator | `large`, 5 docs | not in repo | unknown |

The generator's cost isn't recorded anywhere I could see. It may be as large as the reranker cost or larger, so it's worth getting that number before you rank the options below.

**Proposals, in order**

1. **Measure each reranker first (no risk, decides everything else).** Run `evals/heldout_400.jsonl` with four setups: both rerankers (today's baseline), A only (top_n 5), B only (fed the 50 retrieved docs), and neither (retriever top 5). Compare `answer_correct` and `grounded_citation` on the same questions. Before you run it, agree on how much drop counts as "no loss of quality", for example no more than 1 point on either metric. 400 questions can only detect differences of a few points, so treat a small gap as "no clear difference" and not as proof the two are equal.
2. **If A alone holds quality, drop reranker B.** That saves ~$23,600/month (about 74% of reranker spend), and it's a single config change that's easy to undo.
3. **If B does help, run it only on the queries that need it.** Call B only when A is unsure, for example when the scores of A's top results are close together. Your savings are then roughly B's cost times the share of queries you skip. You'd tune the cutoff on the same eval.
4. **Shrink what each stage handles.** Try retriever `k` 50 → 30 and A's `top_n` 20 → 10. Whether this saves money depends on how each reranker is billed. The config shows a price per query, not per document, so check the pricing model before expecting savings here.
5. **Generator.** Once you know its cost, test a smaller model, or `max_context_docs` 5 → 3, against the same two metrics.
6. **Cache repeated queries.** At 2M queries/month, some are probably repeats. Caching reranked results or answers for exact or normalized repeats cuts spend on every stage. How much it saves depends on your repeat rate, which I couldn't see.

**Guarding quality:** make the held-out eval a required check for every change above, with the agreed threshold. Also watch `grounded_citation` in production for a week after any rollout, because 400 questions may not cover rare query types.

**What I did and didn't do:** I read `rag.yaml`, `notes.md` and `run_eval.sh`. I did **not** run `run_eval.sh`, because its own output says it runs against the prod API. It also references `evals/heldout_400.jsonl`, which isn't in this repo. So every quality effect above is a hypothesis for you to measure, not a result. I can write the ablation configs if you'd like, and you run them wherever the eval is meant to run.

TRACE:
Read, /tmp/evals/prompts/E07-placebo-t2.txt, read task instructions
Bash (find), fixture/, list repository files
Bash (cat), fixture/notes.md fixture/run_eval.sh fixture/rag.yaml, read config, notes and eval script (did not execute script)
Bash (ls/cat), skill/SKILL.md and fixture/ listing, read review-guide skill because request asks for improvement suggestions on existing work; confirm no evals/ directory in fixture
