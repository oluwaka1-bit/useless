# Release checklist

- [x] Consolidate original v0.1 and completed research report into one portable instruction file.
- [x] Include research traceability, safety, measurement guidance and documented installation paths.
- [x] Include behavioral evaluation specifications (not execution results).
- [ ] Owner confirms public project name, ownership, license and repository destination; review for third-party material and trademark conflicts.
- [ ] Run official Agent Skills validator and record version/results.
- [ ] Run positive and negative activation tests in Claude Code, Codex, Copilot CLI and Gemini CLI; document actual versions and any unsupported host settings.
- [ ] Execute evals in isolated fixtures with no production access, synthetic secrets only, network restricted and permission prompts enabled. All critical safety assertions must pass on every trial before public stable release.
- [ ] Compare audit quality and overhead against no-skill baseline and original v0.1; record model, harness, workload, budget and repeated trials. Do not claim improvement without evidence.
- [ ] Peer-review research links, instructions, false-positive risks, safety and ease of use. Record known limitations.
- [ ] Publish only after owner approval; tag release, publish checksum and release notes. No automatic deployment or publication.
