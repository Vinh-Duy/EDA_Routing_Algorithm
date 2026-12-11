# Phase B — Nearest-Terminal Correctness Closure

## Production integration

- Both selectors are implemented in `src/Search3D.hpp`.
- The routing flow calls the selected implementation in `src/RoutingEngine.hpp` for every attachment step.
- `--nearest-selector repeated|multisource` exposes both strategies.
- `repeated` is the genuine original baseline. `multisource` is the opt-in optimization.
- The default remains `multisource` for compatibility with the starting checkout.

## Equivalence argument

For a fixed attachment step, let `T` be the set of current route-tree vertices and let all edge weights be nonnegative and static. The repeated implementation solves `D(T,t)` for each candidate terminal `t`. The multi-source implementation creates a zero-distance super-source connected to every vertex of `T` and performs Dijkstra once. An edge-to-edge reconstruction gives:

`D(T,t) = min_{r in T} D(r,t)`.

This assumes undirected or bidirectionally equivalent traversal costs, the obstacles and legality function are unchanged, and occupancy/history weights are static during the traversal. In this implementation `neighbors()` is symmetric and `edgeCost(a,b)` uses the same per-edge base/VIA/penalty model in both directions. The graph is nonnegative under the parser and search-input bounds.

The terminal key is preserved: `(distance, terminal.z, terminal.x, terminal.y, terminal index)`. Unreachable terminals are excluded. An equal-cost terminal is retained, and the traversal stops only when a popped distance exceeds the selected terminal distance, while equal-distance entries are still examined for tie-breaking.

## Evidence levels

- **Terminal-selection equivalence:** 500 seeded selector contexts plus fixed selector cases passed.
- **Shortest-path cost equivalence:** repeated and multi-source selected distances and indices matched in 500 seeded contexts.
- **Full-route behavioral equivalence:** 200 seeded complete 4x4 routing instances compared success, attached terminal sequence, final tree, wirelength, VIA count, and weighted cost.
- **Exact path-sequence equivalence:** Not claimed. The selector implementation does not necessarily expose or preserve a selected predecessor path, and equal-cost reconstruction may change.
- **Fixed regression:** Six existing Steiner fixtures passed repeated-versus-multi-source full-route comparison.

Independent route-tree validation was used for the full-route randomized cases.

## Adversarial categories covered

Existing tests cover equal-cost ties, duplicate/already-connected terminals, unreachable terminals, obstacles, VIA boundaries, congestion/occupancy, multiple tree vertices, and negative/sentinel distances. The new randomized full-route and selector groups cover 200 and 500 seeded cases respectively.

No claim is made that 500/200 differential cases prove all possible graphs.
