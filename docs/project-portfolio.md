# EDA Routing Algorithm — Portfolio and Interview Guide

## Repository summary

A C++17 layered-grid circuit routing engine with independent Python validators, multi-source nearest-terminal selection, capacity-aware physical resources, D0–D3 negotiated-congestion variants, bounded exact reference oracles, reproducible campaign evidence, and static/interactive route visualization.

## Short project description

Built a C++17 educational EDA routing engine for multilayer grids implementing BFS, Dijkstra, A*, incremental multi-terminal tree growth, capacity-aware physical routing, and D0–D3 congestion variants, verified by independent Python validators and bounded exact oracles. Measured and documented both positive selector optimizations and negative congestion findings on synthetic benchmarks without overstating industrial applicability.

## Technical overview

The project separates layout parsing, graph search, multi-terminal tree growth, capacity/congestion modeling, JSON serialization, and independent output validation. Core routing algorithms share a unified 3D interface (`IRouter3D`) so heuristic and cost-model differences can be isolated cleanly. Campaign infrastructure enforces layout/config/validator/executable SHA-256 fingerprints, atomic ledger updates, fail-fast parser validation, and process-group cleanup.

Across two statistically separate synthetic experimental campaigns (2,760 independently validated observations across 108 layouts):
- **Single-net campaign (60 layouts, 1,800 observations):** Multi-source nearest-terminal selection reduced expanded nodes by **37.49%** (28,235 vs. 45,170), reduced shortest-path searches by **25.64%** (1,305 vs. 1,755), and lowered measured mean runtime by **39.30%** (0.1986 ms vs. 0.3272 ms on the tested machine) while preserving identical wirelength, VIA count, and weighted objective on all 285 paired complete routes.
- **Multi-net campaign (48 layouts, 960 observations):** Across 36 independently certified feasible multi-net layouts, all four D0–D3 variants achieved **100% complete zero-overflow routing** with zero paired feasibility or route-quality differences. D1 and D2 added reroute and search work without observed improvement; D3 matched D0 work. This is reported transparently as a bounded negative/no-benefit finding.

## CV bullets

- Engineered a C++17 layered-grid EDA router implementing BFS, Dijkstra, A*, incremental multi-terminal tree growth, capacity-aware physical resources, and D0–D3 negotiated-congestion variants behind deterministic CLI and JSON interfaces.
- Built independent Python route validators, bounded exact oracles (exhaustive multi-net and Dreyfus–Wagner Steiner DP), sanitizer checks (ASan/UBSan), and reproducible campaign tooling preserving 2,760 independently validated observations with SHA-256 provenance and atomic ledgers.
- Reduced search node expansions by 37.49%, shortest-path searches by 25.64%, and local mean runtime by 39.30% via multi-source nearest-terminal selection on a 60-layout synthetic corpus while preserving identical paired complete-route quality.

## 30-second pitch

I built an educational C++17 EDA routing engine that models multilayer circuits as layered grids and connects multi-terminal nets under resource constraints. To ensure correctness, I decoupled route generation from independent Python validators and bounded exact oracles. In a 60-layout synthetic single-net study, replacing repeated single-target probes with a single multi-source Dijkstra traversal cut expanded nodes by 37.49% and searches by 25.64% with identical complete-route quality. In a separate 48-layout multi-net study, negotiated-congestion variants did not outperform sequential routing on certified feasible layouts—which I documented transparently as a bounded negative result.

## Two-minute technical walkthrough

Grid vertices represent integer coordinates `(z, x, y)`, with planar movement edges and adjacent-layer VIA edges. In legacy mode, different nets require exclusive grid-cell ownership; in physical capacity mode, each undirected planar or VIA resource tracks aggregate demand against configurable capacities, layer directions, and hard/soft overflow rules.

BFS, Dijkstra, and A* share the `IRouter3D` interface. Multi-terminal nets (`S`, `T`, and `P` pins) grow greedily from the source. Under `nearest` terminal ordering, the baseline selector runs a separate search probe for each candidate terminal; the optimized multi-source selector initializes a single Dijkstra traversal from every occupied vertex of the incumbent tree, cutting redundant graph settlements while choosing identical nearest candidates under explicit tie-breaking.

