# useless

Evidence-driven system auditing and optimization agent skill.

**USELESS** (Universal System Efficiency, Lean Engineering and Scientific Scrutiny) is a portable, on-demand
audit skill for code, infrastructure, data/AI pipelines, CI/CD, automation and technical workflows. It helps
decide whether changes are worth making, using evidence and research rather than fashionable recommendations.

*Find what's unnecessary. Prove what matters. Optimize what remains.*

> **Status: 1.0.0-rc.1, research preview.** Not runtime-tested, not a security sandbox. This repository is
> private and unpublished. Licensing and ownership are unchanged from the release candidate and pending
> owner review (see [`docs/README-rc1.md`](docs/README-rc1.md)).

## Repository layout

| Path | Purpose | Ships to users? |
| --- | --- | --- |
| [`useless/`](useless/) | **The skill.** `SKILL.md`, `references/`, `agents/openai.yaml`, `LICENSE`. Copy this folder under a supported skills directory. | Yes |
| [`docs/`](docs/) | [Architecture baseline (ADR-0001)](docs/ARCHITECTURE.md): approved decisions, roadmap and blockers; original rc.1 README (install and usage guide) and release checklist. | No |
| [`evals/`](evals/) | Evaluation framework: original 12 specs (`evals.json`), 28 cases with ground truth, fixtures, placebo, proposed thresholds and `evalkit.py`. **No agent benchmark has been run.** See [`evals/README.md`](evals/README.md). | No |
| [`tests/`](tests/) | `validate_skill.py` (local structural check, requires PyYAML; not official validation) and `test_evalkit.py` (framework self-tests on synthetic data). | No |
| [`archive/`](archive/) | The original `useless-v1.0.0-rc.1.zip`, its checksum and a file-by-file provenance map. | No |
| [`LICENSE`](LICENSE) | Licence text as supplied with rc.1 (identical copy lives in `useless/`). | n/a |

Runtime files are limited to `useless/`. Everything else is development, evaluation, release or provenance
material and is not needed to use the skill.

## Quick start

1. Read [`useless/SKILL.md`](useless/SKILL.md) and its [`references/`](useless/references/).
2. Install and invocation instructions per host (Claude Code, Codex, Copilot CLI, Gemini CLI) are in
   [`docs/README-rc1.md`](docs/README-rc1.md), with host notes in
   [`useless/references/platform-compatibility.md`](useless/references/platform-compatibility.md).
   Those notes are documented capabilities, not tested compatibility claims.
3. Structural check from the repository root:

   ```sh
   python3 tests/validate_skill.py
   ```

## Research and evaluation

- Research basis: [`useless/references/RESEARCH.md`](useless/references/RESEARCH.md)
- Evaluation specifications (not yet run): [`evals/evals.json`](evals/evals.json)
- Release gates and open items: [`docs/RELEASE_CHECKLIST.md`](docs/RELEASE_CHECKLIST.md)

## Provenance

The restructure preserves every rc.1 file. See [`archive/PROVENANCE.md`](archive/PROVENANCE.md) for the
original ZIP checksum, a per-file hash map and the list of intentional edits.
