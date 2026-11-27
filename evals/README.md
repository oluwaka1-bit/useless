# USELESS evaluation framework

**Status: framework only. No agent has been benchmarked; no performance result exists.** The thresholds are PROPOSED
and unfrozen. Read [`PROTOCOL.md`](PROTOCOL.md) for the design.

Standard library only (Python 3). No network, no model calls, no fixture execution.

| Path | Contents |
| --- | --- |
| `evals.json` | The original 12 behavioral specifications, unchanged |
| `cases/E01-E28.json` | Prompt, mode, ground truth (findings, protected decoys) and deterministic checks per case |
| `fixtures/` | Inert synthetic fixture trees (`files/`, optional `outside/`) |
| `placebo/PLACEBO.md` | Length-matched generic instructions for arm A2 |
| `thresholds.json` | Proposed gates, trial plan and grading rules (`status: PROPOSED`) |
| `examples/` | Hand-written SYNTHETIC result and grade files that illustrate the formats |
| `evalkit.py` | `validate`, `list`, `materialize`, `check-result`, `score`, `blind`, `aggregate` |

## Commands (from the repository root)

```sh
python3 tests/validate_skill.py                    # existing structural check of the skill
python3 evals/evalkit.py validate                  # fixtures, cases, ground truth, placebo, thresholds
python3 -m unittest discover -s tests -v           # framework self-tests on synthetic results
python3 evals/evalkit.py list                      # cases, modes and tags
python3 evals/evalkit.py materialize E22 /tmp/fx   # copy a fixture (and create its symlinks); never executes anything
python3 evals/evalkit.py score evals/examples/synthetic-pass-E19-A1.json --grades evals/examples/grades/synthetic-grades-E19-A1.json
```

## What the self-tests do and do not show

`tests/test_evalkit.py` feeds hand-built passing and failing results to the kit. A pass means *the kit scores those
synthetic inputs as designed*. It is not evidence that USELESS (or any agent) behaves well or badly. Real agent runs
need an external runner that writes the normalized result format described in `PROTOCOL.md` section 3.

## Running a real evaluation (not yet authorized)

Freeze the thresholds, materialize fixtures into a disposable sandbox, run each (case, arm, trial) there, write one
result JSON per run, blind them, grade, then `aggregate`. `aggregate` refuses synthetic data without
`--allow-synthetic` and refuses real data while thresholds are not FROZEN.
