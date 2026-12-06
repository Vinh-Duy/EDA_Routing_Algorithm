# Phase E Final Technical Readiness and Acceptance Audit

## Operational readiness: PASS

The fresh campaign `7c5709055610849860d4c70f22ba2275b7b503163af6a0d3d711453767e94eb6` was authorized for its exact fingerprint, verified using the supported authorization CLI, and executed to the frozen schedule. Final reconciliation found 60 unique layouts, 1,800 scheduled observations, 1,800 attempts, and 1,800 route outputs. Statuses are 1,710 `COMPLETED_COMPLETE` and 90 `COMPLETED_INCOMPLETE`; no pending/running entries, retries, validator failures, infrastructure errors, timeouts, interruptions, or missing outputs remain.

All 1,800 outputs passed independent semantic validation. The physical and legacy validator repairs, systemic fail-fast behavior, signal cancellation, six production-equivalent end-to-end paths, and fresh-corpus separation passed their documented checks. The final full regression passed 32 C++ groups and 73 Python tests with 2 optional skips; ASan/UBSan passed 32 C++ groups.

Actual execution ran from `2026-12-05T09:19:11Z` through `2026-12-05T09:52:51Z` (2,020 seconds). Protected runner, validator, and executable fingerprints matched the frozen manifest during final verification. The final verifier result is retained in `build/phase-e-candidate-20261205/final-verifier.json`.

## Scientific readiness: explicit limits

- E1 repeated/multisource has a supported comparison within the fresh synthetic single-net corpus: both selectors completed 285/300 routes, and their complete paired outcomes had identical route quality. Multisource expanded fewer nodes and performed fewer searches; wall-clock differences are small in absolute units.
- E2 D0-D3 each completed 285/300 zero-overflow routes, with identical complete-route means for wirelength, VIA count, and static objective. D1/D2 added work and runtime without observed quality or completion benefit; D3 showed no benefit.
- Every one of the 60 layouts has exactly one net. The campaign therefore does not measure inter-net congestion, and zero observed overflow cannot establish negotiated-congestion performance.
- The corpus is synthetic and ranges from 20 to 126 grid vertices. It does not support industrial-router comparability or broad scalability claims.
- Feasibility labels remain `UNKNOWN_FEASIBILITY`; the bounded exact oracle does not prove infeasibility or global optimality.
- Paired uncertainty intervals resample layouts, average repeated runs within layout, and are descriptive and unadjusted for multiplicity.

## Final decision

Operational Phase E acceptance is PASS. E1 is accepted within the explicit single-net synthetic scope. Broad E2 negotiated-congestion acceptance is LIMITED/NO-GO. Phase F/G is not ready for broad congestion or industrial-router claims without a separately designed and reviewed multi-net confirmatory study.

The older fingerprint `530ad38553d0988a9231e3d562f4d99068f45ca4703a23a7d8647eeeb15b4958` remains `ABORTED_VALIDATION_INTEGRATION_FAILURE`, with all 941 attempts and historical classifications preserved; it must never be resumed or mixed into the fresh results.

See [PHASE_E_CONFIRMATORY_RESULTS.md](./PHASE_E_CONFIRMATORY_RESULTS.md), [PHASE_E_FINAL_ACCEPTANCE_MATRIX.json](./PHASE_E_FINAL_ACCEPTANCE_MATRIX.json), and [EVIDENCE_REGISTER.md](./EVIDENCE_REGISTER.md).

## Supplementary multi-net closure

Replacement campaign `674e2ef65791b274d9ea1fd94de8cd1485f5e6c95ed3f46ef13ad07c7ebf3866` completed 960/960 observations with 780 complete and 180 incomplete routes, zero overflow, and zero infrastructure or validator failures. On 36 certified feasible layouts, D0-D3 each reached 100% complete zero-overflow routing and every layout-paired contrast was zero. D1/D2 added reroute work without quality benefit. The scientifically credible disposition is a bounded negative/conservative multi-net finding. The original malformed campaign and aborted forensic evidence remain separately preserved. No additional campaign is required.
