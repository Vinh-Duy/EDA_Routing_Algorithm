# Algorithms

## Legacy routing

### BFS

BFS minimizes the number of unweighted grid/VIA edges in the accepted unit-edge model. It uses the `BFS3D` implementation and stops unchanged reroutes without hiding conflicts.

### Dijkstra

Dijkstra minimizes the weighted edge cost in `Dijkstra3D.hpp`. The cost model combines planar movement, VIA cost, and other configured penalties.

### A*

A* uses Dijkstra-compatible weighted costs with a consistent Manhattan/VIA lower bound. It does not change route cost semantics and is intended to reduce search work while preserving distance-optimality for the search objective.

## Multi-terminal tree growth

A net can contain a source `S`, target `T`, and repeated `P` terminals. The router starts at the source and attaches remaining terminals in input order or nearest reachable order. Nearest mode may use repeated single-target searches or a multi-source Dijkstra traversal rooted at every vertex of the incumbent tree.

The implementation is greedy and does not claim globally minimum Steiner trees.

## Physical routing

The physical model applies default or edge-specific resource capacities. A route edge is an undirected planar or VIA resource. Static objective cost is wirelength plus VIA cost and configured direction penalties; dynamic negotiated-congestion penalties are not included in static objective cost.

## D0-D3 variants

- **D0:** sequential physical-routing baseline.
- **D1:** full reroute using present resource occupancy/congestion.
- **D2:** full reroute using present congestion plus bounded historical congestion.
- **D3:** deterministic selective reroute of conflicting/incomplete nets.

The variants retain the frozen coefficients and iteration budgets used in the completed experimental campaigns. D3 uses the configured selective limit and deterministic net order.

## Exact references

The repository includes bounded exact/oracle utilities for selected small cases. They are independent evidence tools, not production routing replacements. A `resource_limit` or `unknown` result is not a proof of infeasibility.
