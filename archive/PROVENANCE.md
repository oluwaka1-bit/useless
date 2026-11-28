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

## Intellectual-property provenance inventory (P0.1 step 1, documentation only)

Audit date 2026-11-27; repository baseline `09d7757`; owner declarations IP1-IP6 reconciled at `332d747`; legal preparation decisions L1-L8 reconciled at `01a87a4`. **This is an evidence inventory, not legal advice and not a
legal clearance.** Classes: **CONFIRMED** (repository or Git evidence), **OWNER** (owner statement, not
independently verifiable here), **INFERRED** (reasoned from evidence, may be wrong), **UNVERIFIED** (no evidence
available; must be checked). AI-generated material is not assumed to be copyrightable, and no assignment is assumed
to have occurred.

### Inventory

| # | Material | Origin | Evidence | Class | Obligations / notes |
| --- | --- | --- | --- | --- | --- |
| 1 | Product concept, requirements, architecture, preparation and ownership decisions (D1-D6, R1-R6, PRE1-PRE8, IP1-IP6), task scoping and approvals | Owner, the sole human creator (IP1) | Owner declaration; decisions recorded in `docs/ARCHITECTURE.md`; the owner's instructions and approvals for commits `3753fc5` onward are in the Claude Code session record (private, outside the repository) | OWNER (IP1); CONFIRMED for this session's instructions | Human contribution: concept, selection, direction, review and approval. The prompts and conversations that carry them are not in the repository |
| 2 | rc.1 package (11 files in `archive/useless-v1.0.0-rc.1.zip`) | Created before the repository; uploaded through the owner's GitHub account (web upload, commit `a991be1`, 2026-11-27 03:19 -05:00) | ZIP SHA-256 `a236356e...d74768`; built on Unix, encoder version 3.0, entry times 2026-11-27 08:08:51-52 (time zone unrecorded); no archive comment; no authoring tool named in any file | CONFIRMED (upload and metadata); INFERRED (AI-assisted, from the owner statement and rc.1 wording); UNVERIFIED (which provider or tool generated each file) | Owner declares ChatGPT, ChatGPT Deep Research, Claude and other AI tools were involved (IP4); attribution per file is unknown |
| 3 | "original v0.1" | Referenced by `docs/RELEASE_CHECKLIST.md:3`; not in the repository | Checklist line only | UNVERIFIED | Missing record. Its authorship and any third-party content are unknown |
| 4 | "completed Deep Research report" | Referenced by `useless/references/RESEARCH.md:3`; not in the repository; owner declares ChatGPT Deep Research was used (IP4) | RESEARCH.md line only | OWNER (tool); INFERRED (that this is the report referenced); UNVERIFIED (content, date) | Missing record. Provider, date and terms unknown; RESEARCH.md citations are inherited from it |
| 5 | Repository changes `3753fc5` onward (restructure, SKILL.md S1-S5 wording, evaluation kit, 28 cases, 22 fixture sets, placebo, protocol, tests, ADR, this inventory) | One Claude Code cloud session directed by the owner | Git author "Claude"; trailers `Claude Sonnet 5.5` (`3753fc5`-`b0fb2ab`) and `Claude Opus 5.5` (`6148764` onward); session metadata: Claude Code 2.1.332, created 2026-11-27 08:21 UTC, configured model `claude-sonnet-5-5`, switched by the owner to `claude-opus-5-5` | CONFIRMED (AI-generated text and code); OWNER (requirements and approvals) | P0.2 is mostly verbatim copying plus path edits. P0.4-P0.6 text and code were drafted by the AI to owner-specified requirements. The extent of protectable human authorship in these files is a legal question, not answered here |
| 6 | Apache License 2.0 text (`LICENSE`, `useless/LICENSE`, byte-identical, 202 lines, 11,358 bytes) | Apache Software Foundation | Standard licence text carried unchanged from rc.1; appendix placeholder at `LICENSE:190` unfilled | CONFIRMED (identical copies); UNVERIFIED (byte match to the canonical apache.org text, network unavailable) | Distribute unmodified; do not edit the licence body |
| 7 | External research and documentation references (24 URLs: 11 research sources and 4 tool links in `RESEARCH.md`, 7 host-documentation links in `platform-compatibility.md` and `docs/README-rc1.md`, 2 apache.org links in the licence) | Third-party publications and documentation | Cited by link with one-line paraphrased implications; a heuristic search found no long quotations in the runtime files | CONFIRMED (links only); UNVERIFIED (no text-similarity check against sources; source accuracy, see ADR U1) | Keep attribution by link; avoid copying source text; re-verify sources in P0.3 |
| 8 | Third-party tool and product names (Semgrep CE, Trivy, Knip, Infracost; Claude Code, Codex, GitHub Copilot, Gemini CLI, Agent Skills) | Their respective owners | Named in `RESEARCH.md:20` and the compatibility documents | CONFIRMED (mention only; nothing vendored) | Trademarks of their owners; nominative use only; do not imply endorsement |
| 9 | Dependencies | Python standard library (evaluation kit and tests); PyYAML (development-only, `tests/validate_skill.py`) | Import inventory; no vendored third-party code; the runtime skill has no dependencies | CONFIRMED (no vendored code); UNVERIFIED (PyYAML licence and version terms, believed MIT, not checked online) | Nothing third-party is redistributed |
| 10 | Formats and conventions (SKILL.md frontmatter, `agents/openai.yaml`, evaluation JSON schemas) | Agent Skills and Codex conventions; schemas defined in this repository | No template text identified as copied | INFERRED | Conventions followed, not text copied; confirm in P0.3 |
| 11 | Fixture content and fictional names (AcmeVec, fastjson-lite, datefmt, pluginx, sealbox, reportkit; synthetic person and canary strings) | AI-generated in P0.5 | `evals/fixtures/`; reserved `.invalid` hosts only | CONFIRMED (synthetic); UNVERIFIED (whether a fictional name matches a real package or product; no registry lookup) | Rename before public release if a collision is found |
| 12 | Brand: name "USELESS", expansion and tagline | Owner (PRE8) | `README.md`, `docs/ARCHITECTURE.md` | OWNER; UNVERIFIED (trademark clearance, ADR U6) | Clearance before public beta |
| 13 | Development records outside the repository: Phase 1 plan (local plan file), scratch generator scripts for fixtures, cases and examples, Claude Code session transcript, ChatGPT conversations | Session-local or owner-held | Plan and generators existed only in ephemeral session storage; the committed JSON and fixture files are the canonical outputs | CONFIRMED (not committed); OWNER (ChatGPT records) | Generators are not needed to reproduce committed files but are not preserved. The owner should export and retain the conversation records privately |

