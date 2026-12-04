# Phase D — Negotiated-Congestion Design Specification

This document is design-only. No production Phase D routing is implemented.

## Cost model

For resource `e`, define:

- `c(e)`: integer capacity.
- `u(e)`: current number of distinct routed nets using the resource.
- `d(n)`: net demand, fixed at one resource unit in Phase C.
- `b(e)`: static base edge cost, including planar direction cost or VIA cost.
- `h(e)`: nonnegative historical congestion cost maintained across iterations.
- `p(e)`: present-congestion cost derived from prospective usage.

For an individual shortest-path traversal, edge weight is:

`w(e) = b(e) + p(e,u(e),d(n),owned(n,e)) + h(e)`.

The prospective term only applies if the resource is not already owned by the net in the current construction. The physical resource usage convention is one unit per net: another branch of the same net that reuses `e` is not charged again.

Recommended bounded integer definition:

`p(e) = alpha * max(0, u(e) + d(n) - c(e) + 1)`

where `alpha` is a configured nonnegative integer and `u(e)` is the usage before adding this net. This makes first overflow at capacity cost `alpha`, then progressively more expensive. If the resource is net-owned, `p=0`.

A transparent alternative is `alpha * overflow_after_insert`, used consistently after a tentative insertion. It must be fixed for the whole traversal.

## Historical feedback

After a complete routing pass, for every resource `e`:

- recompute `overflow(e)=max(0,u(e)-c(e))`;
- `h(e) <- h(e) + beta * overflow(e)`.

Recommended `beta` is a positive integer, with overflow recomputed independently from final per-net routes. The implementation must not use search penalties or partial-route counters to update history.

## Arithmetic

Use signed 64-bit integer costs. Static, present, and historical terms are nonnegative. A per-edge and per-path overflow guard is mandatory. Penalties are bounded at a configured maximum. Search cost equals `b + p + h` for this traversal only; it is never physical objective cost.

## State and transactions

Maintain:

- route per net;
- resource owner set per net;
- aggregate usage per resource;
- independent overflow metrics;
- historical cost vector;
- best-so-far snapshot.

Rip-up/reroute must be transactional:

1. snapshot old route and usage;
2. remove only the selected net's resource set;
3. reroute the net;
4. on success, commit resource sets once per net;
5. on failure, restore the exact old route and usage;
6. never accept an invalid route as incumbent.

## Variants

### D0 — Sequential capacity baseline
Use accepted Phase C Dijkstra repeatedly by net order, without reroute state repair. Complexity: `O(N E log V)` plus terminal/reroute work.

### D1 — Full rip-up/reroute with present cost
Rip up all nets and reroute in one deterministic order. Present cost recomputed from current per-resource usage. Retains routes on a failed reroute by snapshot rollback. Removes stale occupancy by rebuilding aggregate usage.

### D2 — Present plus historical congestion
Adds `h(e)` after each pass. This isolates historical feedback from D1. A net is rerouted only if it is in the scheduling set.

### D3 — Selective rip-up/reroute
At each pass, identify nets with conflicts on congested resources, choose deterministic priority, and rip up the top subset. Preserve other nets. This is expected to reduce work but requires robust rollback and anti-oscillation rules.

## Deterministic ordering

Default net priority: numeric net ID, with reverse and conflict-degree tie-breakers only as explicit variants. Resource conflicts are ordered by canonical resource ID. Heap ties use `(distance, vertex z/x/y, sequence)`.

## Termination

- maximum iterations;
- maximum runtime milliseconds;
- wall-clock stagnation for a configured number of passes;
- exact repeated incumbent state as oscillation;
- best-so-far retained after every valid complete route snapshot.

No convergence or feasibility guarantee is claimed.

## Quality ordering

Valid solutions first. Compare incumbents by:

1. unrouted-net count (lower);
2. total overflow (lower);
3. maximum overflow (lower);
4. static objective cost (lower);
5. wirelength (lower);
6. VIA count (lower).

Invalid routes are never eligible incumbents.
