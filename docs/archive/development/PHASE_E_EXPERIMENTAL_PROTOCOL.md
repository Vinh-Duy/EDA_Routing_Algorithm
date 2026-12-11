# Phase E — Experimental Protocol

## Scope

This protocol is frozen for future scored execution, but no held-out campaign is authorized or executed here.

## Research questions

E1: repeated versus multisource nearest-terminal selection work and route quality.

E2: D0 versus D1/D2/D3 under matched hard or soft capacity semantics.

E3: scaling in grid size, layer count, net count, obstacle density, capacity pressure, and VIA cost.

E4: bounded exact-reference feasibility and objective gaps.

## Variants

- repeated and multisource selectors, matched on legacy semantics.
- D0, D1, D2, D3, matched by configuration and budget.

## Exact proposed confirmatory schedule

Proposed: 60 layouts (12 certified, 12 sparse, 12 dense, 12 multilayer/scaling, 12 infeasible/high-contention controls). Phase D comparison: 60 layouts × 4 variants × 5 repetitions = 1,200 observations. Legacy selector comparison: 60 compatible layouts × 2 strategies × 5 repetitions = 600 observations. Combined proposed total: 1,800 observations. This is frozen as a synthetic proposal with no live scored authorization.

## Dataset freeze

- archived layouts: regression only;
- certified tiny fixtures: exact feasibility evidence required;
- development corpus: tune here only;
- held-out synthetic corpus: no inspection or tuning before freeze;
- infeasible controls: separate exact evidence required.

## Measurement unit

The layout is the independent experimental unit. Repeated timings are repeated measurements of the same layout, not independent layout samples.

## Budgets

Use iteration and runtime budgets frozen before execution. Equal and variant-specific search-work budgets are reported separately. Results with differing budgets are not pooled.

## Metrics

Success/zero-overflow rate, unrouted nets, total/maximum overflow, wirelength, VIA count, static objective, reroutes, iterations, nodes, searches, runtime, peak memory, and termination reason.

## Missing observations

Missing, invalid, stale, timed-out, process-error, and duplicate observations remain explicit statuses and are never silently dropped or scored as success.

## Scored execution gate

All deliverables below must pass and separate authorization must be provided. This session creates no scored ledger.