### AI tool provenance (IP4)

Contribution types: **material** (text or code now in the repository), **research** (informed content, no text
known to be included), **evaluation/QA** (reviews or tests, no repository content), **coordination** (planning and
task management).

| Tool | Contribution type | Versions and models | Evidence | Class | Terms or licences to verify |
| --- | --- | --- | --- | --- | --- |
| ChatGPT | Possibly material (rc.1 or v0.1) | Unknown | Owner declaration only | OWNER; UNVERIFIED per file | OpenAI terms for the plan and dates used |
| ChatGPT Deep Research | Research (report behind `RESEARCH.md`) | Unknown | `RESEARCH.md:3` plus owner declaration | OWNER; INFERRED link | OpenAI terms; third-party excerpts inside the report, if any |
| Claude (chat) | Possibly material (rc.1 or v0.1) | Unknown | Owner declaration only | OWNER; UNVERIFIED per file | Anthropic consumer or commercial terms for the plan and dates used |
| Claude Code | Material (`3753fc5` onward) and coordination | Claude Code 2.1.332; `claude-sonnet-5-5`, then `claude-opus-5-5`; 2026-11-27 | Git authors, commit trailers, session metadata | CONFIRMED | Anthropic terms for the plan used on 2026-11-27 |
| OpenAI Codex | Evaluation/QA (independent review of `09d7757`) | Unknown | Designated in `docs/ARCHITECTURE.md` section 9; no QA output in the repository | OWNER; no evidence it has run | OpenAI terms; any QA report later committed is AI-generated text |
| Local models (Ollama or compatible) | UNKNOWN | Models installed and models actually used are both UNKNOWN; no local machine was inspected (L4) | Owner declaration only; no repository evidence | OWNER; UNVERIFIED | Runtime licence (separate from model terms) and each model's own licence and acceptable-use terms; some model licences restrict how outputs may be used |
| Other AI tools | Unknown | Unknown | Owner declaration only | UNVERIFIED | Identify each tool and its terms |

Discovery status (L4): **used and confirmed**: Claude Code only. **Owner-declared, details UNKNOWN**: ChatGPT,
Deep Research, Claude chat, Codex, local models, other tools. **Research versus material**: Deep Research is
research; no AI tool other than Claude Code is evidenced as the source of a specific committed file. **Development
versus QA**: Codex is QA only and no QA output exists yet. **Runtime licences versus model terms**: a local runtime's
licence does not cover the models it runs; each model needs its own check. Accounts were individual and personally
owned (L2); plan details are held in the private audit record.

### Contribution classification

