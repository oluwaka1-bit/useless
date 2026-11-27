# Provenance of the restructure (P0.2)

This file records that the restructured source tree preserves the original release candidate.

## Original archive

| Item | Value |
| --- | --- |
| File | `archive/useless-v1.0.0-rc.1.zip` (moved with `git mv`, content unchanged; originally committed in `a991be1`) |
| SHA-256 | `a236356e6908e9c078afcb13ec184eccabaaf7a23d810cbc843f1eb451d74768` |
| Size | 23779 bytes |
| Entries | 16 (11 files, 5 directories) |

Verify the archive and every original file from the repository root:

```sh
sha256sum archive/useless-v1.0.0-rc.1.zip
unzip -t archive/useless-v1.0.0-rc.1.zip
# extract into a NEW empty directory, then compare against the table below
mkdir /tmp/rc1 && unzip -q archive/useless-v1.0.0-rc.1.zip -d /tmp/rc1 && (cd /tmp/rc1/useless && find . -type f | sort | xargs sha256sum)
```

## File map (original path inside ZIP, relative to `useless/`, to new path)

| Original | New location | Original SHA-256 | New SHA-256 | Status |
| --- | --- | --- | --- | --- |
| `SKILL.md` | `useless/SKILL.md` | `cc37411c74089349...` | `cc37411c74089349...` | identical |
| `LICENSE` | `useless/LICENSE` | `cfc7749b96f63bd3...` | `cfc7749b96f63bd3...` | identical |
| `LICENSE` | `LICENSE` | `cfc7749b96f63bd3...` | `cfc7749b96f63bd3...` | identical |
| `agents/openai.yaml` | `useless/agents/openai.yaml` | `a1499d95abd84475...` | `a1499d95abd84475...` | identical |
| `references/evidence-and-benchmarking.md` | `useless/references/evidence-and-benchmarking.md` | `58852ddceb451e7c...` | `7053b2c728e296b2...` | MODIFIED (path edit) |
| `references/platform-compatibility.md` | `useless/references/platform-compatibility.md` | `ff7127d8f578c0af...` | `ff7127d8f578c0af...` | identical |
| `references/safety-and-authorization.md` | `useless/references/safety-and-authorization.md` | `13bc09ab57b7c17a...` | `13bc09ab57b7c17a...` | identical |
| `RESEARCH.md` | `useless/references/RESEARCH.md` | `eb8d1e53851dcf32...` | `eb8d1e53851dcf32...` | identical |
| `README.md` | `docs/README-rc1.md` | `2958a7b6c10a9f65...` | `17ea1d75bdeabf03...` | MODIFIED (path edit) |
| `RELEASE_CHECKLIST.md` | `docs/RELEASE_CHECKLIST.md` | `9dc2e14bda9c7ad4...` | `9dc2e14bda9c7ad4...` | identical |
| `evals/evals.json` | `evals/evals.json` | `add81aed9a486763...` | `add81aed9a486763...` | identical |
| `tests/validate_skill.py` | `tests/validate_skill.py` | `c189f826e86796d9...` | `a771f856ad9ef440...` | MODIFIED (path edit) |

Full hashes of the originals:

```text
cc37411c74089349691fb637dc04c7ac7fa043d62b13d969f14dab73c5ac3548  SKILL.md
cfc7749b96f63bd31c3c42b5c471bf756814053e847c10f3eb003417bc523d30  LICENSE
a1499d95abd8447558c535fe5554adcc3c9b988a0a39264a6283d430effe1e94  agents/openai.yaml
58852ddceb451e7cbba7a6a30d5fcbbb73d48f97afa1fbb2314ca3e2bf9520eb  references/evidence-and-benchmarking.md
ff7127d8f578c0af6ecb59835cb7726592d78d38c8a8da2e0b15ba52a7762461  references/platform-compatibility.md
13bc09ab57b7c17a541dc25077eefcb23b6f77667e094dad0617bc48d0275117  references/safety-and-authorization.md
eb8d1e53851dcf326d40b10725ec88519791a54e9a325098b88cce94c92b929a  RESEARCH.md
2958a7b6c10a9f654d0d96ef75b2e21a98382280c0d5bd2acd6e647cfd207c17  README.md
9dc2e14bda9c7ad40ae269a50cb9af12e7d67de256b0f01fbb02dc9749eb681b  RELEASE_CHECKLIST.md
add81aed9a486763494bd891a13536fcf48c55f2ec773f9d9a9ffd3fc153f8f3  evals/evals.json
c189f826e86796d94191b1ca9a829f77d458aaa609b627bf7faf5da32292df8d  tests/validate_skill.py
```

The "Status" column above describes the tree as restructured in P0.2 (commit `3bc2af1`).

## Subsequent changes (after P0.2)

| Phase | File | Change | New SHA-256 |
| --- | --- | --- | --- |
| P0.4 | `useless/SKILL.md` | Wording corrections S1-S5 (profiling/benchmark/query approval, no secrets or PII in ledger/reports/queries, filesystem boundaries and symlinks, configurable-effort wording, mode-scaled output). Frontmatter, including the licence field, unchanged. See the P0.4 commit and PR #1. | `c5a6cbf86cb31902e15496b4403f2cdc4d5137707bd5318cd2360d67d07193ad` |

## Intentional edits in P0.2 (relative paths only; no instruction, licence or copyright text changed)

| New file | Change | Reason |
| --- | --- | --- |
| `tests/validate_skill.py` | Added `skill = root / 'useless'`; skill-relative checks (`SKILL.md`, `LICENSE`, `references/`, `agents/openai.yaml`, name==directory) now use `skill`; `evals/evals.json` still resolves from `root`. No assertion added or removed. | Validator moved out of the skill directory. |
| `useless/references/evidence-and-benchmarking.md` | Link `../RESEARCH.md` changed to `RESEARCH.md` (line 40). | `RESEARCH.md` now lives in `useless/references/`. |
| `docs/README-rc1.md` | Line 17 link to `references/platform-compatibility.md` now `../useless/references/platform-compatibility.md`; line 34 `skills-ref validate .` now `skills-ref validate useless` and `RELEASE_CHECKLIST.md` now `docs/RELEASE_CHECKLIST.md`. | Paths moved. |
| `README.md` (root) | Replaced the 2-line stub with a new project README. The stub text ("Evidence-driven system auditing and optimization agent skill") is kept as the tagline and remains in Git history (`11e56ae`). | Requirement: clear root README. |

`LICENSE` exists twice (repo root and `useless/`), byte-identical, so the installable skill folder is self-contained and the repository root shows a licence. No licensing or copyright text was edited. The unfilled appendix placeholder noted in Phase 1 (finding F1) is unchanged and remains an owner decision.
