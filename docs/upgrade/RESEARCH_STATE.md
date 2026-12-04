# Research State

## Baseline implementation

- C++17 graph search in `src/Search3D.hpp`.
- A* and Dijkstra share a weighted search; BFS uses unit edge cost.
- Tree growth is in `src/RoutingEngine.hpp`.
- Independent route validation is in `src/RouteValidation.hpp`.
- Layout parsing and legal-neighbor constraints are in `src/LayoutIO.hpp` and `src/IRouter3D.hpp`.
- Historical measurement and evidence scripts are under `benchmarks/`.

## Verified baseline

- HEAD: `94adcb6`.
- Local baseline: 26 C++ test groups passed; 36 Python tests ran, 34 passed and 2 optional Plotly tests skipped.
- ASan/UBSan: 26 C++ groups passed.
- CLI smoke: 24 routing cases and 30 benchmark observations, zero execution/validation errors.
- Evidence verifier: 840 observations in each of three suites verified; 14 source differences in each historical suite correctly reported as source-snapshot differences, not current-source measurements.

## Nearest-terminal state

The starting working tree already contains `Repeated` and `MultiSource` selectors. The legacy repeated implementation invokes one weighted tree search per candidate terminal. The multi-source implementation performs one Dijkstra traversal rooted at all current tree vertices and applies the existing coordinate-and-index tie key.

## Completed during feedback cycle

- Added 200-case full-route repeated/multisource differential coverage.
- Paired 6-layout repeated/multisource benchmark evidence is recorded in `build/phase-b/`.
- Added opt-in capacity-mode Dijkstra routing, capacity/direction/VIA configuration, independent validator, exact bounded oracle, and known fixtures.
- Phase D was intentionally not implemented.

## Independent Phase C audit

- Phase B raw means were recomputed: 36.833 repeated vs 30.167 multisource total nodes, 18.099% reduction.
- Found and repaired transactional usage, planar canonicalization, foreign-terminal, strict-config, and validator defects.
- 44 Python/C++ tests passed with 2 optional skips.
- ASan/UBSan, CLI smoke, and evidence verification passed.
- Independent verdict: GO WITH EXPLICIT LIMITATIONS; production Phase D not authorized.

## Phase D implementation state

- D0-D3 variants are implemented behind `--congestion`.
- D1 uses present congestion; D2 adds bounded persistent history; D3 selectively reroutes conflict nets.
- Transaction snapshots and rollback are in `src/NegotiatedRouting.hpp`.
- 31 C++ groups and 49 Python tests passed in the latest full gate; 2 Plotly tests remained optional skips.
- ASan/UBSan passed 31 C++ groups.
- CLI smoke passed 24 routing cases and 30 observations after rebuilding.
- Bounded screening: 3 fixtures x 4 variants, 12 observations. No superiority claim.

## Independent Phase D and Phase E preflight

- Independent Phase D audit repaired reroute-counter, D2 history-overflow, oscillation-signature, trace, and runtime-budget issues.
- Independent GO WITH LIMITATIONS; 32 C++ groups and 49 Python tests passed after repair, 2 optional skips.
- Development screening recomputation shows 12 observations, 3 unique fixtures, 4 variants.
- Phase E infrastructure has a development-only runner and 4 toy observations. Full scored execution remains NO-GO.

## Phase E campaign freeze

- Final 60-layout held-out synthetic corpus created under `benchmarks/phase_e/heldout/`.
- Final schedule: 600 E1 + 1,200 E2 = 1,800 observations.
- Scored ledger reconciled exactly: 1,800 PENDING, zero attempts, zero outputs.
- Campaign fingerprint: `d40a8fabe903c10110a2765d7eb779664695a83b8ee5e5d23485b594a1fe80a2`.
- Scored execution remains NO-GO and no live authorization exists.

## Phase E final preflight state

- 57 Python/C++ tests pass in the final suite, with 32 C++ and 53? Wait reported final 57 Python: total 57 Python/C++? Text: 32 C++ groups plus 57 Python tests; 2 optional skips.
- Process groups, locking, resume, independent validation, and atomic ledger controls are implemented and tested.
- 4 toy observations ran end-to-end: 3 independently validated complete; 1 blocked control independently classified incomplete.
- Proposed confirmatory schedule: 60 layouts, 1,800 observations.
- Scored execution remains NO-GO; no held-out ledger or authorization exists.

## Remaining limitations

- Capacity configuration remains whitespace-key/value rather than JSON.
- The exact oracle is bounded to one-net tiny layouts.
- Randomized scale testing and public benchmark adaptation remain future work.
- Multi-source runtime measurements show work reduction but only a very small wall-time mean difference.
