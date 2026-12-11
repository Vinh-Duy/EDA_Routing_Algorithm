# Phase B — Reproducible Performance Report

## Protocol

The paired benchmark used all six layouts in `benchmarks/steiner/layouts/`:

- `branch_sharing_saves_cost`
- `disconnected`
- `obstacle_branch`
- `planar_branching`
- `required_via`
- `via_beats_planar_detour`

Configuration: A*, `--terminal-order nearest`, one routing pass, repeated or multi-source selector, one warm-up run, five measured repetitions. Wall clock was measured around the complete CLI process. Internal routing work came from the existing JSON metrics.

Raw evidence: `build/phase-b/raw_runs.csv` and `build/phase-b/raw/`.

Reproduction:

```sh
make
python3 benchmarks/run_phase_b.py
```

## Layout-level quality equivalence

All six layout pairs had identical success and route shape under this protocol. The disconnected control remained unsuccessful in both strategies. The five successful layouts were successful in both strategies.

Across the 30 measured runs per strategy, 25 runs were successful and 5 came from the disconnected layout repetitions. No unfavorable quality change was observed.

## Aggregate measurements

| Metric | Repeated | Multi-source | Difference |
|---|---:|---:|---:|
| Mean wall process time (ms) | 12.004 | 11.928 | -0.076 ms |
| Mean JSON internal routing time (ms) | 0.096 | 0.074 | -0.022 ms |
| Mean total nodes expanded | 36.833 | 30.167 | -6.667 |
| Mean selector settled vertices | 28.333 | 21.667 | -6.667 |
| Mean selector edge examinations | 78.333 | 58.167 | -20.167 |
| Mean selector heap pushes | 36.000 | 24.000 | -12.000 |
| Mean selector heap pops | 29.000 | 22.333 | -6.667 |
| Mean route-search nodes | 8.500 | 8.500 | 0 |
| Mean weighted physical cost | 6.500 | 6.500 | 0 |

## Interpretation

The multi-source selector reduced measured selector work and internal routing time in this corpus. The process-wall-clock difference was only 0.076 ms and is not strong runtime evidence by itself. It should not be described as a general speedup.

No runtime, memory, or peak-memory claim is made beyond the retained process/in-process measurements. Route-search nodes were identical because routing reconstruction remains a separate search. Reduced selector work does not change route reconstruction work.

## Limitations

This is a fixed regression corpus, not the separate final confirmatory corpus required by the project. It also contains only 6 layouts and 5 repetitions. Layout-level paired summaries must not treat repetitions as independent layout samples. The raw CLI JSON and process timings remain available for independent inspection.
