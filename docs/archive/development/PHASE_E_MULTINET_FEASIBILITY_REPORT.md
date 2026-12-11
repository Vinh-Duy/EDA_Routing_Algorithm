# Phase E — Multi-Net Feasibility Report

## Final denominators

- 36 certified feasible layouts: 12 low-contention controls, 12 feasible competing-net cases, and 12 feasible high-contention cases.
- 6 certified infeasible controls.
- 6 unknown-feasibility stress layouts.
- 48 layouts total, each with 2–6 distinct nets.

## Feasible witnesses

Constructive witnesses were generated independently of D0-D3. Every one of the 36 witnesses was written separately and then rerun through `benchmarks/validate_physical.py`. The independent validator returned success for all 36 witnesses with zero errors, zero overflow, and every net routed.

## Infeasible certificates

The six infeasible controls place Net1 on opposite sides of a complete barrier occupying every cell in the sole layer's middle column. For the actual 3-neighbor grid semantics, Net1 has no source-target path. This is a structural reachability certificate, independent of heuristic or evaluated-router failure.

## Unknown feasibility

The six unknown-stress layouts have no global-feasibility certificate and no constructive witness. They are not called infeasible and are not included in the certified-feasible primary endpoint. Their 2–3 Dijkstra layers and dense obstacle alternatives remain valid descriptive stress cases.

## Contention evidence

The manifest records net count, terminal count, dimensions, obstacle count, pairwise shortest-path resource-set overlap, shared shortest-path bottleneck resource count, and the one-layer mandatory-cut demand/capacity where applicable.

Observed distribution:

- Net counts: 2 nets = 7 layouts; 3 = 17; 4 = 18; 5 = 4; 6 = 2.
- Grid sizes: 1–3 layers, 5–7 rows, 6–8 columns.
- Low-contention layouts have zero pairwise shortest-path overlap and no retained obstacles or explicit bottlenecks.
- Competing-net layouts include overlap in 2 layouts and one or more shared shortest-path resources in 2 layouts; the strongest pairwise overlap is 0.571429.
- High-contention layouts include explicit capacity-one edge restrictions across the mid-column and measurable overlap in 8 layouts, with shared shortest-path resource counts up to 5.
- Unknown stress layouts have the highest obstacle densities and overlap up to 0.555556.

These values are independent corpus indicators, not outcomes of D0-D3. No layout was selected according to which evaluated variant succeeded or failed.
