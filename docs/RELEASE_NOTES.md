# Release Notes

## Summary

This release prepares the EDA Routing Algorithm repository for a clean, reproducible engineering presentation. It preserves completed historical benchmark evidence and closes Phase E with explicit negative and scoped findings.

## Highlights

- C++17 BFS, Dijkstra, A*, multi-terminal, physical-capacity, and D0-D3 routing implementations.
- Independent legacy and physical Python validators.
- Static PNG and interactive HTML route visualizations.
- Reproducible campaign ledger and process-control tooling.
- Architecture, algorithm, reproduction, technical-report, and portfolio documentation.

## Experimental evidence

- Single-net campaign: fingerprint `7c5709055610849860d4c70f22ba2275b7b503163af6a0d3d711453767e94eb6`, 60 layouts, 1,800 observations.
- Replacement multi-net campaign: fingerprint `674e2ef65791b274d9ea1fd94de8cd1485f5e6c95ed3f46ef13ad07c7ebf3866`, 48 layouts, 960 observations.

The multi-net result is a bounded no-benefit negative finding on 36 certified feasible layouts. It does not establish universal congestion effectiveness or industrial performance.

## Verification

Use `make test`, `make sanitize`, `make ci`, and `python3 tests/smoke_cli.py`. Historical campaigns should be verified with campaign-verifier tools rather than rerun.

## Not included

- No manufacturing physical-design implementation.
- No additional scored campaign.
- No automatic commit, tag, push, or hosted release.
