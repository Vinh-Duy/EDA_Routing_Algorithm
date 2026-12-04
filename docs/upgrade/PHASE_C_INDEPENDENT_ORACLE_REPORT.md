# Phase C — Independent Oracle and Validator Report

## Independent validator

`benchmarks/validate_physical.py` does not call production graph traversal or accounting code. It:

- parses the layout and configuration independently;
- canonicalizes edge resources from route endpoint pairs;
- checks edge adjacency and blocked/obstacle vertices;
- reconstructs terminal connectivity;
- recomputes per-net resource sets;
- recomputes cross-net usage, overflow, wirelength, VIA count, and objective;
- compares independently computed metrics with machine-readable output.

## Exact oracle

`benchmarks/physical_oracle.py` enumerates simple source-to-target paths in bounded one-net layouts. It is intentionally limited to the fixture set and does not claim scaleable optimal routing. For hard mode it forbids edges with capacity below demand. For soft mode it reports base-cost paths independently of the soft search penalty.

## Known fixtures

| Fixture | Independent result | Production result |
|---|---|---|
| horizontal | feasible, objective 2 | validated, objective 2 |
| VIA | feasible, objective 12 | validated, objective 12 |
| blocked edge | infeasible | no routed net |

## Mutant control

The Python suite duplicates a route edge in an otherwise valid horizontal result. The independent validator detects the duplicate resource and rejects the route.

## Unsupported claims

The exhaustive oracle is not a multi-net exact solver. It does not establish general infeasibility beyond its bounded fixture graph. Search failure or a route failure is not presented as mathematical infeasibility unless the oracle's supported domain proves it.
