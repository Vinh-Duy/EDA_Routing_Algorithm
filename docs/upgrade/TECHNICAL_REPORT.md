# Technical Report

## Scope completed

This session preserved the starting repository state and completed an independent baseline audit plus nearest-terminal differential validation.

## Algorithm findings

- A* and Dijkstra use the same nonnegative weighted edge model, but A* uses a consistent Manhattan/VIA lower bound.
- BFS minimizes unit edges and does not use occupancy/history objective differences.
- The layout parser enforces positive dimensions, a one-million-cell bound, complete S/T pairs, unique role pins, and matching P terminals.
- Route-tree validation independently checks geometry, obstacles, connectivity, cycles, terminals, and cross-net conflicts.
- A* and Dijkstra reroute based on congestion history; BFS stops after one pass because congestion penalties do not change its unit-edge objective.

## Nearest-terminal optimization

The current implementation retains `repeated` as a baseline and provides `multisource` as the optimized selector:

- Repeated mode performs a weighted tree search per remaining candidate terminal.
- Multi-source mode roots Dijkstra at every occupied vertex of the current tree in one traversal.
- Both use the same weighted cost semantics and terminal key: distance, terminal z/x/y, then terminal index.
- Repeated route reconstruction remains explicit in the routing phase, so the implementation does not claim exact path-sequence equivalence from the selector alone.

## Validation

A 500-case seeded randomized differential test now compares both selectors for reachability, selected terminal, and weighted distance. Fixed-fixture tests and the existing six-layout regression test also pass.

## Not implemented as production features

No capacity-based edge ownership, direction policy, independent overflow accounting, negotiated-congestion rerouter, or public physical-routing adapter was found in the starting implementation and they were not added without a frozen, independent format and oracle. This remains an explicit limitation rather than a false completion.
