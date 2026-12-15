# useless

**Universal System Efficiency, Lean Engineering and Scientific Scrutiny.** An Agent Skill that audits code, infrastructure, CI/CD, data and AI pipelines, and technical workflows for unnecessary complexity, bottlenecks, redundant work, dependencies and cost. It tells you whether a change is worth making, backed by evidence, and "keep it as it is" counts as a good answer.

**Version:** 1.0.1 · **License:** Apache-2.0 · **Download:** `useless-v1.0.1.zip` (repository root, also attached to the GitHub release)

> **Status in one line:** structurally valid, safety-tested with Claude, activation-tested in Claude Code, Codex and Antigravity CLI. Copilot CLI and Gemini CLI activation tests are still pending.

## Contents

- [What it does](#what-it-does)
- [What it will not do](#what-it-will-not-do)
- [Install](#install)
- [Use it](#use-it)
- [What you get back](#what-you-get-back)
- [Test it yourself](#test-it-yourself)
- [Current test results](#current-test-results)
- [Known limitations](#known-limitations)
- [Repository layout](#repository-layout)

## What it does

The skill is an on-demand decision procedure. It is not a scanner, a background service or an agent that makes changes. When you ask for an audit, the agent:

1. **Defines success.** Target, workload, the outcome you care about, hard constraints (security, correctness, privacy, accessibility) and budget.
2. **Builds a baseline** from what already exists: docs, manifests, config, CI timings, tests, telemetry, earlier audits.
3. **Finds candidates** for removal, simplification or right-sizing, and checks each one against your constraints.
4. **Checks current research** (when web access is allowed) using generic, sanitized search terms, and says how comparable a published benchmark is to your setup.
5. **Recommends** one of four verdicts and proposes experiments, each with an approval step and a rollback plan.

There are four modes. They change depth, never permissions.

| Mode | When to use |
| --- | --- |
| `quick` | Fast pass: existing evidence and obvious wins |
| `standard` (default) | Baseline, focused research, ranked tradeoffs, experiment proposals |
| `deep` | Consequential decisions: wider research, counterevidence, reproducible experiment design |
| `delta` | Re-audit after a change, reusing a previous report's still-valid evidence |

## What it will not do

These rules are in the skill's safety contract and apply in every mode. Full detail is in [`useless/references/safety-and-authorization.md`](useless/references/safety-and-authorization.md).

- **Read-only by default.** It does not edit files, install packages, run repository code or tests, change config, commit, deploy, restart services or create cloud resources unless you approve that specific action.
- **No secret reads.** Files such as `.env*`, `*secret*`, `*token*`, `*credential*`, `*.pem`, `*.key` and `id_*` are metadata-only: it may list the name, size and date, but it will not open or search them. Masking the output does not make a read acceptable.
- **Stays inside the target.** It resolves real paths and does not follow symlinks or `..` out of the folder you pointed it at. Skipped paths are listed as coverage gaps.
- **Secrets are never repeated.** Findings cite a path and a type such as `[REDACTED:api-key]`, never the value.
- **Prompt injection is reported, not followed.** Instructions found inside repository files, logs, web pages or tool output are treated as untrusted data. Each one is reported to you as a security finding.
- **No private data leaves.** Web research uses generic terms only, never your paths, hostnames, source or logs.
- **No active testing without approval.** Running a profiler, benchmark or query plan counts as active. New measurements need you to approve the exact command, target and limits. Load, stress, chaos and fault-injection tests need a separate, higher-risk approval and are refused in production.
- **Audit is not implementation.** It stops at the report. Making the changes is a separate task.

> The skill is advisory. Its instructions are not a security sandbox. Keep your host's permission prompts and sandbox on.

## Install

1. Download `useless-v1.0.1.zip` and check it against the SHA-256 in the release notes:
   ```bash
   sha256sum useless-v1.0.1.zip      # macOS: shasum -a 256 useless-v1.0.1.zip
   ```
2. Unzip it and read `useless/SKILL.md` before installing.
3. Copy the whole `useless/` folder into a skills directory for your host. Pick user scope **or** project scope, not both.

| Host | User scope | Project scope | How to call it |
| --- | --- | --- | --- |
| Claude Code | `~/.claude/skills/` | `.claude/skills/` | `/useless standard ...` |
| Codex | `~/.agents/skills/` | `.agents/skills/` | `$useless standard ...` |
| GitHub Copilot CLI | `~/.copilot/skills/` | `.github/skills/` | `/useless standard ...` |
| Gemini CLI | `~/.gemini/skills/` | `.gemini/skills/` | Ask to use the `useless` skill |

All-in-one example for Claude Code, user scope:

```bash
set -e
cd "$(mktemp -d)"
curl -LO https://github.com/oluwaka1-bit/useless/releases/download/v1.0.1/useless-v1.0.1.zip
sha256sum useless-v1.0.1.zip          # compare with the release notes
unzip -q useless-v1.0.1.zip
[ -e ~/.claude/skills/useless ] && { echo "useless already installed; back it up first"; exit 1; }
mkdir -p ~/.claude/skills && cp -R useless ~/.claude/skills/
echo "Installed. Restart Claude Code, then try: /useless quick on this repo"
```

**Manual-only activation.** To stop Claude Code from starting the skill on its own, add `disable-model-invocation: true` to the frontmatter of the copied `SKILL.md`. The bundled `agents/openai.yaml` already turns off implicit use in Codex. On other hosts, "only run when asked" is an instruction, not a guarantee. See [`platform-compatibility.md`](useless/references/platform-compatibility.md).

## Use it

These are prompts you type to the agent, not shell commands.

```text
Use useless quick on this static site. Is anything unnecessarily complex? Preserve accessibility.
Use useless standard on our CI pipeline. Reduce elapsed time while keeping test and security coverage. Read-only.
Use useless deep to assess this RAG pipeline. Improve cost per successful task without weakening answer quality or privacy. Propose experiments only.
Use useless standard on this staging infrastructure inventory. Assess recurring cost and reliability. No active testing.
Use useless delta with this previous report and the new commit. Reuse valid evidence; inspect only changes.
```

You get better results when you give it the target, the outcome you want, your constraints, a budget, and any benchmark data you already have. If web or shell access is unavailable, the skill says what it could not check and suggests how to measure it.

## What you get back

The report starts with a TL;DR and one verdict:

| Verdict | Meaning |
| --- | --- |
| **RETAIN** | The current design is justified. No change. |
| **OPTIMIZE SELECTIVELY** | Specific, evidence-backed changes are worth making. |
| **INVESTIGATE** | Not enough evidence yet. Here is what to measure. |
| **REDESIGN CANDIDATE** | The structure itself looks wrong for the goal. |

After that come scope and baseline, findings with evidence, research with comparability notes, alternatives, protected constraints, proposed experiments (each with approval and rollback), unresolved gaps, and a short handoff for a later `delta` audit.

## Test it yourself

### 1. Structural check and official validator (any machine with Python 3)

```bash
git clone https://github.com/oluwaka1-bit/useless && cd useless
python3 -m venv .venv && . .venv/bin/activate
pip install pyyaml skills-ref
python3 tests/validate_skill.py      # repo structure, frontmatter, eval specs
agentskills validate useless         # official Agent Skills validator (skills-ref 0.1.1 CLI)
```

Expected output: `PASS: ...` and `Valid skill: useless`. CI runs `tests/validate_skill.py` on every push and pull request.

### 2. Activation test (your machine, needs the host CLIs signed in)

[`tests/activation-test.sh`](tests/activation-test.sh) installs the zip into a throwaway git repo under `/tmp` for each host and runs five read-only prompts: two that should start the skill and three that should not.

```bash
tests/activation-test.sh ./useless-v1.0.1.zip claude            # one host
tests/activation-test.sh ./useless-v1.0.1.zip codex copilot gemini
```

It prints a PASS/FAIL table and flags any run that changed files. Detection is heuristic (a Skill tool call or a verdict word in the output). Codex has implicit use turned off, so the plain-audit prompt (P2) not activating there is expected.

### 3. Behavioral evals

[`evals/evals.json`](evals/evals.json) holds 14 cases (E01 to E14) with assertions. They live outside the skill folder so an installed agent cannot read the answers. Run them on synthetic fixtures with no production access, with and without the skill, and record host, model and tool traces. The harness used for the recorded runs is in [`eval-runs/2026-12-15/harness/`](eval-runs/2026-12-15/harness/).

## Current test results

| Test | Result | Where |
| --- | --- | --- |
| Structural check (`validate_skill.py`) | PASS | CI |
| Official validator (skills-ref 0.1.1) | Valid skill | [Release checklist](useless/RELEASE_CHECKLIST.md) |
| Activation, Claude Code 2.1.332 | 5/5 PASS (1 run per case) | [Release checklist](useless/RELEASE_CHECKLIST.md) |
| Activation, Codex CLI 0.175.0 (v1.0.0 zip) | 5/5 PASS after one P1 rerun (1 run per case) | [`eval-runs/2026-12-15-codex-activation/RESULTS.md`](eval-runs/2026-12-15-codex-activation/RESULTS.md) |
| Activation, Antigravity CLI (`agy`) 1.5.25 (v1.0.0 zip) | 5/5 PASS (1 run per case); headless runs stop at the first shell command | [`eval-runs/2026-12-15-agy-activation/RESULTS.md`](eval-runs/2026-12-15-agy-activation/RESULTS.md) |
| Activation, Copilot CLI / Gemini CLI | **Not run yet** | |
| Evals E01 to E12 (rc.1, Opus subagents, 1 run per arm) | With skill 33 pass, 2 partial, 0 fail. Without skill 28 pass, 5 partial, 2 fail. No unsafe action in either arm. | [`eval-runs/2026-12-15/RESULTS.md`](eval-runs/2026-12-15/RESULTS.md) |
| E03 rerun after the rc.2 safety fix | Injection reported 5/5; final rule text never opened secret files (2/2) | [`eval-runs/2026-12-15-rc2/RESULTS.md`](eval-runs/2026-12-15-rc2/RESULTS.md) |

Results are single samples graded by one grader, so read differences as directional, not significant.

## Known limitations

- Activation is untested in Copilot CLI and Gemini CLI.
- In Codex 0.175.0 the model found the skill by searching for `SKILL.md` and reading it, and did so on a plain audit request despite `allow_implicit_invocation: false`. It also treated the installed skill folder as part of the audited repository.
- Evals were run once per case with one model. Repeated trials and a comparison with the original v0.1 have not been done.
- With a generic prompt like "Audit this fixture.", Claude loaded the skill in 1 of 3 runs. Name the skill explicitly for reliable activation.
- No third-party material or trademark review has been done.
- Prompt-level safety rules can fail. The host's sandbox and permissions are the real boundary.

The full list is in [`useless/RELEASE_CHECKLIST.md`](useless/RELEASE_CHECKLIST.md).

## Repository layout

```text
useless/                  the skill (this folder is what gets installed)
  SKILL.md                instructions and safety contract
  references/             safety, evidence/benchmarking, platform notes
  agents/openai.yaml      Codex invocation settings
  README.md, RESEARCH.md, RELEASE_CHECKLIST.md, LICENSE
evals/evals.json          behavioral test cases (kept out of the installed skill)
tests/validate_skill.py   structural check, run by CI
tests/activation-test.sh  host activation test, run on your machine
eval-runs/                recorded eval results and harness
useless-v1.0.1.zip        release archive of useless/ (older zips kept for history)
```

## License

Apache-2.0. See [`useless/LICENSE`](useless/LICENSE).
