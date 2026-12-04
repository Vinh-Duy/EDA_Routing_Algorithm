# Phase D Final Repair Acceptance

## Repairs

- Initial routing is excluded from reroute counters.
- D1/D2/D3 attempted and successful reroute accounting reconciles with iteration traces.
- D2 checked history arithmetic uses 64-bit overflow guards for multiplication and addition.
- Oscillation signatures include aggregate usage, route edge structure, and D2 history.
- D3 trace records selected net names and usage size.
- Cooperative runtime budgets are checked during initial routing and iterations.

## Independent acceptance

- D0 equals the accepted Phase C route and quality on a differential fixture.
- Reroute counters and D3 no-conflict behavior pass focused C++ tests.
- Bellman-Ford dynamic-cost differential passes.
- ASan/UBSan passes 32 C++ groups.
- Full suite passes 32 C++ groups and 57 Python tests with 2 optional skips.

## Remaining scope

Demand greater than one, general multi-net exact optimization, public benchmark compatibility, and arbitrary-concurrency scored timing remain outside the accepted implementation scope.
