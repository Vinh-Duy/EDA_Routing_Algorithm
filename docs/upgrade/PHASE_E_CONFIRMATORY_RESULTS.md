# Phase E Confirmatory Results

## Executive verdict

The frozen campaign executed and reconciled successfully under the exact owner-authorized fingerprint `7c5709055610849860d4c70f22ba2275b7b503163af6a0d3d711453767e94eb6`. Operational execution, authorization binding, independent validation, and schedule reconciliation pass. The E1 repeated-versus-multisource comparison is supported within this synthetic corpus. The E2 results are descriptive only and are a NO-GO for inter-net negotiated-congestion conclusions: every layout contains exactly one net.

The old aborted campaign is excluded from all confirmatory calculations. Its forensic status classifications and outputs remain preserved separately.

## Authorization, execution, and integrity

- Campaign fingerprint: `7c5709055610849860d4c70f22ba2275b7b503163af6a0d3d711453767e94eb6`.
- Dataset seed: `2026120507`; 60 fresh held-out layouts; 600 E1 and 1,200 E2 observations.
- Owner authorization: `build/phase-e-candidate-20261205/owner-authorization.json`. The supported `scored_authorization.py verify` command succeeded for the campaign manifest and this exact artifact.
- Actual execution window: `2026-12-05T09:19:11Z` to `2026-12-05T09:52:51Z`, totaling 2,020 seconds (33 minutes 40 seconds).
- Final ledger: 1,710 `COMPLETED_COMPLETE`, 90 `COMPLETED_INCOMPLETE`, zero pending/running. All 1,800 scheduled observations have exactly one attempt and one output.
- Independent semantic validation: 1,800 valid outputs, zero validator errors. The 90 incomplete outcomes are valid algorithm outcomes, not infrastructure errors.
- No timeout, process error, infrastructure error, interruption, missing output, or retry occurred. No active runner/router remained after completion; the campaign lock was reacquired.
- The candidate source and executable fingerprints matched the frozen manifest during final campaign verification. Fingerprints are recorded in `docs/upgrade/evidence/phase-e-candidate-20261205/execution-summary.json`.

The accepted runbook and verification commands are in [PHASE_E_SCORED_EXECUTION_RUNBOOK.md](./PHASE_E_SCORED_EXECUTION_RUNBOOK.md). The initial all-PENDING reconciliation is retained as historical authorization-time evidence; it is not the final ledger state.

## Corpus and design limitations

All 60 layouts contain one net. Forty-four layouts have three terminals and 16 have four. Grid size ranges from 20 to 126 vertices; there are 30 one-layer, 12 two-layer, and 18 three-layer layouts. This corpus can compare single-net search behavior, but it does not exercise competition between nets. The absence of observed overflow therefore cannot establish that D0-D3 solve negotiated congestion.

All corpus feasibility labels remain `UNKNOWN_FEASIBILITY`. The bounded exact oracle is restricted to tiny one-net cases. No result here proves mathematical infeasibility or global optimality, and the synthetic corpus does not support industrial-router comparability.

## E1 — Repeated versus multisource

Each selector has 300 observations: five repetitions on each of 60 layouts. Both variants completed 285/300 routes (95%) and had 15 valid incomplete outcomes, all terminating `unreachable`.

Across all scheduled observations, repeated search expanded 45,170 nodes (mean 150.57; median 119) and performed 1,755 searches (mean 5.85). Multisource expanded 28,235 nodes (mean 94.12; median 78) and performed 1,305 searches (mean 4.35). This is 16,935 fewer expanded nodes, about 37.5% fewer than repeated in this corpus.

Mean router runtime was 0.3272 ms for repeated (median 0.1440 ms, 95th percentile 0.6001 ms) and 0.1986 ms for multisource (median 0.1160 ms, 95th percentile 0.2936 ms). These absolute runtimes are very small, so the measured runtime difference should not be extrapolated to larger workloads.

Pairing by layout, with repeated runs averaged within each layout, the multisource-minus-repeated differences were:

- Expanded nodes: -56.45 per observation on average; 95% layout-bootstrap interval [-68.10, -45.65].
- Search count: -1.50; 95% interval [-1.72, -1.30].
- Runtime: -0.1287 ms; 95% interval [-0.2662, -0.0052].

Among the 285 layout/repetition pairs where both routes were complete, wirelength, VIA count, and weighted objective were identical for all pairs. Their common complete-route means were wirelength 8.579, VIA count 0.877, and weighted cost 13.842. The 15 pairs where both outcomes were incomplete are not included in complete-route quality equivalence.

## E2 — D0-D3 negotiated-congestion variants

Every variant completed 285/300 observations (95%) with zero overflow; each had 15 valid incomplete outcomes with one unrouted net. No output had nonzero total or maximum overflow. D0 incomplete runs terminated at `iteration_limit`; D1, D2, and D3 incomplete runs terminated at `oscillation`. These are preserved as unfavorable algorithm outcomes, not infrastructure failures.

