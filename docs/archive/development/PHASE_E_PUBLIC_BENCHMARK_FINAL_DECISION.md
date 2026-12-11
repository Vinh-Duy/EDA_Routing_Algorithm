# Phase E — Public Benchmark Final Decision

## Decision: C — Public dataset excluded

The project model does not faithfully match a native ISPD-style or industrial routing benchmark. It uses a simplified capacity-based grid, no detailed pin geometry, no foundry pitch/DRC, no timing, and no native published metric semantics. An adapter would require transformations that could misrepresent capacity, demand, layer constraints, and VIA accounting.

## Evidence

No public dataset is redistributed or downloaded in this campaign. The synthetic corpus is the authoritative confirmatory dataset for the accepted project abstraction.

## Synthetic substitute

The frozen corpus contains 60 layouts across certified tiny, sparse, dense, multilayer, and control strata. The labels are provenance-backed and no held-out routing run was used for tuning.
