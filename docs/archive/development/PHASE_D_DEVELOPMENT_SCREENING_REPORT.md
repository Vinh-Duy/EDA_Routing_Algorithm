# Phase D — Development Screening Report

## Corpus

A bounded 3-fixture x 4-variant screening campaign was executed:

- horizontal feasible fixture;
- multilayer VIA fixture;
- blocked-edge infeasible fixture.

Raw evidence: `build/phase-d-screening/raw_runs.csv` and `build/phase-d-screening/raw/`. Post-repair reroute counts are now 1 for D1/D2 horizontal/VIA cases and 2 for the blocked D1-D3 reroute attempts; initial routing is excluded.

## Results

The horizontal and VIA fixtures completed successfully in all variants with zero overflow. The blocked fixture remained unrouted in all variants and terminated by D0 iteration limit or D1-D3 oscillation. No variant showed a quality improvement on these tiny fixtures; they are not a superiority claim.

## Metrics observed

| Fixture | D0 success | D1 success | D2 success | D3 success |
|---|---:|---:|---:|---:|
| horizontal | yes | yes | yes | yes |
| VIA | yes | yes | yes | yes |
| blocked | no | no | no | no |

This campaign is screening evidence only, not a scored Phase E benchmark.
