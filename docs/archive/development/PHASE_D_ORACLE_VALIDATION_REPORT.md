# Phase D — Oracle Validation Report

## Independent references

- `benchmarks/physical_oracle.py`: enumerates simple source-to-target paths for bounded one-net layouts.
- `benchmarks/physical_subset_oracle.py`: enumerates path combinations and canonical resource sets, with a three-net and 100,000-combination limit.
- `benchmarks/validate_physical.py`: recomputes legal resources, connectivity, overflow, metrics, and hard-capacity validity without production graph accounting.

## Known outcomes

- Horizontal fixture: optimum 2.
- VIA fixture: optimum 12.
- Blocked-edge fixture: infeasible.

## Phase D limit

The oracle campaign establishes bounded exact-reference evidence only. It does not prove global optimality for arbitrary multi-net or multi-terminal Phase D layouts. Dynamic congestion search quality is therefore a heuristic result, not a globally optimal claim.