| Class | Material | Evidence |
| --- | --- | --- |
| Human-authored (owner) | Concept, requirements, the 26 decisions, task authorizations, review and acceptance of outputs | IP1; session record for this repository's tasks |
| AI-generated under human direction (material) | rc.1 files (tool unknown); all commits from `3753fc5` (Claude Code) | Rows 2 and 5 |
| AI-assisted research (no known text included) | Deep Research report; the sources it surfaced | Row 4, `RESEARCH.md` |
| AI evaluation, QA, coordination | Planned Codex QA; any local-model use (category unknown); planning in this session | AI tool table |
| Mechanical, non-creative | P0.2 verbatim copies and moves, path edits, hash records | P0.2 tables above |
| Third-party verbatim | Apache-2.0 licence text | Row 6 |

Protectability of the AI-generated portions is not assumed (IP4). The human contribution is the concept,
requirements, decisions, selection, direction and acceptance.

### Third-party licensing and attribution findings

* No third-party code is vendored or redistributed. The only third-party text is the Apache-2.0 licence, carried
  verbatim.
* External sources are cited by link with paraphrase. No attribution obligation beyond accurate citation has been
  identified, but a text-similarity check was not possible here.
* Product and tool names are used nominatively; none is bundled.
* Independent inspection (IP5): no copied passage was found by the heuristics available here (no quotation of 60
  or more characters and no block quotes in the runtime files; no vendored code). Adapted *concepts*, not text, are
  attributed by link in `RESEARCH.md`: quality-attribute trade-offs (SEI ATAM), SLOs and monitoring (Google SRE),
  empirical-evaluation and reproducibility guidance (ACM SIGPLAN, SIGMOD), benchmark transferability (IBM), ablation
  (ABLATOR), prompt-injection defences (OWASP, Anthropic) and skill evaluation against a baseline (OpenAI). Host
  install paths and frontmatter field names are factual references to host documentation, linked in
  `platform-compatibility.md`. Evaluation methods (placebo arm, blinding, bootstrap) are standard techniques written
  fresh in this repository.
* Limits of that inspection: no text-similarity comparison against the cited sources, the missing v0.1 or the Deep
  Research report was possible. One citation relies on a secondary report ("as reported in research",
  `RESEARCH.md:13`). If the report or v0.1 is archived, review it for third-party excerpts and personal data first.
* Open items: the missing v0.1 and Deep Research report; per-file provider attribution for rc.1; the fictional-name
  collision check; PyYAML terms (development only); local-model licences (IP4).

### Ownership assignment requirements (to be completed by the owner, ideally with counsel)

Approved mechanism (IP2): capital contribution and IP assignment from the individual creator to Oluwainfinite LLC,
not a sale. **Not yet executed. The transfer is not complete.**

1. A written capital-contribution and IP-assignment instrument, signed by the owner individually and for the LLC,
   with an asset schedule identifying USELESS: the concept and requirements, repository content by commit range and
   the rc.1 ZIP SHA-256, documentation, the name and tagline, and future improvements. The owner declares that
   all development post-dates the LLC's formation on 2021-04-27 (L1); counsel may still include pre-formation wording.
2. The contribution recorded in the LLC's own records (for example the operating agreement or capital account).
3. No conflicting rights: the owner declares independent development with personal resources (IP3), no other human
   contributors (IP1) and no prior agreements (IP6). These are declarations, not independent verification, and do
   not override AI provider terms or third-party licences.
4. Verification that the AI provider terms in force on each date of use grant or assign output rights to the account
   holder, and that local-model licences permit the use made of their outputs. If the accounts were personal, rights
   flow to the individual first and are then covered by item 1.
5. The human-authorship record (contribution classification above) kept with the company records.
6. After execution, record only a non-confidential line in this file (instrument type and execution date). Keep the
   signed document outside the repository.
7. An inbound licence model for future contributions (DCO or CLA), set in P0.8. Repository transfer to an
   LLC-controlled GitHub account is deferred (PRE1).

### Public versus private material

