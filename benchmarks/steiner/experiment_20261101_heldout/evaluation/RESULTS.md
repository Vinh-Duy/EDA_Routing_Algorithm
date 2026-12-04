# Held-out single-net terminal-ordering evaluation

> Superseded pilot. The generator coupled each terminal-spatial class one-to-one
> with an obstacle mode. This confounding was detected before final interpretation.
> Use `experiment_20261101_heldout_final/evaluation/RESULTS.md` for the
> orthogonally balanced held-out results; pilot measurements are retained for
> provenance, and this report is marked accordingly.

This frozen evaluation compares only input-order and nearest-next-terminal.
Both use the same A* binary, complete single-net input, numeric net order,
one pass, and planar/VIA costs 1/6. The development split is not scored.

Commit `a319f25b29dd00b9bb51f00696b23a9c4fea6bfa`; machine `x86_64`; compiler `Apple clang version 14.0.3 (clang-1403.0.22.14.1)
Target: x86_64-apple-darwin22.6.0
Thread model: posix
InstalledDir: /Library/Developer/CommandLineTools/usr/bin`.
Seed manifest SHA-256: `3878acdfdd5e83f237d0f8ed14454d6a33148d8f598df6ed553c452ef00b7652`.
Generator config SHA-256: `4a17904413305972f909e673d016ec3cdcc247638bbec9b18215d651589a026d`.
Measured repetitions per strategy and layout: 11; warmups per strategy and layout: 1.

## Overall results

- Oracle-feasible held-out instances: 60.
- Negative controls proven infeasible by the oracle: 12.
- Success counts: input 60/60; nearest 60/60.
- Mean relative gap among successful routes (denominators are explicit): input 0.07629249038049124; nearest 0.0346851302960275.
- Median relative gap among successful routes: input 0.04786036036036036; nearest 0.0.
- Paired gap differences (both routed): {'definition': 'nearest relative gap minus input relative gap; both strategies must succeed', 'n_instances': 60, 'mean': -0.04160736008446374, 'median': 0.0, 'bootstrap_95_percentile_ci_for_mean': [-0.06802123874271608, -0.01821270973418376], 'nearest_wins': 24, 'ties': 32, 'input_wins': 4, 'exact_two_sided_sign_test_p': 0.00017999112606048584, 'one_sided_only_success_nearest': 0, 'one_sided_only_success_input': 0, 'both_failed': 0}.
- Negative controls: {'count': 12, 'input_successes': 0, 'nearest_successes': 0, 'both_reported_unreachable': 12}.

Across successful feasible cases, input vs. nearest means (medians) were: physical cost 27.68 (29) vs. 26.78 (28), wirelength 21.78 (21) vs. 21.48 (21), and VIA count 0.98 (1) vs. 0.88 (1). Mean search counts were 3.32 vs. 12.00 and mean expanded nodes were 85.85 vs. 1,077. Nearest expanded more nodes on all 60 feasible instances (13–4,725 additional nodes) and used 3–17 additional searches per instance.

A relative gap is `(router physical cost - oracle optimum) / oracle optimum`.
Zero-optimum cases have a null relative gap; they are retained and reported
separately. Failed routes have no physical cost or gap. A one-sided success
or a double failure is counted separately and not silently omitted.

The paired bootstrap interval excludes zero and the sign test uses 28 non-tied
layout-level pairs. These tests address the predeclared primary gap comparison
within this generated corpus; the corpus is synthetic, intentionally stratified,
and is not a sample of production designs. The consistently higher nearest
search effort is a real trade-off in these runs, not a physical-cost metric.

## Stratified results

The following strata use layout-level observations. Means of gaps use
successful routes only, with success counts shown in each row; paired gap
deltas require both strategies to succeed.

