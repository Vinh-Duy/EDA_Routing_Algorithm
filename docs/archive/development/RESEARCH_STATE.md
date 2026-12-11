# Research State

## Implementation and prior phases

- C++17 graph search is in `src/Search3D.hpp`; route growth and independent validation are in `src/RoutingEngine.hpp` and `src/RouteValidation.hpp`.
- Repeated and multisource nearest-terminal selectors are implemented and differentially tested.
- Capacity-mode Dijkstra routing and D0-D3 congestion variants are implemented behind the physical routing interface. D1 uses present congestion, D2 adds bounded history, and D3 selectively reroutes conflict nets.
- The bounded exact oracle covers tiny one-net cases only.
- Phase B-D baselines, independent audits, and screening results remain in their corresponding reports and build evidence. Screening is not a superiority claim.

## Phase E integration closure

- The old campaign `530ad38553d0988a9231e3d562f4d99068f45ca4703a23a7d8647eeeb15b4958` is preserved as `ABORTED_VALIDATION_INTEGRATION_FAILURE`; it must never be resumed.
- All 941 old attempt artifacts remain preserved. The old ledger classification remains 939 `VALIDATION_ERROR`, 2 `INTERRUPTED`, 859 `PENDING`, and zero `RUNNING`.
- Offline forensic revalidation found 320 complete structurally valid E1 routes and 621 complete zero-overflow E2 routes. The two historically interrupted observations had outputs and are included in the 621. These are forensic results, separate from the new campaign.
- The physical validator accepts the complete frozen configuration schema while rejecting unknown or malformed keys. The legacy validator supports `tree_edges` with an empty serialized `path`. Systemic validator failures stop the campaign; SIGINT/SIGTERM cancellation prevents further observations from launching.
- The complete generated schema, all six production-equivalent end-to-end paths, and fresh-corpus separation passed acceptance.

## Fresh owner-authorized confirmatory campaign

- Exact fingerprint: `7c5709055610849860d4c70f22ba2275b7b503163af6a0d3d711453767e94eb6`.
- Dataset seed `2026120507`; 60 fresh layouts; 600 E1 and 1,200 E2 observations.
- Live owner authorization was created and successfully verified against the exact fingerprint.
- Execution ran from `2026-12-05T09:19:11Z` to `2026-12-05T09:52:51Z` (2,020 seconds).
- The final ledger reconciles all 1,800 schedule entries and attempt outputs exactly once: 1,710 `COMPLETED_COMPLETE`, 90 `COMPLETED_INCOMPLETE`, zero infrastructure errors, validator errors, timeouts, interruptions, or missing outputs.
- All 1,800 outputs passed independent semantic validation. Protected runner, validator, and executable fingerprints matched during campaign verification.
- Full regression after the process-control test race fix: 32 C++ groups and 73 Python tests passed, with 2 optional skips. ASan/UBSan passed 32 C++ groups.

## Confirmatory findings and boundaries

- E1: multisource expanded 28,235 nodes versus 45,170 for repeated (37.5% fewer) and averaged 4.35 versus 5.85 searches per observation. Both selectors completed 285/300 routes and produced equal wirelength, VIA count, and weighted objective across all 285 paired complete outcomes. The absolute runtime difference is small.
- E2: D0-D3 each completed 285/300 routes with zero overflow. All complete routes had identical mean wirelength (9.228), VIA count (1.053), and static objective (23.772). D1/D2 added reroute/search work and runtime without changing completion or quality; D3 showed no observed benefit.
- Every one of the 60 layouts has exactly one net. Thus E2 does not test inter-net contention and cannot support broad negotiated-congestion claims. The observed zero overflow is not a multi-net congestion result.
- Grid sizes cover only 20-126 vertices and are synthetic. No industrial scalability or router-comparability conclusion is supported.
- Corpus feasibility remains `UNKNOWN_FEASIBILITY`; there is no mathematical infeasibility proof or global-optimality claim.
- Paired uncertainty intervals resample layouts (10,000 bootstrap replicates); five repetitions are averaged within each layout, never counted as independent layouts. Intervals are descriptive and unadjusted for multiple comparisons.

Operational Phase E acceptance is PASS. E1 is accepted only within its synthetic single-net scope. Broad E2 negotiated-congestion acceptance is LIMITED/NO-GO. Phase F/G is not ready for broad congestion or industrial-router claims pending a separately designed and reviewed multi-net confirmatory study.

See [PHASE_E_CONFIRMATORY_RESULTS.md](./PHASE_E_CONFIRMATORY_RESULTS.md), [PHASE_E_FINAL_ACCEPTANCE_MATRIX.json](./PHASE_E_FINAL_ACCEPTANCE_MATRIX.json), and [EVIDENCE_REGISTER.md](./EVIDENCE_REGISTER.md).

## Supplementary multi-net corpus state

The failed 48-layout campaign `57754...` is preserved as aborted diagnostic evidence. The replacement campaign `674e2ef65791b274d9ea1fd94de8cd1485f5e6c95ed3f46ef13ad07c7ebf3866` completed 960 observations with 780 complete and 180 incomplete outcomes. It has 48 parser-compatible layouts, 36 witnesses, 6 infeasible controls, and 6 unknown cases.

Primary certified-feasible completion was 100% for D0-D3; layout-bootstrap paired effects were zero for D1-D0, D2-D1, and D3-D2. D1/D2 approximately doubled node expansion and rerouted without quality benefit; D3 matched D0 work on feasible layouts. Unknown layouts reached 50% empirical completion; certified infeasible layouts remained incomplete.

This supports a rigorously negative/conservative multi-net finding and does not establish congestion-method superiority. No additional campaign is required. Phase F/G engineering and portfolio completion may proceed without broad congestion claims.

## Engineering closure state

README, visualization, architecture/algorithm/reproduction docs, technical report, portfolio guide, changelog, release checklist, and local CI targets are prepared. The implementation behavior remains unchanged except the runner's systemic failure fail-fast and documented parser coverage. Historical campaign artifacts remain preserved.

## Phase H independent release audit

Final independent verification passed with one blocking defect set repaired: `make clean`, legacy validator CLI syntax, and process-control test timing. Clean build, 82 Python tests, 32 C++ groups, 32 sanitizer groups, `make ci`, CLI smoke, clean-source reproduction, campaign verification, visualization, and documentation-link checks pass. No license was selected and hosted CI was not executed. The project is ready for owner-approved release with documented limitations.
