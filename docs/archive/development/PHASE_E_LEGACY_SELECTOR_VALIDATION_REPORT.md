# Phase E — Legacy Selector Validation Report

The legacy E1 runner uses `--terminal-order nearest` and either `--nearest-selector repeated` or `multisource`. Independent validation is provided by `benchmarks/validate_legacy_output.py`.

The validator supports ordered two-terminal paths and multi-terminal `tree_edges`, verifies boundaries, obstacles, legal moves, connectivity, cross-net conflicts, wirelength, VIA count, and legacy objective.

Physical validation is not applied to legacy observations.
