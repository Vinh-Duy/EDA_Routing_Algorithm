# Phase F/G — Engineering, Visualization, Documentation and Portfolio Completion

## Verdict

**Phase F/G: ACCEPTED**; final Phase H independent audit subsequently repaired release blockers. for final independent release review, subject to normal owner review and optional hosted CI execution.

## Implemented improvements

- Rewrote `README.md` with a concise, evidence-backed landing page and exact reproduction commands.
- Added static PNG routing visualization from actual route JSON/layout/config artifacts.
- Added `--layout`, `--config`, `--layer`, `--png`, and `--html` support to `visualize.py`.
- Added coordinate/layer/multiple-net visualization tests.
- Added Make targets for parser-harness generation and bounded `ci` execution.
- Improved GitHub Actions with replacement-corpus freeze verification and static visualization testing.
- Added architecture, algorithms, reproduction, technical-report, portfolio, release notes/checklist, and changelog documents.
- Preserved all historical and replacement campaign evidence without rerunning or pooling experiments.

## Profiling

A bounded 100-process run of `benchmarks/layouts/simple_2d.txt` used Dijkstra and produced median 9.685 ms wall time, mean 10.651 ms, and p95 16.113 ms. This is a process-launch-inclusive development fixture, not a benchmark of large workloads or a speedup claim. No low-risk optimization was justified because the repository already separates search, routing, and independent validation and the measured fixture is not a demonstrated bottleneck.

## Test and sanitizer status

Actual repository gate: 32 C++ test groups, 82 Python tests, 2 optional Plotly skips, and 32 ASan/UBSan C++ groups. CLI smoke passed 24 routing cases and 30 benchmark observations with zero execution/validation errors. Final targeted static-visualization and replacement-campaign tests pass. Full suite should be rerun after all final source/documentation edits.

The existing GitHub workflow is configured locally but no hosted run is claimed unless GitHub Actions executes it.

## Documentation and evidence

Created [technical report](../TECHNICAL_REPORT.md), [architecture](../ARCHITECTURE.md), [algorithms](../ALGORITHMS.md), [reproduction guide](../REPRODUCTION.md), [portfolio guide](../portfolio/PROJECT_PORTFOLIO.md), [changelog](../../CHANGELOG.md), [release notes](../RELEASE_NOTES.md), and [release checklist](../RELEASE_CHECKLIST.md).

## Files changed

Representative implementation files:

- `visualize.py`
- `Makefile`
- `.github/workflows/eda-validation.yml`
- `README.md`
- `tests/test_visualize.py`
- `CHANGELOG.md`

Documentation and governance files include the deliverables listed above plus the existing HANDOFF, research state, decision log, evidence register, and Phase E reports.

## Remaining Phase H tasks

No Phase H or additional research phase is required. Remaining owner tasks are optional: independent release review, hosted CI execution, license decision, commit/tag/push, and external publication of prebuilt release assets.

## Final limitations

- Educational grid model, not industrial manufacturing routing.
- Synthetic small-corpus experimental evidence.
- Local runtime measurements are not portability or scalability claims.
- No global optimality guarantee for the complete router.
- No hosted CI execution claim beyond the configured workflow.
