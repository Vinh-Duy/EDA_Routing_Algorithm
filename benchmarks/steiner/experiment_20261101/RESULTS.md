# Paired single-net terminal-ordering experiment

Each pair uses identical layout bytes, terminal coordinates, obstacles, planar/VIA weights, A* search, numeric net scheduling, and one routing pass. Only the terminal attachment strategy changes. The input-order strategy is the existing default; nearest is opt-in. The exact reference is the single-net Dreyfus-Wagner oracle. No multi-net optimality claim is made.

Commit `a319f25b29dd00b9bb51f00696b23a9c4fea6bfa`; machine `x86_64`; compiler `Apple clang version 14.0.3 (clang-1403.0.22.14.1)
Target: x86_64-apple-darwin22.6.0
Thread model: posix
InstalledDir: /Library/Developer/CommandLineTools/usr/bin`; build flags `-std=c++17 -O2 -Wall -Wextra -Wpedantic`.
Measured repetitions per strategy/case: 3; one warm-up retained but excluded. Runtime is router-reported milliseconds; process wall time is separately retained.
All layouts are fixed, hand-designed fixtures (no random seed). Raw route JSONs, per-invocation metrics, SHA-256 hashes, and exact oracle witnesses are retained beside this report.

| Case | Oracle | Optimum | Input success/cost/gap | Nearest success/cost/gap | Input wire/VIA/edges/branches | Nearest wire/VIA/edges/branches | Input searches/nodes/median ms | Nearest searches/nodes/median ms | Termination (input / nearest) |
|---|---|---:|---|---|---|---|---|---|---|
| branch_sharing_saves_cost | optimal | 4 | 1.0/4/0 | 1.0/4/0 | 4/0/4/1 | 4/0/4/1 | 2/6/0.034386 | 5/27/0.036295 | success / success |
| disconnected | infeasible | — | 0.0/—/— | 0.0/—/— | —/—/—/— | —/—/—/— | —/—/0.019564 | —/—/0.026476 | unreachable / unreachable |
| obstacle_branch | optimal | 7 | 1.0/7/0 | 1.0/7/0 | 7/0/7/1 | 7/0/7/1 | 2/11/0.042822 | 5/34/0.054819 | success / success |
| planar_branching | optimal | 4 | 1.0/4/0 | 1.0/4/0 | 4/0/4/1 | 4/0/4/1 | 4/8/0.043927 | 14/63/0.056842 | success / success |
| required_via | optimal | 6 | 1.0/6/0 | 1.0/6/0 | 0/1/1/0 | 0/1/1/0 | 1/2/0.028984 | 2/4/0.031706 | success / success |
| via_beats_planar_detour | optimal | 18 | 1.0/18/0 | 1.0/18/0 | 6/2/8/0 | 6/2/8/0 | 1/24/0.047466 | 2/92/0.068605 | success / success |

Paired feasible cost differences (nearest minus input): [0, 0, 0, 0, 0].
Recorded invocation count: 48; measured rows exclude 12 warm-ups.
A zero-cost optimum uses a null relative gap; infeasible and failed-router cases do not receive a physical-cost gap. Repeated timings are repeated measurements of these layouts, not additional independent instances.

See `raw_runs.csv`, `paired_results.csv`, `metadata.json`, and `raw/` for the complete record.
