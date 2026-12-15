# Platform compatibility

Documentation checked 2026-11-27. These are documented capabilities, not tested compatibility claims. Verify against your installed version before use.

- [Agent Skills standard](https://agentskills.io/specification): `useless/SKILL.md` with name and description, optional standard metadata and references. No universal manual-only switch. No allowed-tools grant in the canonical file.
- [Claude Code](https://code.claude.com/docs/en/skills): personal/project `.claude/skills` directories; `/useless`; add `disable-model-invocation: true` to copied frontmatter for explicit-only invocation. Do not add allowed-tools overrides.
- [Codex](https://developers.openai.com/codex/skills): `.agents/skills` and `~/.agents/skills`; `$useless`; included `agents/openai.yaml` sets `policy.allow_implicit_invocation: false`.
- [Copilot CLI](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-skills): `.github/skills`, `.claude/skills`, `.agents/skills` project locations; `~/.copilot/skills` or `~/.agents/skills` personal; slash invocation. [CLI reference](https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-command-reference) describes `disable-model-invocation`; check host version before using.
- [Gemini CLI](https://geminicli.com/docs/cli/creating-skills/): `.gemini/skills` or `.agents/skills` workspace and corresponding home locations. Explicitly request the skill; no strict manual-only host enforcement claimed.

A host that only accepts a standalone prompt can use the core SKILL.md text, but references, host permission settings and actual tools may be unavailable. Do not claim equivalent security or functionality. To avoid duplicate discovery, install once per host unless scope requirements justify otherwise.
