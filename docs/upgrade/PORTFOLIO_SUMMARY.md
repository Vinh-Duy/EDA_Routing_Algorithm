# Portfolio Summary

This repository is a reproducible, educational C++17 multilayer routing project. It provides A*, Dijkstra, BFS, rip-up/reroute behavior, route-tree validation, deterministic nearest-terminal selection, exact-reference checks, benchmark scripts, sanitizer coverage, and historical evidence preservation.

## Demonstrated engineering work

- Added differential coverage for legacy repeated and optimized multi-source nearest-terminal selection.
- Added 500 seeded randomized selector contexts.
- Preserved and reverified historical benchmark evidence separately from current-source measurements.
- Revalidated build, unit tests, sanitizers, CLI smoke, and evidence integrity.

## Honest limitations

- The project does not claim industrial routing quality or global optimality.
- No fresh measured speedup is claimed for the nearest-terminal optimization.
- Capacity-based physical routing, direction policies, overflow heatmaps, and negotiated congestion remain future design work.
