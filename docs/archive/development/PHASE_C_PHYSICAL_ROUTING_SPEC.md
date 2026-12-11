# Phase C — Physical Routing Resource Specification

## Scope

This specification defines an opt-in **capacity-based global-routing abstraction**. It is not detailed routing, DRC-clean routing, timing signoff, or a foundry-qualified physical model. The legacy exclusive-cell CLI behavior remains unchanged unless `--physical-routing` is explicitly supplied.

## Graph

The graph vertices are grid positions `(z,x,y)` where `0 <= z < layers`, `0 <= x < rows`, and `0 <= y < cols`. An obstacle or a zero-capacity resource cannot be used.

Planar edges are between orthogonally adjacent cells on the same layer. VIA edges are between `(z,x,y)` and `(z+1,x,y)`. All edges are undirected for search. Edges outside the layout are absent.

For overflow and accounting, every undirected edge has one canonical resource identifier:

- planar: `P:z:min_vertex:max_vertex`
- VIA: `V:z1:z2:x:y`

The canonical identifier is independent of route direction. A VIA resource also canonicalizes `(z,z+1)` in ascending layer order. Planar canonicalization uses lexicographic comparison of `(z,x,y)`, not a hash; opposite traversal directions therefore produce the same identifier.

Terminal ownership is exclusive: a source or target/P terminal cell belonging to one net is not traversable by another net. Coincident terminals are supported only when they belong to the same net.

## Blocked resources

A layout cell containing `#` is blocked. A physical configuration may block a listed edge with capacity zero. Zero capacity is semantically the same as unavailable for hard-capacity routing and contributes overflow usage only in soft-capacity routing when a route is present.

## Layer directions

Each layer declares `horizontal`, `vertical`, or `both`. A horizontal layer prefers y movement and penalizes x movement. A vertical layer prefers x movement and penalizes y movement. `both` removes direction penalties. Hard prohibition of nonpreferred movement is not modeled in this phase; nonpreferred movement is always permitted with a nonnegative soft penalty.

Horizontal movement cost is `planar_horizontal_cost`. Vertical movement cost is `planar_vertical_cost`. The nonpreferred penalty is added to the corresponding movement. Adjacent-layer movement cost is `via_cost`.

## Capacity and demand

Each resource has an integer capacity. The default is `default_capacity`; an explicit `EDGE` entry overrides it. Routing demand is one resource unit per net. Multiple routed branches of the same net share a resource and count once for that net. Cross-net demand is additive: one use for each net's edge set.

For resource `e`:

- `usage(e)` is the number of distinct nets using it.
- `residual(e) = capacity(e) - usage(e)`.
- `overflow(e) = max(0, usage(e) - capacity(e))`.

The final validator recomputes usage from routed net edge sets rather than trusting search counters.

## Routing validity and success

Structural validity requires nonempty routes, terminal endpoints, one-cell orthogonal transitions, legal layout vertices, legal resource transitions, and terminal connectivity. Hard-capacity mode additionally requires every resource usage no greater than capacity. Soft-capacity mode allows overflow and reports it; it is structurally and capacity-complete if every net is routed and no soft route is illegal. A net that is not routed makes the complete routing unsuccessful.

Heuristic or search failure is not reported as mathematical infeasibility. Exact infeasibility is established only by a bounded independent exact oracle.

## Objectives

The routing objective is the minimum physical base cost for exact oracle comparisons:

`objective = planar_horizontal_cost*h + planar_vertical_cost*v + nonpreferred_penalty*n + via_cost*via`.

For soft congestion searches, a configurable nonnegative `soft_overflow_penalty` may be added as a temporary search penalty. It is not included in the physical objective or in independent overflow calculations.

Also report:

- wirelength: number of planar resource uses by each final route, counting once per net per edge
- VIA count: number of directed VIA graph steps
- total overflow: sum of per-resource overflow
- maximum overflow: largest resource overflow
- unrouted net count

## Configuration format

The production CLI reads a whitespace-based key/value configuration from `--physical-config`:

```text
LAYERS 3
DIRECTION 0 horizontal
DIRECTION 1 both
DIRECTION 2 vertical
PLANAR_HORIZONTAL_COST 1
PLANAR_VERTICAL_COST 1
NONPREFERRED_PENALTY 2
VIA_COST 6
SOFT_OVERFLOW_PENALTY 100
DEFAULT_CAPACITY 1
MODE soft
EDGE z x y z x y capacity
BLOCKED z x y
```

Unknown, duplicate, trailing-token, or contradictory settings are rejected. `LAYERS` and `MODE` are required; every layer requires exactly one `DIRECTION`. Costs are bounded by `10^12` and capacities by `10^9` in this implementation; overflow and candidate accumulation also reject overflow. `MODE hard` or `MODE soft` is required. A hard mode route rejects an edge once its cross-net usage has reached capacity. Soft mode permits capacity violation and charges `SOFT_OVERFLOW_PENALTY` for search-side congestion while computing independent overflow afterward.

## Route representation

The output adds `routing_mode: "physical_capacity"`, a `physical` metrics object, and per-net `edges` represented by ordered endpoint pairs. It retains legacy fields where practical for compatibility.

## Unsupported models

The abstraction has no timing, pin geometry, wire/via enclosure, DRC, antenna, crosstalk, detailed-cell blockage, routing pitch, or manufacturing-rule semantics.
