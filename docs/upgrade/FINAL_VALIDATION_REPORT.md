# Final Validation Report

## Initial state

- Branch: `main`, 3 commits ahead of upstream.
- HEAD: `94adcb6`.
- Starting working tree had 6 modified tracked files and 3 untracked experiment directories.
- The starting patch was preserved in `build/upgrade-baseline/working-tree.patch`.

## Commands and outcomes

| Gate | Outcome |
|---|---|
| `make test PYTHON=python3` | PASS: 27 C++ groups, 36 Python tests, 2 optional skips |
| `make sanitize PYTHON=python3` | PASS: 27 C++ groups with ASan/UBSan |
| `python3 tests/smoke_cli.py` | PASS: 24 routing cases, 30 observations, 0 errors |
| `python3 benchmarks/verify_evidence.py` | PASS: all 3 archived 840-row suites preserved; source differences disclosed |

Toolchain: Apple Clang 14.0.3, Python 3.10.11, GNU Make 3.81.

## Historical evidence

The evidence verifier confirmed the archived datasets, figures, statistics, and raw results remain unchanged. It explicitly reports source differences for archived snapshots versus the current checkout; these are not presented as rerun timings.

## Final acceptance classification

- Phase A: **PASS**
- Phase B: **PASS** for selection-equivalence and differential coverage; performance improvement is **NOT MEASURED** and will not be claimed.
- Phase C: **BLOCKED**; no independent capacity format/oracle was frozen.
- Phase D: **NOT RUN**; depends on Phase C.
- Phase E: **PARTIAL**; baseline historical and local smoke evidence exist, but a fresh frozen confirmatory physical/capacity corpus does not.
- Phase F: **PARTIAL**; existing CI and visualization remain intact; no new capacity visualization was implemented.
- Phase G: **PARTIAL**; upgrade reports exist, but README/portfolio documents were not rewritten to claim unsupported features.
- Final independent audit: **PARTIAL**; no critical defect was found in the audited nearest-selector changes, while advanced phases remain unresolved.
