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

## Remaining limitations

- Capacity configuration remains whitespace-key/value rather than JSON.
- The exact oracle is bounded to one-net tiny layouts.
- Randomized scale testing and public benchmark adaptation remain future work.
- Multi-source runtime measurements show work reduction but only a very small wall-time mean difference.