| Stratum | Group | Instances | Feasible/infeasible | Input success | Nearest success | Input mean gap | Nearest mean gap | Paired n | Nearest wins | Ties | Input wins | Mean nodes input/nearest |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| terminal_count | 3 | 18 | 15/3 | 15 | 15 | 0.03776683087027914 | 0.013756613756613755 | 15 | 2 | 13 | 0 | 77.86666666666666 / 553.3333333333334 |
| terminal_count | 4 | 18 | 15/3 | 15 | 15 | 0.0830954110721663 | 0.03321911063846548 | 15 | 8 | 6 | 1 | 92.13333333333334 / 739.8 |
| terminal_count | 5 | 18 | 15/3 | 15 | 15 | 0.09305385367213324 | 0.04799425874694692 | 15 | 6 | 7 | 2 | 73.53333333333333 / 1171.2666666666667 |
| terminal_count | 6 | 18 | 15/3 | 15 | 15 | 0.0912538659073863 | 0.04377053804208387 | 15 | 8 | 6 | 1 | 99.86666666666666 / 1843.6 |
| layers | 1 | 24 | 20/4 | 20 | 20 | 0.06883995177148917 | 0.018778603355216257 | 20 | 9 | 11 | 0 | 103.15 / 947.55 |
| layers | 2 | 24 | 20/4 | 20 | 20 | 0.07555664853719882 | 0.030094387957291184 | 20 | 6 | 13 | 1 | 86.4 / 1040.9 |
| layers | 3 | 24 | 20/4 | 20 | 20 | 0.08448087083278573 | 0.055182399575575074 | 20 | 9 | 8 | 3 | 68 / 1242.55 |
| obstacle_mode | chokepoint | 12 | 12/0 | 12 | 12 | 0.09621134551754616 | 0.0635877463834453 | 12 | 6 | 4 | 2 | 87.33333333333333 / 1155.75 |
| obstacle_mode | corridor | 12 | 12/0 | 12 | 12 | 0.05940104873338182 | 0.04618697287958353 | 12 | 4 | 6 | 2 | 90.75 / 1218 |
| obstacle_mode | medium | 12 | 12/0 | 12 | 12 | 0.047964324618736384 | 0.0 | 12 | 5 | 7 | 0 | 113.33333333333333 / 993.5 |
| obstacle_mode | negative_control | 12 | 0/12 | 0 | 0 | None | None | 0 | 0 | 0 | 0 | None / None |
| obstacle_mode | none | 12 | 12/0 | 12 | 12 | 0.07291666666666667 | 0.0 | 12 | 3 | 9 | 0 | 8 / 221.75 |
| obstacle_mode | sparse | 12 | 12/0 | 12 | 12 | 0.1049690663661252 | 0.06365093221710869 | 12 | 6 | 6 | 0 | 129.83333333333334 / 1796 |
| obstacle_density_band | high_gt_20pct | 1 | 1/0 | 1 | 1 | 0.041666666666666664 | 0.0 | 1 | 1 | 0 | 0 | 86 / 832 |
| obstacle_density_band | low_lt_10pct | 34 | 25/9 | 25 | 25 | 0.08425809456388866 | 0.04908583081004863 | 25 | 12 | 11 | 2 | 118.68 / 1587.28 |
| obstacle_density_band | moderate_10_to_20pct | 25 | 22/3 | 22 | 22 | 0.07065592691207233 | 0.03881645670501976 | 22 | 8 | 12 | 2 | 91 / 974.7727272727273 |
| obstacle_density_band | none | 12 | 12/0 | 12 | 12 | 0.07291666666666667 | 0.0 | 12 | 3 | 9 | 0 | 8 / 221.75 |
| terminal_distribution | asymmetric | 14 | 12/2 | 12 | 12 | 0.047964324618736384 | 0.0 | 12 | 5 | 7 | 0 | 113.33333333333333 / 993.5 |
| terminal_distribution | barrier_sides | 14 | 12/2 | 12 | 12 | 0.09621134551754616 | 0.0635877463834453 | 12 | 6 | 4 | 2 | 87.33333333333333 / 1155.75 |
| terminal_distribution | branch_heavy | 14 | 12/2 | 12 | 12 | 0.05940104873338182 | 0.04618697287958353 | 12 | 4 | 6 | 2 | 90.75 / 1218 |
| terminal_distribution | compact | 15 | 12/3 | 12 | 12 | 0.07291666666666667 | 0.0 | 12 | 3 | 9 | 0 | 8 / 221.75 |
| terminal_distribution | widely_separated | 15 | 12/3 | 12 | 12 | 0.1049690663661252 | 0.06365093221710869 | 12 | 6 | 6 | 0 | 129.83333333333334 / 1796 |
| oracle_feasibility | oracle_feasible | 60 | 60/0 | 60 | 60 | 0.07629249038049124 | 0.0346851302960275 | 60 | 24 | 32 | 4 | 85.85 / 1077 |
| oracle_feasibility | oracle_infeasible | 12 | 0/12 | 0 | 0 | None | None | 0 | 0 | 0 | 0 | None / None |

