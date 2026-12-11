# Phase D — Algorithm and Correctness Report

## Shortest path

All candidate Phase D traversals use Dijkstra with nonnegative static, present, and historical integer weights. During an individual traversal all edge weights are fixed. Cross-net usage is snapshot-based; same-net resource reuse suppresses the present term.

## Candidate correctness evidence

- Independent Bellman-Ford test covers dynamic nonnegative cost calculation.
- C++ tests cover D0-D3 replay, incumbent quality, and blocked rollback state.
- The horizontal and VIA known fixtures route to the independently expected objective.
- A two-net subset oracle test records bounded exact support and result status.

## Incomplete and invalid state

A route is incomplete until all terminals are connected. A failed route releases no new resources. Invalid routes are never converted into the incumbent. In hard mode, zero-overflow only is capacity feasible. In soft mode, complete overflow remains complete but non-capacity-feasible.

## Oracle scope

The existing exact path oracle remains bounded to one-net simple paths. The secondary subset oracle is limited to at most three nets and 100,000 enumerated combinations. It is not a general multi-net optimum oracle.
