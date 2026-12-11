# EDA Routing Algorithm — Technical Report

## Abstract

This project implements a C++17 educational routing system on 2D and layered grid graphs. It includes unit and weighted shortest-path search, multi-terminal tree growth, capacity-aware physical resources, negotiated-congestion variants, independent route validation, and reproducible experiment infrastructure. The project is strongest as a correctness and experimental-engineering demonstration, not as an industrial physical-design implementation.

## Problem formulation

Given a layered grid with obstacles and a set of nets, connect each net's terminals while respecting routing resources and configuration costs. The legacy model gives each grid cell exclusive ownership across nets. The physical model counts demand on planar and VIA resources and applies capacities, direction costs, blocked resources, and optional congestion penalties.

## Architecture

The implementation separates layout parsing, search, route growth, congestion state, JSON serialization, and independent validation. See [architecture.md](./architecture.md) and [algorithms.md](./algorithms.md).

## Algorithms

BFS minimizes unit-edge distance. Dijkstra minimizes configured weighted distance. A* adds a consistent Manhattan/VIA heuristic. Multi-terminal growth is greedy and can be attached in input or nearest-terminal order. Multi-source nearest selection roots one Dijkstra traversal at every occupied tree vertex instead of rebuilding probes repeatedly. D0 is sequential physical routing; D1/D2 reroute with present/history congestion; D3 selectively reroutes conflicting or incomplete nets.

## Independent correctness

The Python validators independently reconstruct route edges and terminal connectivity, reject geometry outside the grid or on obstacles, enforce foreign-terminal constraints, aggregate resource demand, and verify metrics. Bounded exact references provide independent small-case evidence. Parser, runner, ledger, hash, process-control, and fail-fast tests protect campaign integrity.

## Single-net confirmed result

The completed 60-layout, 1,800-observation campaign had 600 E1 and 1,200 E2 observations. In E1, repeated selection expanded 45,170 nodes and 1,755 searches; multi-source expanded 28,235 nodes and 1,305 searches. These are approximately 37.49% fewer nodes and 25.64% fewer searches. Both completed 285/300 observations, and all paired complete outcomes had equal wirelength, VIA count, and weighted objective.

Mean measured router runtime was 0.3272 ms for repeated and 0.1986 ms for multi-source, a 39.30% lower mean in the tested synthetic, single-machine corpus. This result is limited to the synthetic one-machine corpus. Layout-level bootstrap differences were negative for nodes and searches.

The single-net D0-D3 result showed all variants completing 285/300 observations with zero overflow, identical complete-route quality, and no observed benefit. D1/D2 expanded additional work, D3 showed no quality benefit. Every E2 layout contained exactly one net, so it cannot establish inter-net congestion effectiveness.

## Multi-net confirmed result

The replacement 48-layout, 960-observation campaign completed with 780 `COMPLETED_COMPLETE` and 180 `COMPLETED_INCOMPLETE` observations. It covered 36 certified feasible, six certified infeasible, and six unknown-feasibility layouts with two to six nets.

D0-D3 each achieved 100% complete zero-overflow routing on the 36 feasible layouts. The layout-paired primary effects were zero for D1-D0, D2-D1, and D3-D2. D1/D2 approximately doubled node expansion and rerouted without improving feasibility or route quality. D3 matched D0 work on the feasible population. All all-layout empirical success rates were 81.25% for D0-D3.

This is a conservative negative/no-benefit result for this bounded corpus. It does not establish universal negotiated-congestion superiority or failure.

## Statistical interpretation

The layout is the independent sample. Five repetitions are aggregated within layout before paired comparisons. The primary bootstrap intervals resample layouts with 10,000 percentile replicates and are descriptive and unadjusted for multiplicity.

## Threats and limitations

The grids are small and synthetic. There is no manufacturing spacing, wirewidth, timing, signal integrity, parasitic, or detailed physical-design rule model. Feasible witnesses and structural infeasibility controls cover only specified populations. Unknown-feasibility layouts are excluded from the primary feasible denominator. Runtime varies with hardware and process load. Exact and heuristic methods are not interchangeable in scope.

## Reproducibility

Preserved ledgers, attempt outputs, validator records, campaign manifests, authorization fingerprints, and machine-readable analyses remain in the repository. Historical campaigns must not be rerouted or pooled. Exact verification commands are listed in [reproduction.md](./reproduction.md).

## Conclusion

The project demonstrates implementation, independent validation, and experimental methodology across legacy and physical routing models. The measured multi-source selector result is positive within its synthetic scope. The negotiated-congestion result is inconclusive for quality improvement and negative for observed benefit in the completed multi-net corpus. This supports continued engineering release work, not unsupported industrial-router claims.
