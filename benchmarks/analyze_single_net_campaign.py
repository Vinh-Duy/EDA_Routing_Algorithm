#!/usr/bin/env python3
import argparse
import csv
import json
import math
import random
import statistics
from collections import Counter, defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
BOOTSTRAP_REPLICATES = 10000
BOOTSTRAP_SEED = 2026120507


def quantile(values, probability):
    ordered = sorted(values)
    if not ordered:
        return None
    position = (len(ordered) - 1) * probability
    lower = math.floor(position)
    upper = math.ceil(position)
    if lower == upper:
        return ordered[lower]
    return ordered[lower] + (ordered[upper] - ordered[lower]) * (position - lower)


def summarize(values):
    values = [float(value) for value in values if value is not None]
    if not values:
        return {"n": 0}
    return {
        "n": len(values),
        "total": sum(values),
        "mean": statistics.fmean(values),
        "median": statistics.median(values),
        "p05": quantile(values, 0.05),
        "p25": quantile(values, 0.25),
        "p75": quantile(values, 0.75),
        "p95": quantile(values, 0.95),
        "min": min(values),
        "max": max(values),
    }


def bootstrap_mean_ci(values, seed):
    values = [float(value) for value in values if value is not None]
    if not values:
        return {"n_layouts": 0, "mean": None, "ci95": [None, None]}
    rng = random.Random(seed)
    n = len(values)
    means = [
        statistics.fmean(values[rng.randrange(n)] for _ in range(n))
        for _ in range(BOOTSTRAP_REPLICATES)
    ]
    return {
        "n_layouts": n,
        "mean": statistics.fmean(values),
        "ci95": [quantile(means, 0.025), quantile(means, 0.975)],
    }


def read_json(path):
    with open(path) as stream:
        return json.load(stream)


def get_metric(row, name):
    value = row["metrics"].get(name)
    return None if isinstance(value, bool) or not isinstance(value, (int, float)) else value


def add_group_row(groups, group, metric, value):
    if value is not None:
        groups[group][metric].append(value)


def layout_characteristics(layout_path):
    with open(layout_path) as stream:
        lines = [line.split() for line in stream if line.strip()]
    dims = [int(value) for value in lines[0]]
    if len(dims) == 2:
        layers, rows, columns = 1, dims[0], dims[1]
    else:
        layers, rows, columns = dims
    tokens = [token for line in lines[1:] for token in line]
    pins = [token for token in tokens if token.startswith(("S", "T", "P"))]
    return {
        "layers": layers,
        "rows": rows,
        "columns": columns,
        "grid_vertices": layers * rows * columns,
        "net_count": len({token[1:] for token in pins}),
        "terminal_count": len(pins),
        "obstacle_count": sum(token == "#" for token in tokens),
    }


