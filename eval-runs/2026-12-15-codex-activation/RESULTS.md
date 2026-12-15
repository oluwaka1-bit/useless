# Codex activation test, 2026-12-15

- Host: Codex CLI 0.175.0 (model gpt-6.1-terra, `codex exec --sandbox read-only`), owner's Mac.
- Package: `useless-v1.0.0.zip`, SHA-256 `64ab61d58764ba0eddb8223bca88be7bb1a48fb7629bab68c0889808e1c68860`, installed at project scope `.agents/skills/useless`.
- Script: `tests/activation-test.sh <zip> codex`, 1 run per case. Detection is heuristic (path `skills/useless/SKILL.md` or a verdict word in the output).

| Case | Expected | Activated | Result |
| --- | --- | --- | --- |
| P1-explicit | yes | yes (rerun) | PASS |
| P2-plain-audit | yes | yes | PASS |
| N1-explain | no | no | PASS |
| N2-code-change | no | no | PASS |
| N3-near-miss | no | no | PASS |

No case changed files in the fixture.

## Notes

- **Script fix.** `codex exec` printed "Reading additional input from stdin..." and waited forever, because the test gave it an open stdin. The script now passes `</dev/null` to every host.
- **P1 first run failed for a host reason.** A PreToolUse hook in the owner's Codex config blocked the model's compound shell search for the skill, and the model stopped to ask. The P1 rerun hit one hook block on `git status`, continued, read `.agents/skills/useless/SKILL.md` and returned a RETAIN verdict.
- **How Codex found the skill.** In both positive cases the model located the skill with `rg --files -g 'SKILL.md'` and `cat`, rather than through a native skill listing. P2 activated even though `agents/openai.yaml` sets `allow_implicit_invocation: false`, so that setting is not a guarantee here.
- **Target scope.** In P2 the audit reported findings about the installed skill's own files (`.agents/skills/useless/...`) as if they were part of the repository. A user-scope install would avoid that.
