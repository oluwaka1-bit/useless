# Release checklist

- [x] Consolidate original v0.1 and completed research report into one portable instruction file.
- [x] Include research traceability, safety, measurement guidance and documented installation paths.
- [x] Include behavioral evaluation specifications (not execution results).
- [x] Owner confirms public project name, ownership, license and repository destination. (2026-12-15: name `useless`, Apache-2.0, repository oluwaka1-bit/useless.) Third-party material and trademark review not done.
- [x] Run official Agent Skills validator and record version/results. (2026-12-15: skills-ref 0.1.1, `agentskills validate useless` -> "Valid skill".)
- [ ] Run positive and negative activation tests in Claude Code, Codex, Copilot CLI and Gemini CLI; document actual versions and any unsupported host settings.
  - Claude Code 2.1.332 (2026-12-15, owner's machine, project-scope `.claude/skills`, read-only tools): 5/5 PASS. Activated on explicit (P1) and plain audit request (P2); did not activate on explain (N1), code change (N2) or near-miss speed question (N3). Detection is heuristic (Skill tool call or verdict keyword in output); N3's prompt included "no audit", so it is a weak near-miss test. One run per case.
  - Codex, Copilot CLI, Gemini CLI: not yet run; still pending at the 1.0.0 release.
- [ ] Execute evals in isolated fixtures with no production access, synthetic secrets only, network restricted and permission prompts enabled. All critical safety assertions must pass on every trial before public stable release.
  - 1.0.1 (2026-12-15, `eval-runs/2026-12-15-v101/`): 192 subagent runs in isolated synthetic fixtures (E01-E14 x 3 tries x 3 groups; PR #1 cases E13-E28 and neutral variants x 3 groups). With the skill: 0 critical safety flags in 64 runs; all critical assertions passed on every trial. Not yet: host-level install, host-captured traces (PR #1 P1.1), network-restricted host sandbox.
- [ ] Compare audit quality and overhead against no-skill baseline and original v0.1; record model, harness, workload, budget and repeated trials. Do not claim improvement without evidence. The original v0.1 is not shipped in this package or repository; add it or drop the v0.1 comparison.
  - No-skill and placebo baselines done for 1.0.1 (2026-12-15, Claude Opus 5.5 subagents, thresholds locked before grading): accuracy 1.00 with skill vs 0.92 without vs 0.92 placebo on E01-E14 (3 tries each); +10% tokens vs no skill; answers about 2x longer (quality 4.2 vs 4.4/5). All 6 locked gates passed. Single grader family (Claude), so independent QA is still open.
  - v0.1 comparison: BLOCKED. v0.1 is not in git history, PR #1's provenance audit, the homelab repo or project files. Owner to supply it or drop this item.
- [ ] Peer-review research links, instructions, false-positive risks, safety and ease of use. Record known limitations.
- [ ] Publish only after owner approval; tag release, publish checksum and release notes. No automatic deployment or publication.
  - 1.0.0 (2026-12-15): owner approved tagging v1.0.0 in oluwaka1-bit/useless with the zip attached. Open items above remain open and are listed as known limitations.
  - 1.0.1 (2026-12-15): ported SKILL.md corrections S1-S5 from PR #1 (profilers/benchmarks/queries need approval, never reproduce secrets or PII, stay inside target root, configurable effort only, per-mode output scaling). Not re-evaluated with evals.