In physical mode, variants D0–D3 add present and bounded historical congestion costs plus full or selective rerouting with rollback-safe incumbent preservation. Independent Python validators reconstruct graph connectivity and resource usage directly from output JSON rather than trusting router metrics. Two frozen campaigns (1,800 single-net and 960 multi-net observations) illustrate both a verified algorithmic work reduction and an honest negative result caused by a feasibility ceiling effect.

## Technical interview Q&A

### 1. How did multi-source terminal selection reduce search work without changing complete-route quality?

The baseline `repeated` selector ran a fresh weighted search from the incumbent tree for every remaining unconnected terminal to find the closest one. `multisource` seeds one Dijkstra traversal simultaneously from all vertices already in the partial tree with distance zero, stopping as soon as the nearest reachable candidate terminal is settled under the same weighted cost model and coordinate tie-breaking `(distance, z, x, y, index)`. In the 60-layout single-net campaign, total expanded nodes fell from 45,170 to 28,235 (-37.49%) and searches fell from 1,755 to 1,305 (-25.64%), with identical wirelength, VIA count, and weighted cost on all 285 paired complete routes.

### 2. Why can fewer expanded nodes still take more wall-clock time?

Expanded nodes measure only graph-settlement count, not total execution cost. Priority-queue maintenance, memory allocation, grid initialization, route validation, cache locality, and OS scheduling all contribute. Even though the router uses `steady_clock` around routing and validation (excluding parsing, JSON I/O, and plotting), runtime must always be measured empirically on the target workload rather than inferred directly from node counts.

### 3. Does an optimal single-net shortest path produce a globally optimal multi-net or Steiner solution?

No. A* with a consistent Manhattan + VIA heuristic finds an exact shortest path for one net in a fixed occupancy/history cost context, but sequential net ordering and greedy terminal attachment change the resource context seen by subsequent nets and terminals. The repository's bounded exact references (`benchmarks/exact_oracle.py` and `benchmarks/steiner_oracle.py`) include explicit counterexamples demonstrating both order-induced multi-net suboptimality and greedy Steiner gaps.

### 4. How does physical capacity routing differ from legacy exclusive-cell routing?

Legacy routing enforces exclusive grid-cell ownership across distinct nets (capacity 1 per cell), whereas physical routing models undirected planar and VIA edges as independent resources with configurable default or per-edge capacities, preferred layer directions, non-preferred direction penalties, blocked edges, and hard/soft overflow accounting.

### 5. Why reject a low-cost route output?

A low aggregate wirelength or VIA count can hide overlapping nets or disconnected partial trees. Both the C++ validator and the independent Python validators rebuild ownership and graph connectivity directly from emitted paths or edges, marking any cross-net conflict or missing terminal as an unsuccessful route (exit code `2`) rather than a valid low-cost solution.

### 6. How did you handle failures and negative findings?

An earlier multi-net campaign uncovered a malformed generated layout and was immediately halted and archived as aborted forensic evidence rather than patched in place. After adding a C++ parser-verification gate and systemic fail-fast handling, a fresh 48-layout, 960-observation campaign completed cleanly. On the 36 certified feasible layouts, D0–D3 all reached 100% complete zero-overflow routing while D1/D2 added reroute work without improving quality—so the outcome is documented transparently as a bounded no-benefit negative result.

### 7. What is missing compared with industrial VLSI routing?

Real EDA routing requires continuous or track-based manufacturing geometry, wire width and spacing rules, via stacks and enclosures, timing-driven Slack/Elmore delay objectives, parasitic extraction, crosstalk, antenna rules, LEF/DEF parsing, and sign-off DRC/LVS verification. A validated route here satisfies this discrete grid model only.

## Key technical discussion topics

- Consistent A* heuristics (`|dx| + |dy| + 6|dz|`) and stale priority-queue entry handling
- Multi-source Dijkstra initialization vs. per-target probing
- Greedy Steiner-tree limitations vs. exact Dreyfus–Wagner dynamic programming
- Present and bounded historical congestion penalties and rollback-safe rerouting
- Independent validation, mutation testing, and parser fail-fast guarantees
- SHA-256 provenance, immutable attempt logs, and layout-clustered bootstrap inference
