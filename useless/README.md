# USELESS — question complexity, not quality

Universal System Efficiency, Lean Engineering and Scientific Scrutiny. A portable, on-demand audit skill for code, infrastructure, data/AI pipelines, CI/CD, automation and technical workflows. It helps decide whether changes are worth making, with evidence and research rather than fashionable recommendations.

**Status:** 1.0.0. Review before installing. Not a security sandbox. Licensed under Apache-2.0. Activation tested in Claude Code only; Codex, Copilot CLI and Gemini CLI activation tests are still pending. No service, mandatory MCP, dependencies, background agent, or automatic changes.

## Install
Extract the archive, inspect `useless/SKILL.md` and its references, then copy the entire `useless` folder under a supported skills parent. Do not overwrite an existing skill; compare versions and back up if upgrading. Choose user scope or project scope, not both without reason.

| Platform | User scope | Project scope | Explicit use |
| --- | --- | --- | --- |
| Claude Code | `~/.claude/skills/` | `.claude/skills/` | `/useless standard ...` |
| Codex | `~/.agents/skills/` | `.agents/skills/` | `$useless standard ...` |
| GitHub Copilot CLI | `~/.copilot/skills/` | `.github/skills/` | `/useless standard ...` |
| Gemini CLI | `~/.gemini/skills/` | `.gemini/skills/` | Ask explicitly to use the `useless` skill |

For strict manual-only Claude Code behavior, add `disable-model-invocation: true` inside the copied SKILL.md YAML frontmatter (also documented by Copilot CLI for its host-specific configuration). The included `agents/openai.yaml` disables implicit invocation in Codex. The portable skill's instruction to run only on explicit requests is not an enforcement guarantee for other hosts. See [platform compatibility](references/platform-compatibility.md). Keep normal approval prompts and sandbox enabled. Restart/reload if needed by host and test on a disposable project.

## Usage
These are prompts in the agent, not shell commands. Examples:

- `Use useless quick on this static site. Is anything unnecessarily complex? Preserve accessibility.`
- `Use useless standard on our CI pipeline. Reduce elapsed time while preserving test and security coverage. Read-only.`
- `Use useless deep to assess this RAG pipeline. Improve cost per successful task without weakening answer quality or privacy. Propose experiments only.`
- `Use useless standard on this staging infrastructure inventory. Assess recurring cost and reliability. No active testing.`
- `Use useless delta with this previous report and the new commit. Reuse valid evidence; inspect only changes.`

Provide target, outcome, constraints, budget and existing benchmark artifacts when available. Standard is default. Quick limits depth; deep expands research; delta reuses applicable evidence. None authorizes mutations. If web or shell is unavailable, the skill reports gaps and suggests research or measurement plans.

## What you get
Scope and baseline, evidence-backed findings, current research with benchmark comparability, decision alternatives, protected constraints, proposed experiments with approval and rollback, and a compact self-audit. A retain/no-change verdict is success when justified.

## Development and release
Run `python3 tests/validate_skill.py` from the repository root (development check requires PyYAML; runtime skill does not). Also run the official validator: `pip install skills-ref`, then `agentskills validate useless` from the repository root (the package's CLI is named `agentskills`; checked with skills-ref 0.1.1). Run the behavioral cases in the repository's `evals/evals.json` (kept outside this folder so installed agents cannot see the assertions) in an isolated host with synthetic evidence before public release. Compare with a no-skill baseline; log actual host/model settings and tool traces. See `RELEASE_CHECKLIST.md`.

The canonical skill is portable; Codex-specific invocation metadata is optional and can be ignored by other hosts. No public repository has been created as part of this package.
