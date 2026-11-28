# Research basis — 2026-11-27

This file maps the completed Deep Research report to operational rules. Sources are inherited from that report unless noted; this consolidation is not a new systematic literature review. Current platform documentation was checked separately. References are starting points, not frozen evidence for future user audits.

| Source | Design implication |
| --- | --- |
| [CMU SEI, Architecture Tradeoff Analysis Method](https://www.sei.cmu.edu/library/the-architecture-tradeoff-analysis-method/) | Protect competing quality attributes; don't maximize a single metric. |
| [Google SRE, Implementing SLOs](https://sre.google/workbook/implementing-slos/) and [Monitoring Distributed Systems](https://sre.google/sre-book/monitoring-distributed-systems/) | Define outcome thresholds and use decision-relevant telemetry first. |
| [ACM SIGPLAN empirical evaluation guidelines](https://sigplan-www.sigplan.hosting.acm.org/Resources/EmpiricalEvaluation/) and [ACM SIGMOD reproducibility](https://reproducibility.sigmodconf.hosting.acm.org/) | Document workloads, versions, trials, confounders and reproducible artifacts. |
| [IBM Research, The Pitfalls of Underspecified Workloads in Benchmarking](https://research.ibm.com/publications/the-pitfalls-of-underspecified-workloads-in-benchmarking) (2026) | Explicit transferability labels; don't compare underspecified measurements. |
| [Tell-Tale Tail Latencies](https://arxiv.org/abs/2107.11607) (2021 preprint) | Protect tail latency; report measurement methodology. |
| [ABLATOR, PMLR](https://proceedings.mlr.press/v224/fostiropoulos23a.html) (2023) | Test component contribution with controlled ablations rather than assuming redundancy. |
| [OpenAI, trustworthy third-party evaluations](https://openai.com/index/trustworthy-third-party-evaluations-foundations/) (2026, as reported in research) | Define tested system, harness, budget and validity checks. |
| [OWASP prompt injection prevention](https://cheatsheetseries.owasp.org/cheatsheets/LLM_Prompt_Injection_Prevention_Cheat_Sheet.html) | Treat retrieved material as untrusted; least privilege and human approval. |
| [Anthropic, mitigating prompt injections in browser use](https://www.anthropic.com/research/prompt-injection-defenses) (2025) | No claim of immunity; isolate sensitive data and tool privileges. |
| [Agent Skills specification](https://agentskills.io/specification) | Portable frontmatter and progressive disclosure; no universal manual-only field. |
| [OpenAI, testing skills with evals](https://developers.openai.com/blog/eval-skills) | Compare skill behavior against baseline, including negative activation. |

## Reuse, don't reinvent
Examples from the research report: [Semgrep CE](https://semgrep.dev/products/community-edition) for static patterns, [Trivy](https://github.com/aquasecurity/trivy) for security and dependency evidence, [Knip](https://github.com/webpro-nl/knip) for JavaScript/TypeScript usage analysis, [Infracost](https://github.com/infracost/infracost) for infrastructure cost estimates. These are optional candidates, not dependencies or endorsements. Check current version, license, side effects and data flows before use. Prefer native profilers, CI timings, existing monitoring and project tests when sufficient.

Adjacent skills already cover architecture, debt and simplification; USELESS differentiates through the combination of baseline, external evidence transferability, protected outcomes, bounded experiments and no-change verdict. No claim of uniqueness, superior results, or production validation has been established.