All complete zero-overflow routes had the same observed quality under all four variants: mean wirelength 9.228, mean VIA count 1.053, and mean static objective 23.772 (285 routes per variant). Each variant had the same 285/300 completion rate; paired completion-rate differences versus D0 were zero. There is no observed quality or completion benefit to distinguish D1-D3 from D0 on this single-net corpus.

Across all 300 observations per variant, including valid incomplete outcomes:

- D0: 19,600 expanded nodes (mean 65.33), 605 searches (mean 2.017), mean runtime 0.2635 ms (median 0.1934 ms; p95 0.6807 ms); no reroute attempts.
- D1: 39,340 expanded nodes (mean 131.13), 1,225 searches (mean 4.083), mean runtime 0.7556 ms (median 0.4620 ms; p95 2.1880 ms); 315 reroute attempts, 285 successful and 30 failed.
- D2: 39,340 expanded nodes (mean 131.13), 1,225 searches (mean 4.083), mean runtime 0.8563 ms (median 0.5118 ms; p95 3.2584 ms); 315 reroute attempts, 285 successful and 30 failed.
- D3: 19,880 expanded nodes (mean 66.27), 635 searches (mean 2.117), mean runtime 0.4024 ms (median 0.2372 ms; p95 0.9030 ms); 30 reroute attempts, zero successful and 30 failed.

Layout-paired differences versus D0 in expanded nodes were +65.8 for D1 (95% interval [+54.67, +77.30]), +65.8 for D2 ([+55.05, +77.22]), and +0.93 for D3 ([0, +2.33]). Paired mean runtime differences were +0.492 ms for D1 ([+0.328, +0.693]), +0.593 ms for D2 ([+0.451, +0.757]), and +0.139 ms for D3 ([+0.063, +0.224]). The additional reroute work did not improve completion or complete-route quality here.

## Statistical and methodological interpretation

The primary analysis pairs observations by layout. Five repetitions are averaged within a layout before paired layout comparisons; repetitions are not treated as independent layouts. The reported intervals are descriptive 95% percentile bootstrap intervals using 10,000 resamples of layouts, seeded with `2026120507`. Comparisons are unadjusted for multiplicity. Per-observation runtime distributions, including valid incomplete outcomes, are retained in the machine-readable output; complete-route quality is reported conditionally on complete routes.

The E1 node/search reduction is the clearest positive result and is limited to this corpus and implementation. E2 is a negative/inconclusive result for the measured synthetic workloads: D1/D2 add search work and time without changing observed completion or complete-route quality; D3 also provides no observed benefit. Because there is one net per layout, even this result does not test actual inter-net negotiation. No broader scalability claim is supported beyond descriptive work and timing over the observed 20-126-vertex layouts.

## Historical forensic evidence (not part of this campaign)

The aborted campaign fingerprint `530ad38553d0988a9231e3d562f4d99068f45ca4703a23a7d8647eeeb15b4958` remains classified `ABORTED_VALIDATION_INTEGRATION_FAILURE`. Its 941 original attempts remain preserved with 939 `VALIDATION_ERROR`, two `INTERRUPTED`, and 859 `PENDING` entries. Offline revalidation classified 320 E1 outputs as structurally valid complete routes and 621 E2 outputs as valid complete zero-overflow routes; the two historically interrupted observations had available outputs and are included in those 621. These findings are forensic only and are not pooled with the fresh confirmatory results.

## Reproducible outputs and final acceptance

- Row-level observations, runtime distributions, validation outcomes, and terminations: `benchmarks/phase_e/candidate_20261205/analysis/observations.csv`.
- Layout-paired comparisons: `benchmarks/phase_e/candidate_20261205/analysis/layout-paired-comparisons.csv`.
- Primary metrics, intervals, and limitations: `benchmarks/phase_e/candidate_20261205/analysis/primary-analysis.json`.
- Figures: `e1-selector-summary.png`, `e2-complete-zero-overflow.png`, and `e3-grid-size-work.png` in the same analysis directory.
- Raw ledger and immutable attempt outputs: `benchmarks/phase_e/candidate_20261205/scored-ledger.json` and `benchmarks/phase_e/candidate_20261205/attempts/`.
- Execution metadata and source fingerprints: `docs/upgrade/evidence/phase-e-candidate-20261205/execution-summary.json`.

Final verdict: operational Phase E execution and reconciliation PASS; E1 is supported within explicit synthetic single-net limits; broad E2 negotiated-congestion acceptance is LIMITED/NO-GO. Phase F/G is not ready for broad congestion or industrial-router claims until a fresh multi-net confirmatory design and its acceptance criteria are independently reviewed.
