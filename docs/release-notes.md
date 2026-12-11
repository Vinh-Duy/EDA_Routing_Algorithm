# Release Notes

## Summary

This release organizes the EDA Routing Algorithm repository for reproducible engineering review and portfolio presentation. It preserves all completed historical benchmark evidence and documents both the positive single-net selector findings and the bounded negative multi-net negotiated-congestion findings.

## Highlights

- C++17 BFS, Dijkstra, A*, multi-terminal tree growth, multi-source nearest-terminal selection, capacity-aware physical routing, and D0–D3 congestion-routing variants.
- Independent legacy and physical Python output validators plus bounded exact reference oracles.
- Static PNG and interactive HTML route visualizations under `visualization/`.
- Reproducible campaign ledger, atomic attempt logging, and process-control verification tooling.
- Consolidated architecture, algorithm, reproduction, technical-report, and portfolio documentation under `docs/`, with historical records archived in `docs/archive/`.

## Experimental evidence

- **Single-net campaign:** fingerprint `7c5709055610849860d4c70f22ba2275b7b503163af6a0d3d711453767e94eb6`, 60 layouts, 1,800 observations (1,710 complete, 90 valid incomplete).
- **Multi-net campaign:** fingerprint `674e2ef65791b274d9ea1fd94de8cd1485f5e6c95ed3f46ef13ad07c7ebf3866`, 48 layouts, 960 observations (780 complete, 180 valid incomplete).

The multi-net study is a bounded negative/no-benefit finding on 36 certified feasible layouts: D0–D3 all reached 100% complete zero-overflow routing with zero paired feasibility or quality differences. It does not establish universal congestion effectiveness or industrial performance.

## Verification

Use `make test`, `make sanitize`, `make ci`, and `python3 tests/smoke_cli.py`. Historical campaigns should be checked with the independent campaign verifiers (`benchmarks/verify_single_net_campaign.py`, `benchmarks/verify_multinet_campaign.py`, and `benchmarks/verify_evidence.py`) rather than rerun.

## Out of scope

- No industrial manufacturing physical-design rules, timing, or parasitic extraction.
- No additional scored experimental campaigns.
