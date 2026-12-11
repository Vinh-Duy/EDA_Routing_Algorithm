# Phase E — Multi-Net Readiness Report

## Technical readiness: GO for authorization preparation, NO held-out execution

The supplementary corpus and protocol are internally frozen and independently reconciled. This session did not route a held-out layout and did not create a live authorization.

## Verified results

- 48 unique layouts; 960 PENDING observations; 960 ledger records; zero attempts and zero route outputs.
- Allocation: 12 low-feasible, 12 feasible-competing, 12 feasible-high-contention, 6 infeasible, 6 unknown-feasibility.
- Net count distribution: 7 layouts with 2 nets, 17 with 3, 18 with 4, 4 with 5, and 2 with 6.
- 36 constructive witnesses independently accepted by `validate_physical.py`.
- 6 infeasible controls have complete middle-column barrier certificates.
- 6 layouts preserve unknown feasibility; they are excluded from the feasible primary denominator.
- Independent net-count, duplicate-hash, schedule, ledger, witness, and campaign-fingerprint verifier passed.

## Development-only D0-D3 pilot

Ten representative layouts were screened across all four variants, 40 observations total. Eight of ten pilot layouts reached complete zero-overflow under each variant. Pilot means were:

| Variant | Mean nodes | Mean production runtime | Mean reroutes |
|---|---:|---:|---:|
| D0 | 276.7 | 1.641 ms | 0 |
| D1 | 560.7 | 2.843 ms | 4 |
| D2 | 560.7 | 2.559 ms | 4 |
| D3 | 287.3 | 1.403 ms | 0.8 |

This is bounded production-path screening, not confirmatory evidence and not held-out result selection.

## Regression and sanitizer

- Full relevant suite: 32 C++ test groups passed.
- Python: 73 tests passed, 2 optional Plotly rendering tests skipped.
- ASan/UBSan: 32 C++ test groups passed.

## Estimated execution

Batched production pilot wall measurements include process launch and were roughly 5–18 ms per observation, while internal routed runtime was about 1.4–2.8 ms. The completed 1,800-observation Phase E campaign ran 2,020 seconds. A conservative pipeline extrapolation for 960 observations is approximately 900–1,200 seconds, but the final run will measure actual wall time.

## Frozen campaign identity

- Campaign fingerprint: `57754ddb56e3d39946a133bfbebaafd1bdd19c4bac4807eb796271abe41de4f6`
- Dataset seed: `2026121207`
- Schedule and ledger: `benchmarks/phase_e_multinet/observation-schedule.json`, `benchmarks/phase_e_multinet/scored-ledger.json`
- Manifest: `benchmarks/phase_e_multinet/dataset-manifest.json`
- Verifier: `benchmarks/verify_phase_e_multinet.py`

## Final authorization and execution procedure

Before any scored execution, create a new authorization object with the exact multi-net campaign fingerprint. It must approve only `57754...`; no prior Phase E authorization is valid. The campaign runner must receive `--scored`, the fresh authorization, and the fresh campaign JSON with no validator override. Run only after an independent review confirms every schedule entry, ledger PENDING record, witness/certificate label, source/validator/executable hash, and all-PENDING state.

Held-out observations must not be run in this session. Resume and analysis are forbidden until a separate fresh owner authorization exists.

## Acceptance verdict

**SUPPLEMENTARY CAMPAIGN COMPLETED.** The replacement campaign reached 960/960 observations. No further authorization or execution cycle is required. Preserve both prior campaigns and do not mix either with this corpus.