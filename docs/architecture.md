# Architecture

## Execution pipeline

```text
layout/config files
        |
        v
LayoutIO + PhysicalRouting parsing
        |
        v
RoutingEngine or NegotiatedRouting
        |
        v
route JSON + metrics
        |
        v
independent Python validator
```

## Core components

- `src/LayoutIO.hpp`: parses the grid, obstacles, pins, terminal IDs, and net identities.
- `src/IRouter3D.hpp`, `AStar3D.hpp`, `Dijkstra3D.hpp`, `BFS3D.hpp`: graph-search implementations behind a common interface.
- `src/Search3D.hpp`: weighted and unit-cost search helpers.
- `src/RoutingEngine.hpp`: legacy net sequencing, terminal attachment, rerouting, conflict accounting, and result classification.
- `src/PhysicalRouting.hpp`: capacity-aware resource keys, edge costs, and physical route quality.
- `src/NegotiatedRouting.hpp`: D0-D3 iteration, present/history congestion, reroute rollback, and D3 selective reroutes.
- `src/JsonOutput.hpp`: deterministic JSON serialization for legacy and physical outcomes.
- `benchmarks/validate_output.py` / `validate_physical.py`: independent geometry, connectivity, capacity, and metric validation.

## Graph model

The layered grid is represented by integer coordinates `(z,x,y)`. A planar edge connects adjacent row or column coordinates; a vertical edge connects adjacent layers. The physical model represents each undirected planar or VIA resource separately and applies capacity to aggregate resource demand.

## Resource ownership

Legacy routing uses exclusive grid-cells across different nets. Within a single net, a route tree may share cells and edges. Physical capacity routing counts unique routed net-resource usage and permits or rejects aggregate demand according to the selected hard/soft mode.

## Result ownership

Routing code computes candidate routes and metrics. Independent validators reconstruct connectivity and usage from output edges. Only validated outputs are classified as complete for the experimental pipeline.

## Determinism and failure handling

Net and terminal tie-breaking are explicit. The CLI rejects duplicate pins, malformed dimensions, unknown options, aliasing input/output paths, and incompatible physical options. The benchmark runner preserves one immutable attempt per observation, reconciles ledger state atomically, and stops on systemic validator/parser failures.
