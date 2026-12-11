# Interview Preparation

## Core algorithms

- **A*:** graph search with heuristic guidance; for this model the lower bound is Manhattan planar distance plus 6 per required adjacent-layer transition.
- **Dijkstra:** weighted shortest paths with a zero heuristic.
- **BFS:** unit-edge shortest paths; it intentionally does not optimize weighted VIA/congestion costs.
- **Repeated nearest terminal:** performs separate searches for all remaining terminals.
- **Multi-source Dijkstra:** initializes all current tree vertices with distance zero and settles one graph once.

## Strong answers

- Explain that work-count equivalence does not imply route-sequence equivalence.
- Explain that a search result can be locally valid and still fail cross-net validation.
- Explain why historical benchmark results must not be attributed to the current source without a rerun.
- Explain why a consistent A* heuristic is admissible only under the fixed graph and edge-cost model.

## Negative results and limitations

- No demonstrated runtime improvement should be claimed until matched timing evidence exists.
- Existing capacity and direction abstractions do not exist in the implementation.
- Tree growth is heuristic, not exact Steiner routing.
- Multi-net routing is exclusive-cell, not capacity-based detailed or global routing.
