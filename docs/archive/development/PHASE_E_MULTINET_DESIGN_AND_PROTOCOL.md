# Phase E — Targeted Multi-Net Design and Protocol

## Scope and frozen population

This supplementary study is the only Phase E follow-on intended to test inter-net congestion. It does not reopen E1 or rerun, tune, or replace D0-D3. The new population contains **48 unique layouts** and **960 observations**:

| Stratum | Layouts | Observations | Scientific role |
|---|---:|---:|---|
| Low-contention feasible controls | 12 | 240 | Feasible witness plus weak contention |
| Feasible competing-net alternatives | 12 | 240 | Feasible alternatives and shared candidate resources |
| Feasible high-contention cases | 12 | 240 | Restricted alternatives and shared bottlenecks |
| Certified infeasible controls | 6 | 120 | Independent reachability/cut boundary |
| Unknown-feasibility stress | 6 | 120 | Descriptive stress, excluded from feasibility-denominator primary analysis |

Each layout is matched against D0, D1, D2, and D3, five repetitions, as **4 variants × 5 repetitions × 48 layouts = 960** observations.

## Root cause of the completed campaign limitation

The completed generator's `generate_layout()` created one source and one target (`S{index}` and `T{index}`) plus only unrelated point labels and never emitted more than one valid source/target pair. Its manifest and campaign-level preflight did not contain an independent dataset invariant requiring at least two distinct net IDs. Therefore the corpus could pass shape, pin, and campaign checks while omitting the phenomenon the D2/D3 protocol was meant to test. No downstream net-count assertion was present in the manifest, verifier, validator, or preflight acceptance criteria. The candidate generator repeated the defect. The independent layout check confirms all completed held-out layouts have exactly one net.

D1/D2 rerouting in complete, zero-overflow cases is consistent with the accepted implementation: D1 and D2 reroute through the negotiation loop and may perform one full reroute pass before testing the new state for `success`; D3 stops at `zero_overflow` when no conflict remains and therefore does not reroute complete routes. This is not automatically a correctness defect; D3 is the selective mechanism and D1/D2 are defined as iteration-based negotiation variants.

## Contention definition

Contiguity and net count are not assumed to imply contention. Frozen manifest fields include:

- number and IDs of nets;
- terminal count per net;
- grid dimensions and layer count;
- obstacle count;
- default and edge capacities;
- VIA, planar, and nonpreferred costs;
- preferred direction;
- pairwise Jaccard overlap of independently computed shortest-path resource sets;
- resources appearing in shortest-path resource sets for at least two nets;
- vertical-cut mandatory demand and aggregate cut capacity when a one-layer cut applies.

Layouts are included only if they contain at least two complete net IDs and pass the independent duplicate-layout hash policy. A layout is not labelled high contention solely by a generator stratum name; it must have retained the associated manifest indicators.

## Feasibility boundaries

Feasible strata require a constructive witness. The witness routes distinct nets and is independently validated for terminal connectivity, foreign-terminal avoidance, resource legality, and aggregate capacity with zero overflow. Witnesses are kept outside evaluated router outputs and were generated before scored execution.

Infeasible controls use a complete barrier/cut certificate: Net1 has no graph-theoretic path between source and target in the actual physical grid. This proves infeasibility independent of router behavior.

Unknown layouts retain `UNKNOWN_FEASIBILITY`; no exact claim is made for them.

## Endpoints

Primary endpoint: independently validated complete zero-overflow routing rate on the 36 certified-feasible layouts.

Secondary endpoints: all-layout empirical complete/zero-overflow rate; total and maximum overflow; unrouted nets; wirelength; VIA count; static objective; reroute attempts and successes; nodes, edges, searches, iterations, runtime, and termination reason.

Primary contrasts: D1 versus D0, D2 versus D1, and D3 versus D2. The layout is the independent unit. Five repetitions are repetition measurements within a layout, not independent layouts. Intervals are layout-bootstrap intervals and remain descriptive until multiplicity or prespecified confidence rules are specified. Certified infeasible and unknown-feasibility layouts are analyzed separately.

Runtime and effort are reported separately; equal iterations are not equal computational work.

## Freeze controls

Before held-out execution: manifest, schedule, ledger, layout/config/witness hashes, seeds, strata, endpoints, and D0-D3 coefficients are frozen. Held-out layouts receive no production execution in this session. The campaign is all-PENDING, zero-attempt, and has no live authorization. Scored execution requires a fresh authorization for this campaign fingerprint.