| Category | Items | Rule |
| --- | --- | --- |
| Public tree (after the step 2 reconciliation and owner review) | `useless/`, `README.md`, `LICENSE`, future `NOTICE`, `docs/`, `evals/`, `tests/`, `archive/` (ZIP and this file) | No personal data found: added text contains no email addresses; all commit emails are GitHub or Anthropic noreply addresses |
| Review before publication | Git metadata (the owner's GitHub username; Claude session links in commit trailers); owner-reported hardware details (`docs/ARCHITECTURE.md` PRE4); the open owner-question list | Owner decides whether each is acceptable in public |
| Private, never in the public tree | Provider plan and account details (L2); the executed assignment and capital-contribution records; LLC formation and operating documents; counsel communications; AI account, plan and billing details; ChatGPT, Deep Research and Claude conversation exports; v0.1 and the Deep Research report until reviewed; credentials | Keep in private company records outside the repository |

### Evidence preservation (L3)

| Evidence | Availability | Location | Preservation | Public or private |
| --- | --- | --- | --- | --- |
| Original v0.1 artifacts | UNKNOWN | Owner-held, if any | Keep unmodified in the private archive with a SHA-256 | Private until reviewed |
| rc.1 ZIP and checksum | Available | `archive/useless-v1.0.0-rc.1.zip`; first committed in `a991be1`; SHA-256 recorded above | Keep unmodified; hold a second copy in the private archive | Public after review |
| Research reports (Deep Research) | UNKNOWN | Provider account, if retained | Export and hash privately; review for third-party excerpts before any publication | Private |
| Human-authored requirements | Partly available | Decisions summarized in `docs/ARCHITECTURE.md`; original wording in provider conversations | Summaries public; originals private | Mixed |
| Development conversations | Provider-hosted (ChatGPT, Claude, this Claude Code session) | Owner accounts | Owner exports privately with dates; never committed | Private |
| Git history | Available | Private GitHub repository | Preserve without rewriting; a private `git bundle` copy is a cheap backup (owner action) | Public after review (L8) |
| AI-generated contributions | Available from `3753fc5`; rc.1 per-file source UNKNOWN | Git history and commit trailers | Preserved by Git history | Public after review |
| Session-local generators and plan | Not preserved | Ephemeral session storage | Committed outputs are canonical; the generators are not recoverable | Not applicable |
| Independent QA reports | UNKNOWN (no Codex review evidenced yet) | Not in the repository | Keep the full report private; publish a sanitized summary | Mixed |
| Legal and ownership documents | Not executed | Company records | Private only; record the instrument type and date here after execution | Private |

### Dates

Every repository artifact is dated 2026-11-27: the 13 commits (owner web uploads at 03:15 and 03:19 -05:00), all 16
ZIP entries (08:08:51-52 UTC) and the dates inside the documents. Dates of v0.1, the Deep Research report and earlier
conversations are UNKNOWN. The owner declares that all development post-dates the LLC's formation (L1). `Copyright
2026` is consistent with the repository evidence only.

### IP assignment asset schedule (L5; evidence for private drafting; not an agreement)

| Asset | Identifier | Notes |
| --- | --- | --- |
| Concept, requirements and the 34 approved decisions | `docs/ARCHITECTURE.md` sections 1 to 1.3 | Owner declarations; original wording is in the private conversations |
| rc.1 release candidate | `archive/useless-v1.0.0-rc.1.zip`, SHA-256 `a236356e6908e9c078afcb13ec184eccabaaf7a23d810cbc843f1eb451d74768`; first committed in `a991be1` (tree `6b5728980114fb141577085c920077eab48250a2`) | Per-file AI source UNKNOWN |
| Repository content | Commits `11e56ae` to `01a87a4` (tree `0fc952b9ae06f3e12505821b093c23c716b53ccb`), plus later commits on the development branch at execution time | List with `git log --reverse --format='%H %ad %s'` |
| Runtime skill | `useless/` | |
| Evaluation framework | `evals/`, `tests/` | |
| Documentation | `README.md`, `docs/`, `archive/PROVENANCE.md` | |
| Name, expansion and tagline | `README.md` | Trademark clearance unverified (U6) |
| Future improvements | As defined by the instrument | |
| Excluded: not the owner's to assign | Apache-2.0 licence text (ASF); cited third-party works; third-party product and tool names; provider services, models and any rights their terms reserve | |

### AI provider and platform terms requiring external verification (not fetched; network unavailable)

| Party | Terms to check | Version and date needed | Why |
| --- | --- | --- | --- |
| OpenAI (ChatGPT, Deep Research if used; Codex for QA) | Terms of Use (individual plans) or business/enterprise terms, whichever applied, including the output ownership clause | Each date range of use and the plan used (owner to supply) | Output rights and any use restrictions for rc.1 and earlier material |
| Anthropic (Claude, Claude Code) | Consumer Terms or Commercial Terms, whichever applied, including the output ownership clause | Dates of use, including this session's 2026-11-27 commits (Claude Code 2.1.332), and the plan used | Output rights for commits `3753fc5` onward and any earlier Claude use |
| Local model runtime and models (Ollama or compatible) | Runtime licence; each model's licence and acceptable-use policy, including any limits on how outputs may be used | Model names and versions, and the dates used (owner to supply) | Whether local-model outputs or evaluations carry obligations (IP4) |
| GitHub | Terms of Service: hosting licence and public-repository terms | Current version at the time of transfer or publication | Effects of the future repository transfer and publication (PRE1) |
| Copyright guidance for AI-assisted works (for example US Copyright Office guidance on AI-generated material) | Current guidance in each relevant jurisdiction | Current at the time of registration or release | Protectability of AI-generated portions |
