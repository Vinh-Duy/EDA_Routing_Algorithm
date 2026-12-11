# Phase C — Acceptance Report

## Acceptance matrix

| Requirement | Classification | Evidence |
|---|---|---|
| Mathematical specification | PASS | `PHASE_C_PHYSICAL_ROUTING_SPEC.md` |
| Production opt-in CLI | PASS | `--physical-routing`, `--physical-config`, Dijkstra-only |
| Legacy compatibility | PASS | legacy suite and CLI smoke passed |
| Independent validator | PASS | `benchmarks/validate_physical.py` passed fixtures and mutant |
| Independent exact oracle | PASS (bounded) | horizontal, VIA, and blocked-edge fixtures |
| Hard/soft capacity accounting | PASS for unit tests/fixtures | known and adversarial tests |
| A*/Dijkstra/BFS separation | PASS | physical mode requires Dijkstra; BFS/A* not used as weighted capacities |
| Randomized property testing | BLOCKED | not yet implemented at scale |
| Public routing benchmark adapter | NOT RUN | out of current scope |
| Sanitizer gate | PASS | 29 C++ groups under ASan/UBSan |
| Historical evidence preservation | PASS | verifier unchanged |

## Overall verdict

**PASS for the implemented bounded Phase C abstraction**, with explicit limitations. This is not an overall industrial-routing pass.

Phase C is not complete as a general global-routing engine. Randomized high-scale property testing, a JSON configuration parser, multi-net exact routing, public benchmark adaptation, and broad corpus validation remain outstanding.
