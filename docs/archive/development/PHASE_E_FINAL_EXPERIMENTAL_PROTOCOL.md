# Phase E — Final Experimental Protocol

## Primary questions

- **E1:** Is multisource terminal selection work-equivalent and faster on matched legacy layouts?
- **E2:** Do D1 present congestion, D2 history, or D3 selective reroute improve complete zero-overflow routing relative to D0?
- **E3:** How do routing work and quality scale across grid, layer, terminal, obstacle, capacity, and cost strata?
- **E4:** What feasible/optimum information is certified for bounded exact-reference layouts?

## Frozen population

60 synthetic held-out layouts: 12 certified tiny, 12 sparse, 12 dense, 12 multilayer/scaling, 12 infeasible/high-congestion controls.

## Allocation

- E1: 60 layouts × 2 selector strategies × 5 repetitions = 600 observations.
- E2: 60 layouts × 4 D0-D3 variants × 5 repetitions = 1,200 observations.
- E3: strata analysis derived from E1/E2; no separate observations.
- E4: exact fixtures are certification witnesses, not extra observations.

Total: **1,800 observations**. The original proposed count is retained because it gives five timing repetitions, five variant comparisons, and meaningful layout-strata coverage without adding repeated trivial layouts.

## Metrics

Valid complete zero-overflow rate, completeness, unrouted nets, overflow, wirelength, VIA count, objective, reroutes, searches, nodes, iterations, runtime, and termination reason.

## Statistical unit

The layout is the independent sample. Repeated runs are repeated measurements. Paired layout differences and repetition-aware summaries are required.

## Held-out separation

Held-out layouts are created only for this freeze. No held-out layout is routed for tuning. Development fixtures remain separate.
