# Phase D — Implementation Report

## Implemented scope

The implementation adds opt-in D0-D3 variants in `src/NegotiatedRouting.hpp` and CLI integration in `src/main.cpp`.

- D0: accepted Phase C Dijkstra behavior, preserved as a baseline.
- D1: full reroute per iteration with present congestion.
- D2: full reroute per iteration with present plus bounded persistent history.
- D3: reroute nets associated with overflowing resources, plus previously unrouted nets, up to a selective limit.

## CLI

```sh
./router --physical-routing --physical-config FILE --algorithm dijkstra \
  --congestion d0|d1|d2|d3 --congestion-max-iterations N \
  --congestion-alpha N --congestion-beta N --congestion-runtime-ms N \
  --congestion-net-order numeric|reverse --congestion-selective-limit N
```

Unsupported variants and unsupported algorithms fail clearly. Legacy routing remains the default when `--physical-routing` is absent.

## Mathematical model

For static base cost `b`, present penalty `p`, and history `h`:

`effective(e,n) = b(e) + p(e) + h(e)`

During one Dijkstra traversal, weights are fixed. Present cost is:

`alpha * max(0, used + 1 - capacity)`

and is zero for a resource already owned by the current net. History is updated after D2 routing passes by:

`h(e) <- h(e) + beta * overflow(e)`

No dynamic cost is reported as physical objective or wirelength.

## State management

Each reroute is transactional: snapshot the route set and usage, remove or reroute the selected net, commit once per net resource set on success, and restore the snapshot on failure. Final usage is recomputed from committed net route edges.

## Schema

Schema 4 adds `variant`, `termination_reason`, configuration metadata, attempted/completed iteration counts, reroute counts, search-work metrics, initial/final/incumbent qualities, net routes, and a bounded trace.
