# Phase D — Experimental Protocol

## Development corpus

Before implementation, create a separate development corpus containing:

- greedy-net-order failure layouts;
- a layout requiring an existing net to move;
- one-to-three resource capacity sharing;
- unavoidable overflow;
- true infeasibility established by the bounded exact subset oracle;
- failed reroute rollback;
- repeated state oscillation;
- negative control mutants.

No final held-out corpus is executed during this session.

## Candidate variants

Compare D0, D1, D2, and D3 under identical:

- layout and net order;
- capacity configuration;
- iteration and runtime budgets;
- cost coefficients;
- random seed if any;
- validator implementation.

## Metrics

- valid complete zero-overflow routing rate;
- unrouted nets;
- total/maximum overflow;
- wirelength;
- VIA count;
- static objective;
- reroute count;
- iterations;
- expanded nodes;
- runtime distribution;
- peak memory;
- termination reason;
- incumbent validity.

## Acceptance tests

Add before implementation:

- manually derived congestion fixtures;
- tiny exact-reference comparisons;
- failed reroute rollback;
- resource double-counting mutant;
- stale usage mutant;
- negative-history update mutant;
- lost-best-solution mutant;
- oscillation replay;
- deterministic replay;
- independent validator on every scoreable result.

A heuristic failure is never exact infeasibility. Final confirmatory data remains separate and untouched until a separate Phase E freeze.