## Runtime and effort

Runtime summary: {'measured_invocations': 1584, 'runtime_value_unique_count': 1580, 'runtime_value_count': 1584, 'runtime_min_ms': 0.024929, 'runtime_median_ms': 0.15724349999999998, 'within_instance_repeat_mad_median_ms': 0.007709999999999995, 'paired_instance_median_delta_nearest_minus_input_ms': {'n_instances': 72, 'mean': 0.26300731944444444, 'median': 0.1813535, 'bootstrap_95_percentile_ci_for_mean': [0.20625125, 0.3309150833333333]}, 'interpretation': 'router-reported times are microsecond-scale; treat differences as descriptive unless repeat spread is small relative to the effect'}. Repetitions are summarized within
each layout; the layout is the unit in paired comparisons. Router-internal
times are short, so runtime claims are descriptive and must be interpreted
against the reported repeat spread, not as evidence of a general speedup.

Search count and expanded nodes include nearest distance probes as well as
the selected production routes. Physical cost is separately validated.

## Per-instance paired results

| Case | k | Layers | Rows×cols | Obstacle mode/density | Distribution | Oracle/status | Optimum | Input success / cost / gap | Nearest success / cost / gap | Paired gap delta | Outcome | Searches input/nearest | Nodes input/nearest | Runtime median ms input/nearest |
|---|---:|---:|---:|---|---|---|---:|---|---|---:|---|---:|---:|---:|
| feasible_000_k3_l1_none_compact_seed202611010000 | 3 | 1 | 12×14 | none/none | compact | optimal | 2 | True / 2 / 0.0 | True / 2 / 0.0 | 0.0 | both_succeeded | 2/5 | 4/17 | 0.03543/0.035546 |
| feasible_001_k3_l1_sparse_widely_separated_seed202611011000 | 3 | 1 | 13×17 | sparse/low_lt_10pct | widely_separated | optimal | 28 | True / 28 / 0.0 | True / 28 / 0.0 | 0.0 | both_succeeded | 2/5 | 119/642 | 0.098844/0.209222 |
| feasible_002_k3_l1_medium_asymmetric_seed202611012000 | 3 | 1 | 13×17 | medium/moderate_10_to_20pct | asymmetric | optimal | 25 | True / 25 / 0.0 | True / 25 / 0.0 | 0.0 | both_succeeded | 2/5 | 130/548 | 0.098776/0.193393 |
| feasible_003_k3_l1_corridor_branch_heavy_seed202611013000 | 3 | 1 | 16×16 | corridor/low_lt_10pct | branch_heavy | optimal | 31 | True / 31 / 0.0 | True / 31 / 0.0 | 0.0 | both_succeeded | 2/5 | 151/708 | 0.104871/0.219307 |
| feasible_004_k3_l1_chokepoint_barrier_sides_seed202611014000 | 3 | 1 | 12×14 | chokepoint/low_lt_10pct | barrier_sides | optimal | 21 | True / 21 / 0.0 | True / 21 / 0.0 | 0.0 | both_succeeded | 2/5 | 45/319 | 0.073608/0.138159 |
| feasible_005_k3_l2_none_compact_seed202611015000 | 3 | 2 | 16×16 | none/none | compact | optimal | 7 | True / 7 / 0.0 | True / 7 / 0.0 | 0.0 | both_succeeded | 2/5 | 4/142 | 0.050813/0.097738 |
| feasible_006_k3_l2_sparse_widely_separated_seed202611016000 | 3 | 2 | 16×16 | sparse/low_lt_10pct | widely_separated | optimal | 37 | True / 37 / 0.0 | True / 37 / 0.0 | 0.0 | both_succeeded | 2/5 | 168/1382 | 0.130818/0.455238 |
| feasible_007_k3_l2_medium_asymmetric_seed202611017000 | 3 | 2 | 10×12 | medium/moderate_10_to_20pct | asymmetric | optimal | 22 | True / 22 / 0.0 | True / 22 / 0.0 | 0.0 | both_succeeded | 2/5 | 49/556 | 0.079342/0.221874 |
| feasible_008_k3_l2_corridor_branch_heavy_seed202611018000 | 3 | 2 | 10×12 | corridor/low_lt_10pct | branch_heavy | optimal | 21 | True / 21 / 0.0 | True / 21 / 0.0 | 0.0 | both_succeeded | 2/5 | 86/531 | 0.087835/0.207912 |
| feasible_009_k3_l2_chokepoint_barrier_sides_seed202611019000 | 3 | 2 | 7×9 | chokepoint/moderate_10_to_20pct | barrier_sides | optimal | 21 | True / 23 / 0.09523809523809523 | True / 23 / 0.09523809523809523 | 0.0 | both_succeeded | 2/5 | 55/298 | 0.074607/0.14169 |
| feasible_010_k3_l3_none_compact_seed202611020000 | 3 | 3 | 9×10 | none/none | compact | optimal | 7 | True / 7 / 0.0 | True / 7 / 0.0 | 0.0 | both_succeeded | 1/5 | 4/150 | 0.035166/0.100306 |
| feasible_011_k3_l3_sparse_widely_separated_seed202611021000 | 3 | 3 | 9×10 | sparse/low_lt_10pct | widely_separated | optimal | 27 | True / 30 / 0.1111111111111111 | True / 30 / 0.1111111111111111 | 0.0 | both_succeeded | 2/5 | 59/710 | 0.078328/0.248755 |
| feasible_012_k3_l3_medium_asymmetric_seed202611022000 | 3 | 3 | 9×10 | medium/moderate_10_to_20pct | asymmetric | optimal | 26 | True / 26 / 0.0 | True / 26 / 0.0 | 0.0 | both_succeeded | 2/5 | 134/571 | 0.092213/0.214293 |
| feasible_013_k3_l3_corridor_branch_heavy_seed202611023000 | 3 | 3 | 9×10 | corridor/low_lt_10pct | branch_heavy | optimal | 18 | True / 22 / 0.2222222222222222 | True / 18 / 0.0 | -0.2222222222222222 | both_succeeded | 2/5 | 64/472 | 0.089401/0.199692 |
| feasible_014_k3_l3_chokepoint_barrier_sides_seed202611024000 | 3 | 3 | 12×14 | chokepoint/low_lt_10pct | barrier_sides | optimal | 29 | True / 33 / 0.13793103448275862 | True / 29 / 0.0 | -0.13793103448275862 | both_succeeded | 2/5 | 96/1254 | 0.1003/0.401896 |
| feasible_015_k4_l1_none_compact_seed202611025000 | 4 | 1 | 16×16 | none/none | compact | optimal | 3 | True / 3 / 0.0 | True / 3 / 0.0 | 0.0 | both_succeeded | 3/9 | 6/56 | 0.045668/0.079632 |
| feasible_016_k4_l1_sparse_widely_separated_seed202611026000 | 4 | 1 | 13×17 | sparse/low_lt_10pct | widely_separated | optimal | 39 | True / 42 / 0.07692307692307693 | True / 41 / 0.05128205128205128 | -0.025641025641025647 | both_succeeded | 3/9 | 122/1126 | 0.129945/0.341285 |
| feasible_017_k4_l1_medium_asymmetric_seed202611027000 | 4 | 1 | 12×14 | medium/moderate_10_to_20pct | asymmetric | optimal | 19 | True / 19 / 0.0 | True / 19 / 0.0 | 0.0 | both_succeeded | 3/9 | 64/400 | 0.080484/0.157209 |
| feasible_018_k4_l1_corridor_branch_heavy_seed202611028000 | 4 | 1 | 12×14 | corridor/low_lt_10pct | branch_heavy | optimal | 31 | True / 36 / 0.16129032258064516 | True / 35 / 0.12903225806451613 | -0.03225806451612903 | both_succeeded | 3/9 | 151/865 | 0.117269/0.268007 |
| feasible_019_k4_l1_chokepoint_barrier_sides_seed202611029000 | 4 | 1 | 12×14 | chokepoint/low_lt_10pct | barrier_sides | optimal | 33 | True / 35 / 0.06060606060606061 | True / 33 / 0.0 | -0.06060606060606061 | both_succeeded | 3/9 | 142/928 | 0.11548/0.28909 |
| feasible_020_k4_l2_none_compact_seed202611030000 | 4 | 2 | 11×18 | none/none | compact | optimal | 8 | True / 10 / 0.25 | True / 8 / 0.0 | -0.25 | both_succeeded | 3/9 | 11/268 | 0.064235/0.150521 |
| feasible_021_k4_l2_sparse_widely_separated_seed202611031000 | 4 | 2 | 11×18 | sparse/low_lt_10pct | widely_separated | optimal | 41 | True / 41 / 0.0 | True / 41 / 0.0 | 0.0 | both_succeeded | 3/9 | 161/1687 | 0.14872/0.573571 |
| feasible_022_k4_l2_medium_asymmetric_seed202611032000 | 4 | 2 | 16×16 | medium/moderate_10_to_20pct | asymmetric | optimal | 34 | True / 42 / 0.23529411764705882 | True / 34 / 0.0 | -0.23529411764705882 | both_succeeded | 3/9 | 303/1486 | 0.176399/0.479635 |
| feasible_023_k4_l2_corridor_branch_heavy_seed202611033000 | 4 | 2 | 10×12 | corridor/low_lt_10pct | branch_heavy | optimal | 26 | True / 26 / 0.0 | True / 26 / 0.0 | 0.0 | both_succeeded | 3/9 | 83/872 | 0.107895/0.314208 |
| feasible_024_k4_l2_chokepoint_barrier_sides_seed202611034000 | 4 | 2 | 7×9 | chokepoint/moderate_10_to_20pct | barrier_sides | optimal | 31 | True / 32 / 0.03225806451612903 | True / 32 / 0.03225806451612903 | 0.0 | both_succeeded | 3/9 | 55/607 | 0.094649/0.258004 |
| feasible_025_k4_l3_none_compact_seed202611035000 | 4 | 3 | 9×10 | none/none | compact | optimal | 8 | True / 9 / 0.125 | True / 8 / 0.0 | -0.125 | both_succeeded | 2/9 | 8/243 | 0.047422/0.133947 |
| feasible_026_k4_l3_sparse_widely_separated_seed202611036000 | 4 | 3 | 6×8 | sparse/low_lt_10pct | widely_separated | optimal | 28 | True / 31 / 0.10714285714285714 | True / 29 / 0.03571428571428571 | -0.07142857142857142 | both_succeeded | 3/9 | 95/661 | 0.104205/0.33985 |
| feasible_027_k4_l3_medium_asymmetric_seed202611037000 | 4 | 3 | 9×10 | medium/high_gt_20pct | asymmetric | optimal | 24 | True / 25 / 0.041666666666666664 | True / 24 / 0.0 | -0.041666666666666664 | both_succeeded | 3/9 | 86/832 | 0.092419/0.337267 |
| feasible_028_k4_l3_corridor_branch_heavy_seed202611038000 | 4 | 3 | 6×8 | corridor/moderate_10_to_20pct | branch_heavy | optimal | 16 | True / 16 / 0.0 | True / 16 / 0.0 | 0.0 | both_succeeded | 3/9 | 33/283 | 0.081454/0.183348 |
| feasible_029_k4_l3_chokepoint_barrier_sides_seed202611039000 | 4 | 3 | 6×8 | chokepoint/moderate_10_to_20pct | barrier_sides | optimal | 32 | True / 37 / 0.15625 | True / 40 / 0.25 | 0.09375 | both_succeeded | 3/9 | 62/783 | 0.108748/0.354619 |
| feasible_030_k5_l1_none_compact_seed202611040000 | 5 | 1 | 12×14 | none/none | compact | optimal | 4 | True / 6 / 0.5 | True / 4 / 0.0 | -0.5 | both_succeeded | 4/14 | 15/95 | 0.063789/0.114854 |
| feasible_031_k5_l1_sparse_widely_separated_seed202611041000 | 5 | 1 | 16×16 | sparse/low_lt_10pct | widely_separated | optimal | 37 | True / 39 / 0.05405405405405406 | True / 39 / 0.05405405405405406 | 0.0 | both_succeeded | 4/14 | 106/1751 | 0.140277/0.566257 |
| feasible_032_k5_l1_medium_asymmetric_seed202611042000 | 5 | 1 | 16×16 | medium/moderate_10_to_20pct | asymmetric | optimal | 31 | True / 31 / 0.0 | True / 31 / 0.0 | 0.0 | both_succeeded | 3/14 | 150/1031 | 0.121174/0.329117 |
| feasible_033_k5_l1_corridor_branch_heavy_seed202611043000 | 5 | 1 | 9×11 | corridor/low_lt_10pct | branch_heavy | optimal | 24 | True / 24 / 0.0 | True / 24 / 0.0 | 0.0 | both_succeeded | 4/14 | 82/671 | 0.101923/0.257873 |
| feasible_034_k5_l1_chokepoint_barrier_sides_seed202611044000 | 5 | 1 | 9×11 | chokepoint/moderate_10_to_20pct | barrier_sides | optimal | 27 | True / 29 / 0.07407407407407407 | True / 28 / 0.037037037037037035 | -0.037037037037037035 | both_succeeded | 4/14 | 83/808 | 0.11653/0.305627 |
| feasible_035_k5_l2_none_compact_seed202611045000 | 5 | 2 | 16×16 | none/none | compact | optimal | 9 | True / 9 / 0.0 | True / 9 / 0.0 | 0.0 | both_succeeded | 3/14 | 8/387 | 0.064298/0.23262 |
| feasible_036_k5_l2_sparse_widely_separated_seed202611046000 | 5 | 2 | 10×12 | sparse/low_lt_10pct | widely_separated | optimal | 33 | True / 36 / 0.09090909090909091 | True / 36 / 0.09090909090909091 | 0.0 | both_succeeded | 4/14 | 75/1830 | 0.123414/0.659492 |
| feasible_037_k5_l2_medium_asymmetric_seed202611047000 | 5 | 2 | 10×12 | medium/moderate_10_to_20pct | asymmetric | optimal | 24 | True / 29 / 0.20833333333333334 | True / 24 / 0.0 | -0.20833333333333334 | both_succeeded | 4/14 | 123/965 | 0.112619/0.363895 |
| feasible_038_k5_l2_corridor_branch_heavy_seed202611048000 | 5 | 2 | 10×12 | corridor/low_lt_10pct | branch_heavy | optimal | 32 | True / 32 / 0.0 | True / 36 / 0.125 | 0.125 | both_succeeded | 4/14 | 77/1467 | 0.119215/0.517131 |
| feasible_039_k5_l2_chokepoint_barrier_sides_seed202611049000 | 5 | 2 | 7×9 | chokepoint/moderate_10_to_20pct | barrier_sides | optimal | 28 | True / 31 / 0.10714285714285714 | True / 29 / 0.03571428571428571 | -0.07142857142857142 | both_succeeded | 4/14 | 57/853 | 0.098084/0.348942 |
| feasible_040_k5_l3_none_compact_seed202611050000 | 5 | 3 | 6×8 | none/none | compact | optimal | 9 | True / 9 / 0.0 | True / 9 / 0.0 | 0.0 | both_succeeded | 4/14 | 8/270 | 0.051907/0.159263 |
| feasible_041_k5_l3_sparse_widely_separated_seed202611051000 | 5 | 3 | 12×14 | sparse/low_lt_10pct | widely_separated | optimal | 48 | True / 55 / 0.14583333333333334 | True / 54 / 0.125 | -0.020833333333333343 | both_succeeded | 4/14 | 103/4341 | 0.152017/2.007792 |
| feasible_042_k5_l3_medium_asymmetric_seed202611052000 | 5 | 3 | 9×10 | medium/moderate_10_to_20pct | asymmetric | optimal | 36 | True / 37 / 0.027777777777777776 | True / 36 / 0.0 | -0.027777777777777776 | both_succeeded | 4/14 | 98/1385 | 0.111025/0.485587 |
| feasible_043_k5_l3_corridor_branch_heavy_seed202611053000 | 5 | 3 | 6×8 | corridor/moderate_10_to_20pct | branch_heavy | optimal | 22 | True / 24 / 0.09090909090909091 | True / 24 / 0.09090909090909091 | 0.0 | both_succeeded | 4/14 | 43/723 | 0.091928/0.331404 |
| feasible_044_k5_l3_chokepoint_barrier_sides_seed202611054000 | 5 | 3 | 6×8 | chokepoint/moderate_10_to_20pct | barrier_sides | optimal | 31 | True / 34 / 0.0967741935483871 | True / 36 / 0.16129032258064516 | 0.06451612903225806 | both_succeeded | 4/14 | 75/992 | 0.105726/0.393859 |
| feasible_045_k6_l1_none_compact_seed202611055000 | 6 | 1 | 16×16 | none/none | compact | optimal | 5 | True / 5 / 0.0 | True / 5 / 0.0 | 0.0 | both_succeeded | 4/20 | 9/121 | 0.0611/0.150701 |
| feasible_046_k6_l1_sparse_widely_separated_seed202611056000 | 6 | 1 | 16×16 | sparse/low_lt_10pct | widely_separated | optimal | 48 | True / 55 / 0.14583333333333334 | True / 53 / 0.10416666666666667 | -0.04166666666666667 | both_succeeded | 5/20 | 316/2818 | 0.206677/0.781019 |
| feasible_047_k6_l1_medium_asymmetric_seed202611057000 | 6 | 1 | 9×11 | medium/moderate_10_to_20pct | asymmetric | optimal | 16 | True / 17 / 0.0625 | True / 16 / 0.0 | -0.0625 | both_succeeded | 5/20 | 51/844 | 0.097397/0.316963 |
| feasible_048_k6_l1_corridor_branch_heavy_seed202611058000 | 6 | 1 | 13×17 | corridor/low_lt_10pct | branch_heavy | optimal | 37 | True / 42 / 0.13513513513513514 | True / 37 / 0.0 | -0.13513513513513514 | both_succeeded | 5/20 | 129/2233 | 0.151605/0.641479 |
| feasible_049_k6_l1_chokepoint_barrier_sides_seed202611059000 | 6 | 1 | 16×16 | chokepoint/low_lt_10pct | barrier_sides | optimal | 47 | True / 52 / 0.10638297872340426 | True / 47 / 0.0 | -0.10638297872340426 | both_succeeded | 5/20 | 188/2970 | 0.181699/0.884551 |
| feasible_050_k6_l2_none_compact_seed202611060000 | 6 | 2 | 7×9 | none/none | compact | optimal | 10 | True / 10 / 0.0 | True / 10 / 0.0 | 0.0 | both_succeeded | 4/20 | 10/394 | 0.061367/0.2225 |
| feasible_051_k6_l2_sparse_widely_separated_seed202611061000 | 6 | 2 | 10×12 | sparse/low_lt_10pct | widely_separated | optimal | 37 | True / 50 / 0.35135135135135137 | True / 43 / 0.16216216216216217 | -0.1891891891891892 | both_succeeded | 5/20 | 160/2906 | 0.161961/0.955135 |
| feasible_052_k6_l2_medium_asymmetric_seed202611062000 | 6 | 2 | 16×16 | medium/moderate_10_to_20pct | asymmetric | optimal | 30 | True / 30 / 0.0 | True / 30 / 0.0 | 0.0 | both_succeeded | 5/20 | 100/1937 | 0.144021/0.660341 |
| feasible_053_k6_l2_corridor_branch_heavy_seed202611063000 | 6 | 2 | 7×9 | corridor/moderate_10_to_20pct | branch_heavy | optimal | 25 | True / 27 / 0.08 | True / 25 / 0.0 | -0.08 | both_succeeded | 3/20 | 75/951 | 0.102778/0.404293 |
| feasible_054_k6_l2_chokepoint_barrier_sides_seed202611064000 | 6 | 2 | 7×9 | chokepoint/moderate_10_to_20pct | barrier_sides | optimal | 33 | True / 35 / 0.06060606060606061 | True / 35 / 0.06060606060606061 | 0.0 | both_succeeded | 5/20 | 68/1299 | 0.121328/0.490123 |
| feasible_055_k6_l3_none_compact_seed202611065000 | 6 | 3 | 12×14 | none/none | compact | optimal | 10 | True / 10 / 0.0 | True / 10 / 0.0 | 0.0 | both_succeeded | 4/20 | 9/518 | 0.072628/0.369608 |
| feasible_056_k6_l3_sparse_widely_separated_seed202611066000 | 6 | 3 | 6×8 | sparse/low_lt_10pct | widely_separated | optimal | 34 | True / 40 / 0.17647058823529413 | True / 35 / 0.029411764705882353 | -0.14705882352941177 | both_succeeded | 5/20 | 74/1698 | 0.123489/0.587678 |
| feasible_057_k6_l3_medium_asymmetric_seed202611067000 | 6 | 3 | 12×14 | medium/moderate_10_to_20pct | asymmetric | optimal | 26 | True / 26 / 0.0 | True / 26 / 0.0 | 0.0 | both_succeeded | 3/20 | 72/1367 | 0.117374/0.58681 |
| feasible_058_k6_l3_corridor_branch_heavy_seed202611068000 | 6 | 3 | 12×14 | corridor/low_lt_10pct | branch_heavy | optimal | 43 | True / 44 / 0.023255813953488372 | True / 52 / 0.20930232558139536 | 0.18604651162790697 | both_succeeded | 5/20 | 115/4840 | 0.161718/1.222547 |
| feasible_059_k6_l3_chokepoint_barrier_sides_seed202611069000 | 6 | 3 | 9×10 | chokepoint/moderate_10_to_20pct | barrier_sides | optimal | 44 | True / 54 / 0.22727272727272727 | True / 48 / 0.09090909090909091 | -0.13636363636363635 | both_succeeded | 5/20 | 122/2758 | 0.148893/0.869245 |
| infeasible_000_k3_l1_seed202611020000 | 3 | 1 | 13×17 | negative_control/low_lt_10pct | compact | infeasible | — | False / — / — | False / — / — | — | negative_control | 2/4 | 106/215 | 0.066806/0.088795 |
| infeasible_001_k4_l1_seed202611020001 | 4 | 1 | 9×11 | negative_control/moderate_10_to_20pct | widely_separated | infeasible | — | False / — / — | False / — / — | — | negative_control | 3/6 | 100/229 | 0.070388/0.097112 |
| infeasible_002_k5_l1_seed202611020002 | 5 | 1 | 9×11 | negative_control/moderate_10_to_20pct | asymmetric | infeasible | — | False / — / — | False / — / — | — | negative_control | 4/8 | 152/321 | 0.080752/0.123514 |
| infeasible_003_k6_l1_seed202611020003 | 6 | 1 | 13×17 | negative_control/low_lt_10pct | branch_heavy | infeasible | — | False / — / — | False / — / — | — | negative_control | 5/14 | 337/1166 | 0.152895/0.371807 |
| infeasible_004_k3_l2_seed202611020004 | 3 | 2 | 16×16 | negative_control/low_lt_10pct | barrier_sides | infeasible | — | False / — / — | False / — / — | — | negative_control | 2/4 | 262/602 | 0.110039/0.205493 |
| infeasible_005_k4_l2_seed202611020005 | 4 | 2 | 16×16 | negative_control/low_lt_10pct | compact | infeasible | — | False / — / — | False / — / — | — | negative_control | 3/6 | 476/1090 | 0.194204/0.34259 |
| infeasible_006_k5_l2_seed202611020006 | 5 | 2 | 16×16 | negative_control/low_lt_10pct | widely_separated | infeasible | — | False / — / — | False / — / — | — | negative_control | 4/8 | 688/1411 | 0.231742/0.39258 |
| infeasible_007_k6_l2_seed202611020007 | 6 | 2 | 11×18 | negative_control/low_lt_10pct | asymmetric | infeasible | — | False / — / — | False / — / — | — | negative_control | 5/14 | 564/1954 | 0.207699/0.463161 |
| infeasible_008_k3_l3_seed202611020008 | 3 | 3 | 12×14 | negative_control/low_lt_10pct | branch_heavy | infeasible | — | False / — / — | False / — / — | — | negative_control | 2/4 | 270/585 | 0.126805/0.21027 |
| infeasible_009_k4_l3_seed202611020009 | 4 | 3 | 12×14 | negative_control/low_lt_10pct | barrier_sides | infeasible | — | False / — / — | False / — / — | — | negative_control | 3/6 | 540/1207 | 0.201379/0.362628 |
| infeasible_010_k5_l3_seed202611020010 | 5 | 3 | 12×14 | negative_control/low_lt_10pct | compact | infeasible | — | False / — / — | False / — / — | — | negative_control | 4/11 | 560/1872 | 0.248584/0.50941 |
| infeasible_011_k6_l3_seed202611020011 | 6 | 3 | 6×8 | negative_control/moderate_10_to_20pct | widely_separated | infeasible | — | False / — / — | False / — / — | — | negative_control | 4/14 | 240/758 | 0.121346/0.253191 |

## Interpretation and limitations

The paired bootstrap interval and exact sign test use layouts as the
statistical unit. They do not turn hand-generated grid layouts into a
representative industrial workload. Report stratified outcomes and failures
alongside aggregates. Runtime is especially susceptible to clock and process
noise at this scale. This experiment evaluates the frozen existing methods;
it does not tune or introduce a strategy.

Complete raw inputs, candidates and rejection reasons, oracle witnesses,
route JSONs, hashes, raw repetitions, and metadata are stored beside this
report. See `paired_results.csv`, `raw_runs.csv`, `oracle_results.json`, and
`metadata.json`.
