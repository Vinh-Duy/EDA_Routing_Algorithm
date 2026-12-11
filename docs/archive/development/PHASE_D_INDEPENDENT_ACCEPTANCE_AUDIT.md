# Independent Phase D Acceptance Audit

## Scope

Independent audit of the current source and the Phase D implementation in `src/NegotiatedRouting.hpp`, including the working-tree repair transition from `a19bc25`.

## D0 compatibility

D0 delegates to `routePhysical(l,pc,"dijkstra")`. A C++ differential test verifies route identity and objective/wirelength metrics against the Phase C baseline. Result: PASS.

## Findings repaired

- Initial routing was counted as rerouting in D1-D3. Repaired; screening reroute attempts now exclude initial routing.
- D2 history addition lacked existing-history overflow protection. Repaired with checked 64-bit addition and `cost_limit` termination.
- Oscillation signatures omitted route structure and D2 history. Repaired to include route edge sets and history values.
- D3 trace lacked selected-net evidence. Repaired with selected-net and usage trace entries.
- Runtime budget is now checked before initial routing and during iterations.

## Remaining limitations

- No general demand-greater-than-one implementation.
- No general multi-net exact optimum oracle.
- Development screening is 3 fixtures × 4 variants × 12 observations and is not comparative superiority evidence.
- D1/D2/D3 behavior has bounded exact coverage only.

## Gate verdict

**GO WITH LIMITATIONS** for implementation correctness and Phase E infrastructure preparation. This is not a general superiority or industrial-routing verdict.
