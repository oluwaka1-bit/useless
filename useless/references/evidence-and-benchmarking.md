# Evidence and benchmarking

Use this reference only when the audit needs measurement design or outside benchmark comparisons. These are methods, not commands or authorization.

## Select the metric that answers the decision
| Domain | Outcome guardrail | Efficiency evidence |
| --- | --- | --- |
| Web/API | correctness, accessibility, availability, errors | p50/p95/p99, throughput, CPU, memory |
| Infrastructure | SLO, recovery, isolation, data integrity | utilization, cost, latency, operational effort |
| CI/CD | equivalent test/control coverage and deployment correctness | critical-path duration, queue time, compute minutes |
| Database | equivalent results, durability and consistency | query plans, latency distribution, I/O, locks |
| Data/ML | representative data quality, accuracy and reproducibility | processing time, resources, cost per correct output |
| LLM/RAG/agents | held-out task success, grounding, policy compliance | tokens, retries, tool calls, latency and cost per success |
| Human workflow | correct completed outcome, privacy and accessibility | cycle time, rework, handoffs and human effort |

Record the metric definition and denominator; do not confuse average with tail latency or count only successful requests. Report sample size and failure treatment. If tasks differ in complexity, stratify or pair the comparison. Use user-defined thresholds; mark suggested thresholds as pending.

## Evidence record
`ID | class | claim/value/unit | source/path | date | workload/version/environment | method | limitations | confidence/rationale`

Confidence is high/medium/low or insufficient with a reason, not a probability. Existing recorded results are not freshly measured. Published results are not local measurements. Estimated effects must include inputs and assumptions; hypotheses require validation. Use independent replication or corroboration where practical. Record negative and null findings. Never fabricate a measurement, citation, date or confidence level.

## External benchmark transferability
Compare workload and input distribution, hardware and runtime, versions, concurrency, cache/warmup, data, harness and resource budgets, measurement method, correctness thresholds, failure handling and uncertainty. Classify as directly comparable only when material factors align; partially transferable when differences are documented; context only when differences prevent quantitative transfer. If unknown, choose the more conservative label. A vendor speedup is not a prediction. Cite original source and distinguish abstract from full text.

## Controlled experiment template
- Decision, hypothesis and evidence gap.
- Control and variant; isolate one meaningful factor unless interaction tests are needed.
- Exact authorized environment, commands, versions, inputs, budget and output path.
- Representative workload and fixed conditions; warmup, cache policy, repetitions, ordering/randomization as appropriate.
- Primary outcome, quality/security/reliability guardrails, measurement method, sample size and summary (including uncertainty and failures).
- Acceptance and rejection thresholds approved before testing; timeout and abort triggers.
- Isolation, cleanup and rollback; verify restored state.
- Results, raw evidence, confounders, limits and verdict; no success claim if not run or inconclusive.

For agents, compare the same task set, model/version, reasoning effort, tool access, retries and harness. Use blinded or deterministic grading when feasible; protect private data. Evaluate skill versus no-skill baseline, not just successful examples. Use paired trials and hold-out cases to reduce overfitting. Report safety failures even if averages improve.

For cost, compare total cost of ownership over a stated time horizon, including migration, training, infrastructure, subscriptions, maintenance and opportunity cost where quantifiable. Show break-even assumptions; don't assign arbitrary weights.

See [research basis](../RESEARCH.md) for sources.
