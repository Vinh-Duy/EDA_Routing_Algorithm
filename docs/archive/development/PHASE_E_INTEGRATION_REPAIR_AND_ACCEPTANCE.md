# Phase E Integration Repair and Acceptance

## Final status

The integration repairs described below were accepted and the fresh, separately fingerprinted Phase E campaign completed under verified owner authorization. The current campaign fingerprint is `7c5709055610849860d4c70f22ba2275b7b503163af6a0d3d711453767e94eb6`; its final ledger has 1,710 complete and 90 valid incomplete outcomes, with zero infrastructure or independent-validator errors. This completion does not broaden the scientific scope of the dataset: all 60 layouts contain one net, so no inter-net congestion conclusion is supported. See [PHASE_E_CONFIRMATORY_RESULTS.md](./PHASE_E_CONFIRMATORY_RESULTS.md) for the quantitative analysis.

## Repaired contracts

The independent physical validator recognizes the complete production physical configuration keys, including `CONGESTION_ALPHA`, `CONGESTION_BETA`, `CONGESTION_MAX_ITERATIONS`, `CONGESTION_RUNTIME_MS`, `CONGESTION_NET_ORDER`, `CONGESTION_SELECTIVE_LIMIT`, and `CONGESTION_VARIANT`. It still rejects unknown keys, duplicate keys, malformed values, missing mandatory keys, and invalid ranges.

The legacy independent validator supports the production serialization contract: a valid Steiner tree may be represented by `tree_edges` even when `path` is empty. It independently derives wirelength, VIA count, weighted cost, connectivity, and terminal coverage.

## Fail-fast and cancellation

The runner installs campaign-level SIGINT/SIGTERM handlers, interrupts and terminates the active router or validator process group, reconciles the ledger, marks the active attempt interrupted, and prevents subsequent scheduling. Validator process, timeout, and malformed-output failures are fatal systemic failures for campaign execution. Legitimate routed, incomplete, overflow, and semantic route outcomes remain evidence rather than infrastructure failures.

## Physical configuration matrix

Machine-readable evidence: `docs/upgrade/evidence/phase-e-integration/config-compatibility-matrix.json`.

All 60 frozen E2 configuration files parse under the repaired independent parser. Static physical fields control legality, capacity, and route objective. Congestion search fields control D0-D3 search policy and budgets but do not redefine independent static route validity.

## Campaign authorization and corpus status

The old campaign remains `ABORTED_VALIDATION_INTEGRATION_FAILURE` and must not be resumed. The new corpus is physically and fingerprint-wise separate, has 60 layouts and 1,800 scheduled observations, and was authorized only after explicit owner authorization for its exact fingerprint. Its authorization artifact is `build/phase-e-candidate-20261205/owner-authorization.json`; verification passed with the supported authorization CLI. The old owner authorization was not reused.

## Verification status

The direct reproduction `benchmarks/validate_physical.py benchmarks/phase_e/heldout/layouts/certified_01.txt benchmarks/phase_e/heldout/configs/certified_01.cfg benchmarks/phase_e/heldout/attempts/E2-certified_01-d0-r1/attempt-1.json` returns success. Offline revalidation of all 941 available original outputs is complete. The six disposable E1/E2 production-equivalent variant paths passed, systemic validator failure stopped before the next observation, and SIGINT/SIGTERM cancellation was tested. The complete campaign verifier reports `COMPLETED` with 1,800 attempts, 60 unique layouts, matching protected source/executable fingerprints, and no reconciliation errors. The final regression passes 32 C++ groups and 73 Python tests, with 2 optional skips; the sanitizer passes 32 C++ groups.

The original forensic classifications are retained without rewriting: 320 E1 outputs are complete and structurally valid, and 621 E2 outputs are complete zero-overflow routes. The two outputs from historically interrupted observations are among those E2 forensic validations. None of these 941 old outputs is part of the new campaign analysis.

## Acceptance boundary

Operational execution, schedule reconciliation, authorization binding, and independent validation passed. Scientific E1 conclusions remain limited to the small synthetic single-net corpus. E2 did not test contention between nets because each layout has one net; its completion, overflow, and reroute results are not evidence of negotiated-congestion benefit on multi-net layouts. See the [final acceptance matrix](./PHASE_E_FINAL_ACCEPTANCE_MATRIX.json) for the operational PASS and scientific-scope limitation.
