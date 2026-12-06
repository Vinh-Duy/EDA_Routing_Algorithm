# EDA Routing Algorithm — Portfolio and Interview Guide

## Repository description

C++17 layered-grid routing project with independent validators, multi-source terminal selection, physical capacity resources, D0-D3 congestion variants, reproducible campaign evidence, and static/interactive route visualization.

## Short project description

Built a C++17 EDA routing engine for layered grids, including weighted graph search, greedy multi-terminal growth, capacity-aware routing, and independent validation. Measured and documented synthetic benchmark results without overstating industrial applicability.

## Longer technical description

The project implements BFS, Dijkstra, and A* routing, multi-source nearest-terminal attachment, physical resource capacities, VIA accounting, and D0-D3 rerouting. Python tools independently validate route geometry and aggregate demand. Campaign infrastructure preserves ledgers, immutable attempts, hashes, authorization, and process-control evidence. A completed synthetic study showed a 37.49% node and 25.64% search reduction for multi-source selection in its single-net corpus, plus a 39.3% lower mean measured runtime on that one machine. A completed 48-layout multi-net study found no paired feasibility or quality improvement between D0-D3 on certified feasible layouts.

## CV bullets

- Implemented C++17 BFS/Dijkstra/A*, multi-terminal routing, capacity-aware resources, and D0-D3 rerouting behind common CLI and JSON interfaces.
- Built independent Python validators and campaign tooling that preserved 2,760 experimental observations and enforced hashes, ledger reconciliation, fail-fast parser handling, and atomic attempts.
- Reduced measured search nodes and path searches by 37.49% and 25.64% with multi-source nearest-terminal attachment in a 60-layout synthetic single-net campaign while preserving paired complete-route quality.

## 30-second explanation

I built an educational EDA routing engine that represents circuits as layered grids and uses graph search to connect nets while respecting resources. I separated routing from independent validation and measured search work and route quality. In a synthetic single-net study, multi-source terminal selection reduced nodes and searches; in a later multi-net study, negotiated-reroute variants did not improve certified-feasible routing, which I documented as a negative result rather than hiding it.

## Two-minute explanation

Grid vertices are coordinates and edges are planar or VIA resources. Legacy routing gives exclusive grid ownership; physical mode gives resources capacities and static cost. BFS, Dijkstra, and A* share a 3D interface. Multi-terminal nets grow greedily. Multi-source selection roots one Dijkstra traversal at every occupied tree vertex instead of rebuilding searches for each candidate terminal.

Physical D0-D3 variants add present/history congestion and reroute schedules. The implementation counts reroute attempts and preserves incumbent routes. Independent validators reconstruct terminal connectivity and resource usage rather than trusting router success flags.

Two campaigns demonstrate the engineering approach. A 60-layout single-net campaign supports a positive multi-source work/quality result in its explicit scope. A 48-layout replacement multi-net campaign found no feasibility or route-quality benefit for D1-D3 over D0 on 36 certified feasible layouts. The negative result is retained with ceiling-effect and synthetic-corpus limitations.

## Likely interview questions

### How did multi-source improve work?

It roots one Dijkstra traversal at every vertex already in the partial tree. This avoids repeated searches for candidate terminals. In the Phase E single-net campaign, nodes fell from 45,170 to 28,235 and searches fell from 1,755 to 1,305.

### Why is A* not an exact Steiner solution?

A* gives exact shortest paths for the configured cost model, but terminal and net scheduling remain greedy. It does not enumerate Steiner tree alternatives.

### How does physical capacity differ from legacy routing?

Legacy routing requires exclusive grid ownership across nets. Physical mode counts per-resource edge demand and compares aggregate demand with default or edge-specific capacity.

### How did independent validation work?

A Python validator parses layouts and configurations, reconstructs route graphs from edge objects, checks geometry and terminal connectivity, tracks foreign-terminal constraints, aggregates resource use, and verifies metrics and success flags.

### How did you handle negative findings?

The first multi-net campaign exposed a malformed layout and was preserved as aborted evidence. The replacement completed 960 observations and found that D0-D3 all achieved 100% on certified feasible layouts. D1/D2 added reroute work without benefit, so the result is documented as no observed benefit rather than superiority.

## Limitations

- Educational grid model, not manufacturing-ready physical routing.
- Small synthetic layouts and bounded exact oracle.
- No timing, spacing, parasitic, or detailed manufacturing-rule model.
- Runtime measurements are local and non-portable.
- No claim of industrial scalability or universal congestion effectiveness.

## Technical discussion points

- Deterministic net and terminal tie-breaking.
- A* heuristic consistency.
- Greedy Steiner-like tree limitations.
- Multi-source search and path reconstruction.
- Present and historical congestion.
- Transactional reroute rollback.
- Layout, campaign, executable, and validator fingerprints.
- Fail-fast parser/configuration handling.
- Layout-bootstrap versus repeated-run independence.
