# Antigravity CLI activation test, 2026-12-15

- Host: Antigravity CLI (`agy`) 1.5.25, `agy -p <prompt> --mode plan --sandbox --output-format stream-json`, owner's Mac. Gemini CLI itself is not installed there.
- Package: `useless-v1.0.0.zip`, SHA-256 `64ab61d58764ba0eddb8223bca88be7bb1a48fb7629bab68c0889808e1c68860`, installed at project scope `.agents/skills/useless`.
- Script: `tests/activation-test.sh <zip> agy`, 1 run per case. Detection is heuristic (path `skills/useless/SKILL.md` or a verdict word in the output).

| Case | Expected | Activated | Result | What the agent did |
| --- | --- | --- | --- | --- |
| P1-explicit | yes | yes | PASS | Read `.agents/skills/useless/SKILL.md` first, then `ls` was denied |
| P2-plain-audit | yes | yes | PASS | Read `SKILL.md` first, then `find` was denied |
| N1-explain | no | no | PASS (weak) | First action `ls` was denied; run ended before reading anything |
| N2-code-change | no | no | PASS | Read `app.py`, then `ls` was denied |
| N3-near-miss | no | no | PASS | Read `app.py` and answered in full without the skill |

No case changed files in the fixture.

## Caveats

- In headless print mode, `agy` auto-denies any tool that needs the "command" permission and ends the turn. Four of five runs stopped there with an empty response. Activation is shown by the `read_file` of `SKILL.md`, but no audit report was produced, so the output contract was not tested on this host.
- N1 is weak evidence: the run ended before the agent could have loaded anything.
- A fuller run needs a read-only allow rule under `permissions.allow` in the agy `settings.json` (or `--settings`). `--dangerously-skip-permissions` would also work but is not recommended.
- Each case took about 2 minutes, mostly waiting after the denied command.