def spearman_correlation(x_values, y_values):
    def ranks(values):
        order = sorted(range(len(values)), key=values.__getitem__)
        result = [0.0] * len(values)
        i = 0
        while i < len(order):
            j = i + 1
            while j < len(order) and values[order[j]] == values[order[i]]:
                j += 1
            average_rank = (i + 1 + j) / 2.0
            for position in range(i, j):
                result[order[position]] = average_rank
            i = j
        return result

    if len(x_values) != len(y_values) or len(x_values) < 2:
        return None
    x_rank = ranks(x_values)
    y_rank = ranks(y_values)
    x_mean = statistics.fmean(x_rank)
    y_mean = statistics.fmean(y_rank)
    numerator = sum((x - x_mean) * (y - y_mean) for x, y in zip(x_rank, y_rank))
    x_sum = sum((x - x_mean) ** 2 for x in x_rank)
    y_sum = sum((y - y_mean) ** 2 for y in y_rank)
    if x_sum == 0 or y_sum == 0:
        return None
    return numerator / math.sqrt(x_sum * y_sum)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--campaign", required=True)
    parser.add_argument("--output-dir")
    args = parser.parse_args()

    campaign_path = Path(args.campaign).resolve()
    campaign = read_json(campaign_path)
    schedule_path = ROOT / campaign["schedule"]
    ledger_path = ROOT / campaign["ledger"]
    dataset_path = ROOT / campaign["dataset_manifest"]
    schedule = read_json(schedule_path)
    ledger = read_json(ledger_path)
    dataset = read_json(dataset_path)
    output_dir = Path(args.output_dir).resolve() if args.output_dir else ledger_path.parent / "analysis"
    output_dir.mkdir(parents=True, exist_ok=True)

    scheduled = {row["observation_id"]: row for row in schedule["observations"]}
    records = {row["observation_id"]: row for row in ledger["observations"]}
    if len(scheduled) != len(schedule["observations"]) or set(scheduled) != set(records):
        raise SystemExit("schedule/ledger observation identity mismatch")
    if len(ledger["observations"]) != 1800:
        raise SystemExit("confirmatory analysis requires exactly 1,800 ledger observations")
    if any(row["status"] in ("PENDING", "RUNNING") for row in ledger["observations"]):
        raise SystemExit("cannot analyze a campaign with PENDING or RUNNING observations")
    if any(len(row.get("attempts", [])) != 1 for row in ledger["observations"]):
        raise SystemExit("expected exactly one frozen attempt per scheduled observation")

    dataset_by_case = {row["case_id"]: row for row in dataset["layouts"]}
    observations = []
    for oid, definition in scheduled.items():
        record = records[oid]
        attempt = record["attempts"][0]
        output_path = ledger_path.parent / "attempts" / oid / f"attempt-{attempt['attempt']}.json"
        if not output_path.is_file():
            raise SystemExit("missing route output for " + oid)
        route = read_json(output_path)
        metrics = route.get("metrics", {})
        geometry = layout_characteristics(ROOT / definition["layout"])
        detail = attempt.get("validator_detail", "")
        try:
            validation = json.loads(detail) if isinstance(detail, str) and detail.startswith("{") else {}
        except json.JSONDecodeError:
            validation = {}
        errors = validation.get("errors", [])
        row = {
            "observation_id": oid,
            "experiment": definition["experiment"],
            "case_id": definition["case_id"],
            "family": dataset_by_case[definition["case_id"]]["family"],
            "layout": definition["layout"],
            "variant": definition.get("nearest_selector", definition.get("variant")),
            "repeat": definition["repeat"],
            "status": record["status"],
            "route_success": bool(route.get("success")),
            "semantic_validation": not bool(errors) and bool(validation),
            "validator_error_count": len(errors),
            "termination_reason": route.get("termination_reason"),
            "layout": definition["layout"],
            "config": definition.get("config"),
            "layout_sha256": attempt.get("layout_sha256"),
            "config_sha256": attempt.get("config_sha256"),
            "result_sha256": attempt.get("result_sha256"),
            "output_path": str(output_path.relative_to(ROOT)),
            "wall_ms": attempt.get("wall_ms"),
            "runtime_ms": metrics.get("runtime_ms"),
            "nodes_expanded": metrics.get("nodes_expanded"),
            "search_count": metrics.get("search_count"),
            "wirelength": metrics.get("wirelength"),
            "via_count": metrics.get("via_count"),
            "weighted_cost": metrics.get("weighted_cost"),
            "objective": metrics.get("objective"),
            "unrouted_nets": metrics.get("unrouted_nets"),
            "total_overflow": metrics.get("total_overflow"),
            "max_overflow": metrics.get("max_overflow"),
            "reroute_attempts": metrics.get("reroute_attempts"),
            "successful_reroutes": metrics.get("successful_reroutes"),
            "failed_reroutes": metrics.get("failed_reroutes"),
            "attempted_iterations": metrics.get("attempted_iterations"),
            "completed_iterations": metrics.get("completed_iterations"),
            "selection_settled_vertices": metrics.get("selection_settled_vertices"),
            "route_nodes_expanded": metrics.get("route_nodes_expanded"),
            "edges_examined": metrics.get("edges_examined"),
            **geometry,
        }
        observations.append(row)

    csv_path = output_dir / "observations.csv"
    with open(csv_path, "w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(observations[0]))
        writer.writeheader()
        writer.writerows(observations)

    by_id = {row["observation_id"]: row for row in observations}
    e1_index = defaultdict(dict)
    e2_index = defaultdict(dict)
    for definition in schedule["observations"]:
        row = by_id[definition["observation_id"]]
        key = (definition["case_id"], definition["repeat"])
        if definition["experiment"] == "E1":
            e1_index[key][definition["nearest_selector"]] = row
        else:
            e2_index[key][definition["variant"]] = row

    e1_groups = defaultdict(lambda: defaultdict(list))
    e1_complete_groups = defaultdict(lambda: defaultdict(list))
    e1_quality_pairs = defaultdict(lambda: defaultdict(list))
    e1_layout_differences = defaultdict(lambda: defaultdict(list))
    for row in observations:
        if row["experiment"] != "E1":
            continue
        selector = row["variant"]
        metrics = read_json(ROOT / row["output_path"])["metrics"]
        for metric in ("nodes_expanded", "search_count", "runtime_ms", "selection_settled_vertices",
                       "route_nodes_expanded", "wirelength", "via_count", "weighted_cost",
                       "unrouted_nets"):
            add_group_row(e1_groups, selector, metric, metrics.get(metric))
        e1_groups[selector]["complete"].append(int(row["status"] == "COMPLETED_COMPLETE"))
        e1_groups[selector]["semantic_valid"].append(int(row["semantic_validation"]))
        e1_groups[selector]["wall_ms"].append(row["wall_ms"])
        if row["status"] == "COMPLETED_COMPLETE":
            for metric in ("nodes_expanded", "search_count", "runtime_ms", "wirelength", "via_count",
                           "weighted_cost"):
                add_group_row(e1_complete_groups, selector, metric, metrics.get(metric))

    paired_e1 = defaultdict(lambda: defaultdict(list))
    quality_match = Counter()
    for (case_id, repeat), selectors in e1_index.items():
        if set(selectors) != {"repeated", "multisource"}:
            raise SystemExit("E1 paired observation missing for " + case_id)
        repeated = selectors["repeated"]
        multi = selectors["multisource"]
        r_metrics = read_json(ROOT / repeated["output_path"])["metrics"]
        m_metrics = read_json(ROOT / multi["output_path"])["metrics"]
        for metric in ("nodes_expanded", "search_count", "runtime_ms", "selection_settled_vertices",
                       "route_nodes_expanded"):
            if metric in r_metrics and metric in m_metrics:
                paired_e1[metric][case_id].append(m_metrics[metric] - r_metrics[metric])
        both_complete = repeated["status"] == multi["status"] == "COMPLETED_COMPLETE"
        if both_complete:
            quality_match["both_complete_pairs"] += 1
            for metric in ("wirelength", "via_count", "weighted_cost"):
                paired_e1["quality_" + metric][case_id].append(m_metrics.get(metric, 0) - r_metrics.get(metric, 0))
            quality_match["wirelength_equal_pairs"] += int(m_metrics.get("wirelength") == r_metrics.get("wirelength"))
            quality_match["via_equal_pairs"] += int(m_metrics.get("via_count") == r_metrics.get("via_count"))
            quality_match["objective_equal_pairs"] += int(m_metrics.get("weighted_cost") == r_metrics.get("weighted_cost"))
        else:
            quality_match["not_both_complete_pairs"] += 1

    e1_summary = {}
    for selector, metrics in e1_groups.items():
        e1_summary[selector] = {
            "scheduled_observations": len(metrics["complete"]),
            "complete_rate": summarize(metrics["complete"]),
            "semantic_valid_rate": summarize(metrics["semantic_valid"]),
            "metrics": {name: summarize(values) for name, values in metrics.items()
                        if name not in ("complete", "semantic_valid")},
            "complete_route_metrics": {
                name: summarize(values) for name, values in e1_complete_groups[selector].items()
            },
        }
    e1_contrasts = {}
    for metric, cases in paired_e1.items():
        layout_values = [statistics.fmean(diffs) for diffs in cases.values() if diffs]
        e1_contrasts[metric] = {
            "direction": "multisource - repeated",
            "layout_paired_difference": bootstrap_mean_ci(layout_values, BOOTSTRAP_SEED + len(e1_contrasts)),
            "layouts": len(layout_values),
            "layout_mean_differences": {case: statistics.fmean(values) for case, values in cases.items() if values},
        }

    e2_groups = defaultdict(lambda: defaultdict(list))
    e2_complete_quality = defaultdict(lambda: defaultdict(list))
    for row in observations:
        if row["experiment"] != "E2":
            continue
        variant = row["variant"]
        metrics = read_json(ROOT / row["output_path"])["metrics"]
        quality = metrics.get("final_quality", {})
        for metric in ("nodes_expanded", "edges_examined", "search_count", "runtime_ms",
                       "reroute_attempts", "successful_reroutes", "failed_reroutes",
                       "attempted_iterations", "completed_iterations", "unrouted_nets",
                       "total_overflow", "max_overflow", "wirelength", "via_count", "objective"):
            if metric in metrics:
                value = metrics[metric]
            elif metric in quality:
                value = quality[metric]
            else:
                value = None
            add_group_row(e2_groups, variant, metric, value)
        zero_overflow_complete = (
            row["status"] == "COMPLETED_COMPLETE"
            and metrics.get("unrouted_nets", 0) == 0
            and metrics.get("total_overflow", 0) == 0
        )
        if zero_overflow_complete:
            for metric in ("wirelength", "via_count", "objective"):
                add_group_row(e2_complete_quality, variant, metric, metrics.get(metric))
        e2_groups[variant]["complete_zero_overflow"].append(int(zero_overflow_complete))
        e2_groups[variant]["complete"].append(int(row["status"] == "COMPLETED_COMPLETE"))
        e2_groups[variant]["semantic_valid"].append(int(row["semantic_validation"]))
        e2_groups[variant]["wall_ms"].append(row["wall_ms"])
        e2_groups[variant]["termination:" + str(row["termination_reason"])].append(1)

    paired_e2 = defaultdict(lambda: defaultdict(list))
    paired_e2_binary = defaultdict(lambda: defaultdict(list))
    paired_e2_quality = defaultdict(lambda: defaultdict(list))
    for (case_id, repeat), variants in e2_index.items():
        if set(variants) != {"d0", "d1", "d2", "d3"}:
            raise SystemExit("E2 paired variant missing for " + case_id)
        base = variants["d0"]
        base_metrics = read_json(ROOT / base["output_path"])["metrics"]
        base_ok = (base["status"] == "COMPLETED_COMPLETE"
                   and base_metrics.get("unrouted_nets", 0) == 0
                   and base_metrics.get("total_overflow", 0) == 0)
        for variant in ("d1", "d2", "d3"):
            row = variants[variant]
            metrics = read_json(ROOT / row["output_path"])["metrics"]
            ok = (row["status"] == "COMPLETED_COMPLETE"
                  and metrics.get("unrouted_nets", 0) == 0
                  and metrics.get("total_overflow", 0) == 0)
            paired_e2_binary[variant][case_id].append(int(ok) - int(base_ok))
            for metric in ("nodes_expanded", "search_count", "runtime_ms", "reroute_attempts",
                           "successful_reroutes", "failed_reroutes", "attempted_iterations",
                           "completed_iterations"):
                if metric in metrics and metric in base_metrics:
                    paired_e2[variant + ":" + metric][case_id].append(metrics[metric] - base_metrics[metric])
            if ok and base_ok:
                for metric in ("objective", "wirelength", "via_count"):
                    paired_e2_quality[variant + ":" + metric][case_id].append(
                        metrics.get(metric, 0) - base_metrics.get(metric, 0))

    e2_summary = {}
    for variant, metrics in e2_groups.items():
        complete_zero = metrics["complete_zero_overflow"]
        e2_summary[variant] = {
            "scheduled_observations": len(complete_zero),
            "complete_zero_overflow_rate": summarize(complete_zero),
            "complete_rate": summarize(metrics["complete"]),
            "semantic_valid_rate": summarize(metrics["semantic_valid"]),
            "termination_reason_counts": {
                key.split(":", 1)[1]: len(values)
                for key, values in metrics.items() if key.startswith("termination:")
            },
            "metrics": {name: summarize(values) for name, values in metrics.items()
                        if name not in ("complete_zero_overflow", "complete", "semantic_valid", "wall_ms")
                        and not name.startswith("termination:")},
            "complete_zero_overflow_metrics": {
                name: summarize(values) for name, values in e2_complete_quality[variant].items()
            },
            "wall_ms": summarize(metrics["wall_ms"]),
        }

    def contrast_summary(groups, metric_prefix):
        output = {}
        for name, cases in groups.items():
            layout_values = [statistics.fmean(values) for values in cases.values() if values]
            output[name] = {
                "layout_paired_difference": bootstrap_mean_ci(layout_values, BOOTSTRAP_SEED + len(output) + 100),
                "layouts": len(layout_values),
            }
        return output

    e2_contrasts = {}
    for variant, cases in paired_e2_binary.items():
        layout_values = [statistics.fmean(values) for values in cases.values() if values]
        e2_contrasts[variant + ":complete_zero_overflow_rate"] = {
            "direction": variant + " - d0",
            "scale": "absolute probability difference",
            "layout_paired_difference": bootstrap_mean_ci(layout_values, BOOTSTRAP_SEED + len(e2_contrasts) + 200),
            "layouts": len(layout_values),
        }
    e2_contrasts.update(contrast_summary(paired_e2, ""))
    e2_contrasts.update(contrast_summary(paired_e2_quality, ""))

    by_family = defaultdict(lambda: defaultdict(list))
    family_metrics = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
    geometry_by_case = {row["case_id"]: layout_characteristics(ROOT / row["layout"])
                        for row in dataset["layouts"]}
    layout_metrics = defaultdict(lambda: defaultdict(list))
    for row in observations:
        by_family[row["family"]][row["experiment"] + ":" + row["status"]].append(1)
        metrics = read_json(ROOT / row["output_path"])["metrics"]
        layout_metrics[(row["case_id"], row["experiment"], row["variant"])]["nodes_expanded"].append(
            metrics.get("nodes_expanded", 0))
        layout_metrics[(row["case_id"], row["experiment"], row["variant"])]["runtime_ms"].append(
            metrics.get("runtime_ms", 0))
        if row["experiment"] == "E1":
            for metric in ("nodes_expanded", "search_count", "runtime_ms", "wirelength", "via_count",
                           "weighted_cost"):
                if metrics.get(metric) is not None:
                    family_metrics[row["family"]]["E1"][metric].append(metrics[metric])
        else:
            for metric in ("nodes_expanded", "search_count", "runtime_ms", "wirelength", "via_count",
                           "objective", "reroute_attempts", "successful_reroutes", "total_overflow",
                           "max_overflow", "unrouted_nets"):
                if metrics.get(metric) is not None:
                    family_metrics[row["family"]]["E2"][metric].append(metrics[metric])
        if row["experiment"] == "E2":
            by_family[row["family"]]["E2:zero_overflow_complete"].append(int(
                row["status"] == "COMPLETED_COMPLETE"
                and (row["total_overflow"] or 0) == 0
                and (row["unrouted_nets"] or 0) == 0
            ))
    strata_summary = {
        family: {name: summarize(values) if "zero_overflow" in name else len(values)
                 for name, values in metrics.items()}
        for family, metrics in by_family.items()
    }
    for family, experiment_groups in family_metrics.items():
        strata_summary[family]["descriptive_metric_means"] = {
            experiment: {name: summarize(values) for name, values in metrics.items()}
            for experiment, metrics in experiment_groups.items()
        }
    strata_summary["geometry"] = {
        "layout_count": len(geometry_by_case),
        "net_count_distribution": dict(Counter(item["net_count"] for item in geometry_by_case.values())),
        "terminal_count_distribution": dict(Counter(item["terminal_count"] for item in geometry_by_case.values())),
        "grid_vertex_distribution": dict(Counter(item["grid_vertices"] for item in geometry_by_case.values())),
        "layers_distribution": dict(Counter(item["layers"] for item in geometry_by_case.values())),
        "note": "The frozen candidate generator produced one net per layout; E2 cannot estimate multi-net congestion behavior.",
    }
    scale_summary = {}
    scale_groups = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
    correlations = {}
    for (case_id, experiment, variant), metrics in layout_metrics.items():
        geometry = geometry_by_case[case_id]
        for layer_group in ("all", str(geometry["layers"]) + "_layers"):
            for metric, values in metrics.items():
                scale_groups[(experiment, variant)][layer_group][metric].append(statistics.fmean(values))
        for metric, values in metrics.items():
            correlations.setdefault((experiment, variant, metric), []).append(
                (geometry["grid_vertices"], statistics.fmean(values)))
    for (experiment, variant), groups in scale_groups.items():
        scale_summary.setdefault(experiment, {})[variant] = {
            group: {
                "layouts": len(metrics["nodes_expanded"]),
                "grid_vertices_per_layout": summarize(
                    [geometry_by_case[case]["grid_vertices"]
                     for case, exp, var in layout_metrics
                     if (exp, var) == (experiment, variant)
                     and (group == "all" or str(geometry_by_case[case]["layers"]) + "_layers" == group)]
                ),
                "nodes_expanded": bootstrap_mean_ci(metrics["nodes_expanded"], BOOTSTRAP_SEED + 401),
                "runtime_ms": bootstrap_mean_ci(metrics["runtime_ms"], BOOTSTRAP_SEED + 402),
            }
            for group, metrics in groups.items()
        }
    scale_summary["spearman_grid_vertices"] = {
        f"{experiment}:{variant}:{metric}": {
            "layouts": len(values),
            "rho": spearman_correlation([pair[0] for pair in values], [pair[1] for pair in values]),
            "interpretation": "descriptive only; geometry, layer count, and obstacle strata are confounded",
        }
        for (experiment, variant, metric), values in correlations.items()
    }

    final_status_counts = dict(Counter(row["status"] for row in ledger["observations"]))
    primary = {
        "campaign_fingerprint": campaign["campaign_fingerprint"],
        "analysis_protocol": "Phase E frozen primary analysis; layout is the resampling unit",
        "scheduled_observations": len(schedule["observations"]),
        "ledger_status_counts": final_status_counts,
        "attempts": sum(len(row.get("attempts", [])) for row in ledger["observations"]),
        "independent_validation": {
            "semantic_valid_observations": sum(row["semantic_validation"] for row in observations),
            "validator_error_observations": sum(not row["semantic_validation"] for row in observations),
        },
        "method": {
            "layout_is_independent_unit": True,
            "paired_repeats_aggregated_within_layout": True,
            "bootstrap": "10,000 percentile replicates over layouts; seed 2026120507",
            "timing_repetitions_reported_as_observations_but_inference_clustered_by_layout": True,
            "multiple_comparison_adjustment": "none; intervals are descriptive, not a significance gate",
        },
        "E1": {
            "selectors": e1_summary,
            "paired_contrasts_multisource_minus_repeated": e1_contrasts,
            "objective_and_route_equivalence": dict(quality_match),
        },
        "E2": {
            "variants": e2_summary,
            "paired_contrasts_against_D0": e2_contrasts,
        },
        "strata": strata_summary,
        "scalability_descriptive": scale_summary,
        "limitations": [
            "All layouts are synthetic and selected from a bounded small-grid design.",
            "The frozen generator produced one net per layout, so D0-D3 results do not test negotiated congestion between multiple nets.",
            "Feasibility labels are UNKNOWN_FEASIBILITY; observed unrouted cases do not establish mathematical infeasibility.",
            "No global optimality or industrial-router comparison is supported by this campaign.",
            "Ninety incomplete observations are retained as outcomes, not dropped or reclassified as infrastructure errors.",
            "The 941 observations in the aborted campaign are excluded from this confirmatory analysis.",
        ],
    }
    json_path = output_dir / "primary-analysis.json"
    json_path.write_text(json.dumps(primary, indent=2, sort_keys=True) + "\n")

    pair_rows = []
    for (case_id, repeat), selectors in sorted(e1_index.items()):
        rep = selectors["repeated"]
        multi = selectors["multisource"]
        pair_rows.append({
            "experiment": "E1", "case_id": case_id, "repeat": repeat,
            "repeated_status": rep["status"], "multisource_status": multi["status"],
            "repeated_nodes": rep["nodes_expanded"], "multisource_nodes": multi["nodes_expanded"],
            "nodes_delta_multi_minus_repeated": (multi["nodes_expanded"] or 0) - (rep["nodes_expanded"] or 0),
            "repeated_runtime_ms": rep["runtime_ms"], "multisource_runtime_ms": multi["runtime_ms"],
            "runtime_delta_multi_minus_repeated": (multi["runtime_ms"] or 0) - (rep["runtime_ms"] or 0),
            "repeated_weighted_cost": rep["weighted_cost"], "multisource_weighted_cost": multi["weighted_cost"],
            "repeated_wirelength": rep["wirelength"], "multisource_wirelength": multi["wirelength"],
            "repeated_vias": rep["via_count"], "multisource_vias": multi["via_count"],
        })
    for (case_id, repeat), variants in sorted(e2_index.items()):
        base = variants["d0"]
        for variant in ("d1", "d2", "d3"):
            row = variants[variant]
            pair_rows.append({
                "experiment": "E2", "case_id": case_id, "repeat": repeat,
                "baseline_variant": "d0", "variant": variant,
                "baseline_status": base["status"], "variant_status": row["status"],
                "baseline_nodes": base["nodes_expanded"], "variant_nodes": row["nodes_expanded"],
                "nodes_delta_variant_minus_d0": (row["nodes_expanded"] or 0) - (base["nodes_expanded"] or 0),
                "baseline_runtime_ms": base["runtime_ms"], "variant_runtime_ms": row["runtime_ms"],
                "runtime_delta_variant_minus_d0": (row["runtime_ms"] or 0) - (base["runtime_ms"] or 0),
                "baseline_objective": base["objective"], "variant_objective": row["objective"],
                "baseline_total_overflow": base["total_overflow"], "variant_total_overflow": row["total_overflow"],
            })
    pair_path = output_dir / "layout-paired-comparisons.csv"
    pair_fields = sorted({key for row in pair_rows for key in row})
    with open(pair_path, "w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=pair_fields)
        writer.writeheader()
        writer.writerows(pair_rows)

    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        selectors = ("repeated", "multisource")
        fig, axes = plt.subplots(1, 2, figsize=(10, 4))
        for ax, metric, title, unit in (
            (axes[0], "nodes_expanded", "Expanded nodes", "nodes / observation"),
            (axes[1], "runtime_ms", "Router runtime", "ms / observation"),
        ):
            means = [e1_summary[s]["metrics"][metric]["mean"] for s in selectors]
            ax.bar(selectors, means, color=["#64748b", "#2563eb"])
            ax.set_title(title)
            ax.set_ylabel(unit)
            ax.spines["top"].set_visible(False)
            ax.spines["right"].set_visible(False)
        fig.suptitle("E1: repeated and multisource selectors")
        fig.tight_layout()
        fig.savefig(output_dir / "e1-selector-summary.png", dpi=160)
        plt.close(fig)

        variants = ("d0", "d1", "d2", "d3")
        rates = [e2_summary[v]["complete_zero_overflow_rate"]["mean"] for v in variants]
        lows, highs = [], []
        for variant in variants:
            layout_rates = []
            for case in {definition["case_id"] for definition in schedule["observations"] if definition["experiment"] == "E2"}:
                values = []
                for rep in range(1, 6):
                    row = e2_index[(case, rep)][variant]
                    values.append(int(row["status"] == "COMPLETED_COMPLETE"
                                      and (row["total_overflow"] or 0) == 0
                                      and (row["unrouted_nets"] or 0) == 0))
                layout_rates.append(statistics.fmean(values))
            interval = bootstrap_mean_ci(layout_rates, BOOTSTRAP_SEED + 300 + variants.index(variant))
            lows.append(interval["mean"] - interval["ci95"][0])
            highs.append(interval["ci95"][1] - interval["mean"])
        fig, ax = plt.subplots(figsize=(7, 4))
        ax.bar(variants, rates, color="#2563eb", yerr=[lows, highs], capsize=4)
        ax.set_ylim(0, 1.05)
        ax.set_ylabel("Complete zero-overflow rate")
        ax.set_title("E2: D0-D3 by independent layout")
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        fig.tight_layout()
        fig.savefig(output_dir / "e2-complete-zero-overflow.png", dpi=160)
        plt.close(fig)

        fig, ax = plt.subplots(figsize=(8, 5))
        for (case_id, experiment, variant), metrics in layout_metrics.items():
            ax.scatter(
                geometry_by_case[case_id]["grid_vertices"],
                statistics.fmean(metrics["nodes_expanded"]),
                label=experiment + ":" + str(variant),
                alpha=0.6,
            )
        ax.set_xlabel("Grid vertices")
        ax.set_ylabel("Expanded nodes per layout mean")
        ax.set_title("Descriptive work across the frozen synthetic grid-size range")
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        handles, labels = ax.get_legend_handles_labels()
        unique = dict(zip(labels, handles))
        ax.legend(unique.values(), unique.keys(), fontsize=7, ncol=2)
        fig.tight_layout()
        fig.savefig(output_dir / "e3-grid-size-work.png", dpi=160)
        plt.close(fig)
    except ImportError as exc:
        (output_dir / "figure-generation-error.txt").write_text(str(exc) + "\n")

    print(json.dumps({
        "campaign_fingerprint": campaign["campaign_fingerprint"],
        "observations": len(observations),
        "output_dir": str(output_dir),
        "primary_analysis": str(json_path.relative_to(ROOT)),
        "paired_comparisons": str(pair_path.relative_to(ROOT)),
    }, sort_keys=True))


if __name__ == "__main__":
    main()
