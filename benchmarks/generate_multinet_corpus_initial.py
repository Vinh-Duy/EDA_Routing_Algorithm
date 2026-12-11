#!/usr/bin/env python3
import hashlib
import json
import random
import sys
from collections import deque
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "benchmarks" / "phase_e_multinet"
EVIDENCE = ROOT / "docs" / "upgrade" / "evidence" / "phase-e-multinet"
SEED = 2026121207


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""): h.update(chunk)
    return h.hexdigest()


def canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()


def neighbors(layers, rows, cols, p):
    z, x, y = p
    for q in ((z, x-1, y), (z, x+1, y), (z, x, y-1), (z, x, y+1)):
        if 0 <= q[0] < layers and 0 <= q[1] < rows and 0 <= q[2] < cols:
            yield q
    if layers > 1:
        for q in ((z-1, x, y), (z+1, x, y)):
            if 0 <= q[0] < layers:
                yield q


def resource(a, b):
    if a[0] == b[0]:
        return ("P",) + tuple(sorted((a, b)))
    a, b = sorted((a, b))
    return ("V", a, b)


def bfs_distances(layers, rows, cols, start, blocked, forbidden=frozenset(), allowed=None):
    dist = {start: 0}
    q = deque([start])
    while q:
        p = q.popleft()
        for n in neighbors(layers, rows, cols, p):
            if n in blocked or n in forbidden or n in dist:
                continue
            if allowed is not None and n not in allowed:
                continue
            dist[n] = dist[p] + 1
            q.append(n)
    return dist



def one_shortest_path(layers, rows, cols, start, goal, blocked, forbidden=frozenset(), forbidden_edges=frozenset()):
    if start in blocked or goal in blocked:
        return None
    dist = bfs_distances(layers, rows, cols, goal, blocked, forbidden)
    if start not in dist:
        return None
    p = start
    path = [p]
    while p != goal:
        choices = [n for n in neighbors(layers, rows, cols, p)
                   if n not in blocked and n not in forbidden and dist.get(n) == dist[p]-1
                   and frozenset((tuple(sorted((p, n))),)) not in forbidden_edges]
        if not choices:
            return None
        p = choices[0]
        path.append(p)
    return path


def route_net(layers, rows, cols, terminals, blocked, foreign, usage, capacity):
    terminals = list(dict.fromkeys(terminals))
    tree = {terminals[0]}
    edges = []
    own_resources = set()
    for goal in terminals[1:]:
        dist = bfs_distances(layers, rows, cols, goal, blocked, foreign, allowed=None)
        candidates = [p for p in tree if p in dist]
        if not candidates:
            return None
        start = min(candidates, key=lambda p: dist[p])
        p = start
        path = [p]
        while p != goal:
            choices = [n for n in neighbors(layers, rows, cols, p)
                       if n not in blocked and n not in foreign and n in dist and dist[n] == dist[p]-1]
            if not choices:
                return None
            p = choices[0]
            path.append(p)
        for a, b in zip(path, path[1:]):
            r = resource(a, b)
            if r in own_resources:
                continue
            if usage.get(r, 0) >= capacity(r):
                return None
            own_resources.add(r)
            edges.append((a, b, r))
            usage[r] = usage.get(r, 0) + 1
            tree.add(a); tree.add(b)
    return edges


def place_layout(seed, stratum, index):
    r = random.Random(seed)
    if stratum == "low_feasible":
        net_count = r.choice([2, 3, 4]); layers = 1; rows = r.choice([5, 6, 7]); cols = r.choice([6, 7, 8])
        obstacle_density = 0.0
    elif stratum == "feasible_competing":
        net_count = r.choice([3, 4]); layers = r.choice([1, 2]); rows = r.choice([6, 7]); cols = r.choice([7, 8])
        obstacle_density = 0.06
    elif stratum == "feasible_high_contention":
        net_count = r.choice([4, 5, 6]); layers = r.choice([2, 2, 3]); rows = r.choice([6, 7]); cols = r.choice([7, 8])
        obstacle_density = r.choice([0.08, 0.12])
    elif stratum == "infeasible_control":
        net_count = r.choice([2, 3, 4]); layers = 1; rows = r.choice([5, 6]); cols = r.choice([6, 7])
        obstacle_density = 0.0
    else:
        net_count = r.choice([3, 4, 5]); layers = r.choice([2, 3]); rows = r.choice([6, 7]); cols = r.choice([7, 8])
        obstacle_density = r.choice([0.12, 0.16])

    blocked = set()
    if stratum == "infeasible_control":
        wall_col = cols // 2
        for x in range(rows):
            blocked.add((0, x, wall_col))
    else:
        for z in range(layers):
            for x in range(rows):
                for y in range(cols):
                    if r.random() < obstacle_density:
                        blocked.add((z, x, y))

    nets = {}
    all_terminals = set()
    for net_id in range(1, net_count + 1):
        if stratum == "low_feasible":
            row = (net_id - 1) % rows
            z = (net_id - 1) % layers
            src = (z, row, 0)
            dst = (z, row, cols-1)
        elif stratum == "infeasible_control" and net_id == 1:
            src = (0, r.randrange(rows), 0)
            dst = (0, r.randrange(rows), cols-1)
        elif stratum == "infeasible_control":
            side = r.choice([0, 1])
            ys = (r.randrange(max(1, cols//2)), r.randrange(cols//2, cols))
            src = (0, r.randrange(rows), ys[0] if side == 0 else ys[1])
            dst = (0, r.randrange(rows), ys[1] if side == 0 else ys[0])
        else:
            for _attempt in range(100):
                src = (r.randrange(layers), r.randrange(rows), r.choice([0, 1]))
                dst = (r.randrange(layers), r.randrange(rows), r.choice([cols-2, cols-1]))
                if src not in all_terminals and dst not in all_terminals and src != dst:
                    break

        terminals = [src, dst]
        if stratum in ("feasible_competing", "feasible_high_contention", "unknown_stress"):
            extra_count = r.choice([1, 1, 2]) if net_count <= 4 else r.choice([0, 1])
            for _ in range(extra_count):
                for _attempt in range(100):
                    p = (r.randrange(layers), r.randrange(rows), r.randrange(cols))
                    if p not in blocked and p not in all_terminals:
                        terminals.append(p); break
        nets[net_id] = {"src": src, "dst": dst, "terminals": terminals}
        all_terminals.update(terminals)

    for p in list(all_terminals):
        blocked.discard(p)

    grid = [["." for _ in range(cols)] for _ in range(layers*rows)]
    for z, x, y in blocked:
        grid[z*rows+x][y] = "#"
    for net_id, data in nets.items():
        sx, x, y = data["src"]; grid[sx*rows+x][y] = f"S{net_id}"
        sz, x, y = data["dst"]
        if grid[sz*rows+x][y] == ".": grid[sz*rows+x][y] = f"T{net_id}"
        else:
            for p in terminals_for(data):
                pass
        for k, p in enumerate(data["terminals"]):
            z, x, y = p
            if k >= 2:
                if grid[z*rows+x][y] == ".": grid[z*rows+x][y] = f"P{net_id}"

    header = f"{layers} {rows} {cols}" if layers > 1 else f"{rows} {cols}"
    text = header + "\n" + "\n".join(" ".join(row) for row in grid) + "\n"
    return text, layers, rows, cols, blocked, nets


def terminals_for(data):
    return data["terminals"]


def make_config(layers, stratum, bottleneck=None):
    lines = [f"LAYERS {layers}"]
    for z in range(layers):
        direction = "horizontal" if z % 2 == 0 else "both"
        lines.append(f"DIRECTION {z} {direction}")
    default_capacity = 2 if stratum == "low_feasible" else 1
    lines += [
        "PLANAR_HORIZONTAL_COST 1", "PLANAR_VERTICAL_COST 2", "NONPREFERRED_PENALTY 3",
        "VIA_COST 6", "SOFT_OVERFLOW_PENALTY 100", f"DEFAULT_CAPACITY {default_capacity}",
        "MODE hard", "CONGESTION_VARIANT d0", "CONGESTION_ALPHA 100", "CONGESTION_BETA 50",
        "CONGESTION_MAX_ITERATIONS 10", "CONGESTION_RUNTIME_MS 1000",
        "CONGESTION_NET_ORDER numeric", "CONGESTION_SELECTIVE_LIMIT 64",
    ]
    if bottleneck:
        for a, b, capacity in bottleneck:
            lines.append(f"EDGE {a[0]} {a[1]} {a[2]} {b[0]} {b[1]} {b[2]} {capacity}")
    return "\n".join(lines) + "\n"


def witness_output(layers, rows, cols, nets, blocked, capacity):
    usage = {}
    output_nets = []
    success = True
    for net_id, data in sorted(nets.items()):
        foreign = set()
        for other_id, other in nets.items():
            if other_id != net_id:
                foreign.update(other["terminals"])
        usage_before = dict(usage)
        route_edges = route_net(layers, rows, cols, data["terminals"], blocked, foreign, usage_before,
                                lambda r: capacity(r))
        if route_edges is None:
            success = False
            output_nets.append({"name": f"Net{net_id}", "routed": False, "edges": []})
            continue
        usage = usage_before
        pairs = []
        for a, b, r in route_edges:
            pairs.append([
                {"z": a[0], "x": a[1], "y": a[2]},
                {"z": b[0], "x": b[1], "y": b[2]},
            ])
        output_nets.append({"name": f"Net{net_id}", "routed": True, "edges": pairs})
    wire = via = 0
    objective = 0
    for net in output_nets:
        if not net["routed"]: continue
        for pair in net["edges"]:
            a, b = pair
            if a["z"] == b["z"]:
                wire += 1
                horizontal = a["y"] != b["y"]
                cost = 1 if horizontal else 2
                direction = "horizontal" if a["z"] % 2 == 0 else "both"
                if (direction == "horizontal" and not horizontal) or (direction == "vertical" and horizontal):
                    cost += 3
                objective += cost
            else:
                via += 1; objective += 6
    overflow = sum(max(0, used - capacity(r)) for r, used in usage.items())
    maximum = max([max(0, used - capacity(r)) for r, used in usage.items()] or [0])
    unrouted = sum(not n["routed"] for n in output_nets)
    return {
        "schema_version": 3,
        "routing_mode": "physical_capacity",
        "mode": "hard",
        "success": success and unrouted == 0 and overflow == 0,
        "metrics": {"wirelength": wire, "via_count": via, "objective": objective,
                    "total_overflow": overflow, "max_overflow": maximum, "unrouted_nets": unrouted},
        "nets": output_nets,
    }


def contention_metrics(layers, rows, cols, nets, blocked):
    sets = {}
    usage_resources = {}
    for net_id, data in nets.items():
        path = one_shortest_path(layers, rows, cols, data["src"], data["dst"], blocked)
        rs = set()
        if path:
            for a, b in zip(path, path[1:]): rs.add(resource(a, b))
        sets[net_id] = rs
        for r in rs: usage_resources[r] = usage_resources.get(r, 0) + 1
    pair_max = 0.0
    ids = list(sets)
    for i, a in enumerate(ids):
        for b in ids[i+1:]:
            sa, sb = sets[a], sets[b]
            if sa or sb:
                pair_max = max(pair_max, len(sa & sb) / len(sa | sb))
    shared = sum(1 for r, count in usage_resources.items() if count >= 2)
    return {"pairwise_shortest_overlap_max": round(pair_max, 6), "shared_bottleneck_resource_count": shared}


def mandatory_cut(layers, rows, cols, nets, capacity_default=1):
    if layers != 1:
        return {"mandatory_cut_demand": 0, "mandatory_cut_capacity": 0}
    mid = cols // 2
    demand = 0
    for data in nets.values():
        if (data["src"][2] < mid) != (data["dst"][2] < mid):
            demand += 1
    capacity = rows
    return {"mandatory_cut_demand": demand, "mandatory_cut_capacity": capacity}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "layouts").mkdir(parents=True, exist_ok=True)
    (OUT / "configs").mkdir(parents=True, exist_ok=True)
    (OUT / "witnesses").mkdir(parents=True, exist_ok=True)
    EVIDENCE.mkdir(parents=True, exist_ok=True)

    strata = [("low_feasible", 12), ("feasible_competing", 12), ("feasible_high_contention", 12),
              ("infeasible_control", 6), ("unknown_stress", 6)]
    dataset = {"protocol_version": "phase-e-multinet-v1", "seed": SEED,
               "study": "targeted multi-net confirmatory extension", "strata": {}, "layouts": []}
    schedule = []
    layout_hashes = set()
    layout_index = 0

    for stratum, count in strata:
        dataset["strata"][stratum] = count
        generated = 0
        for i in range(count):
            witness_ok = False
            attempts = 0
            while attempts < 100:
                attempts += 1
                seed = SEED * 100000 + layout_index * 1009 + generated * 17 + i + attempts * 791
                text, layers, rows, cols, blocked, nets = place_layout(seed, stratum, i)
                lh = hashlib.sha256(text.encode()).hexdigest()
                if lh in layout_hashes:
                    continue

                stem = f"{stratum}_{generated+1:02d}"
                layout_path = OUT / "layouts" / f"{stem}.txt"
                config_path = OUT / "configs" / f"{stem}.cfg"
                witness_path = OUT / "witnesses" / f"{stem}.json"

                bottleneck = None
                if stratum == "feasible_high_contention":
                    bottleneck = []
                    mid = cols // 2
                    for x in range(rows):
                        a, b = (0, x, mid-1), (0, x, mid)
                        if a not in blocked and b not in blocked:
                            bottleneck.append((a, b, 1))
                layout_path.write_text(text)

                def capacity(r):
                    if bottleneck:
                        for a, b, cap in bottleneck:
                            if resource(a, b) == r:
                                return cap
                    return 2 if stratum == "low_feasible" else 1

                config_path.write_text(make_config(layers, stratum, bottleneck))

                if stratum in ("low_feasible", "feasible_competing", "feasible_high_contention"):
                    witness = witness_output(layers, rows, cols, nets, blocked, capacity)
                    witness_path.write_text(json.dumps(witness, indent=2, sort_keys=True) + "\n")
                    witness_ok = witness["success"]
                elif stratum == "unknown_stress":
                    witness_path.write_text(json.dumps({"status": "UNKNOWN_FEASIBILITY", "certificate": None}, indent=2) + "\n")
                    witness_ok = True
                else:
                    # Sound structural certificate: Net1 is separated by a complete one-layer wall.
                    reachable = bfs_distances(layers, rows, cols, nets[1]["src"], blocked)
                    unreachable = nets[1]["dst"] not in reachable
                    cert = {"status": "CERTIFIED_INFEASIBLE", "type": "complete_barrier",
                            "net": "Net1", "source": nets[1]["src"], "target": nets[1]["dst"]}
                    witness_path.write_text(json.dumps(cert, indent=2, sort_keys=True) + "\n")
                    witness_ok = unreachable

                if not witness_ok:
                    continue

                layout_hashes.add(lh)
                metrics = contention_metrics(layers, rows, cols, nets, blocked)
                metrics.update(mandatory_cut(layers, rows, cols, nets))
                terminal_count = sum(len(data["terminals"]) for data in nets.values())
                feasibility = ("CERTIFIED_FEASIBLE" if stratum in ("low_feasible", "feasible_competing", "feasible_high_contention")
                               else "CERTIFIED_INFEASIBLE" if stratum == "infeasible_control"
                               else "UNKNOWN_FEASIBILITY")
                dataset["layouts"].append({
                    "case_id": stem, "family": stratum, "feasibility": feasibility,
                    "layout": str(layout_path.relative_to(ROOT)), "config": str(config_path.relative_to(ROOT)),
                    "witness": str(witness_path.relative_to(ROOT)),
                    "layout_sha256": lh, "config_sha256": sha(config_path), "witness_sha256": sha(witness_path),
                    "seed": seed, "net_count": len(nets), "terminal_count": terminal_count,
                    "grid": {"layers": layers, "rows": rows, "cols": cols},
                    "obstacle_count": len(blocked), "net_terminal_counts": {str(k): len(v["terminals"]) for k, v in nets.items()},
                    **metrics,
                })
                for variant in ("d0", "d1", "d2", "d3"):
                    for repeat in range(1, 6):
                        schedule.append({"observation_id": f"E2-{stem}-{variant}-r{repeat}",
                                         "experiment": "E2", "case_id": stem, "family": "physical",
                                         "layout": str(layout_path.relative_to(ROOT)), "config": str(config_path.relative_to(ROOT)),
                                         "variant": variant, "repeat": repeat, "status": "PENDING"})
                generated += 1
                layout_index += 1
                break
            if generated != i + 1:
                raise RuntimeError(f"could not generate accepted {stratum} layout {i+1}; generated={generated}")

    manifest_path = OUT / "dataset-manifest.json"
    schedule_path = OUT / "observation-schedule.json"
    ledger_path = OUT / "scored-ledger.json"
    manifest_path.write_text(json.dumps(dataset, indent=2, sort_keys=True) + "\n")
    schedule_doc = {"protocol_version": "phase-e-multinet-v1", "mode": "scored",
                    "observation_count": len(schedule), "observations": schedule}
    schedule_path.write_text(json.dumps(schedule_doc, indent=2, sort_keys=True) + "\n")
    ledger = {"protocol_version": "phase-e-multinet-v1", "campaign_mode": "scored",
              "manifest_sha256": sha(schedule_path), "scheduled_observation_count": len(schedule),
              "observations": [{"observation_id": o["observation_id"], "case_id": o["case_id"],
                                "experiment": o["experiment"], "status": "PENDING", "attempts": []}
                               for o in schedule]}
    ledger_path.write_text(json.dumps(ledger, indent=2, sort_keys=True) + "\n")

    campaign = {"protocol_version": "phase-e-multinet-v1",
                "dataset_manifest": str(manifest_path.relative_to(ROOT)),
                "schedule": str(schedule_path.relative_to(ROOT)), "ledger": str(ledger_path.relative_to(ROOT)),
                "expected_observations": len(schedule),
                "source_snapshot": sha(ROOT / "src" / "NegotiatedRouting.hpp"),
                "dataset_manifest_sha256": sha(manifest_path), "schedule_sha256": sha(schedule_path),
                "ledger_sha256": sha(ledger_path), "executable_sha256": sha(ROOT / "router"),
                "runner_sha256": sha(ROOT / "benchmarks" / "phase_e_runner.py"),
                "physical_validator_sha256": sha(ROOT / "benchmarks" / "validate_physical.py"),
                "legacy_validator_sha256": sha(ROOT / "benchmarks" / "validate_legacy_output.py"),
                "analysis_version": "phase-e-multinet-analysis-v1",
                "campaign_classification": "FRESH_NOT_AUTHORIZED", "scored_executed": False,
                "parent_campaign": "7c5709055610849860d4c70f22ba2275b7b503163af6a0d3d711453767e94eb6"}
    campaign_fingerprint = hashlib.sha256(canonical(campaign)).hexdigest()
    campaign["campaign_fingerprint"] = campaign_fingerprint
    campaign_path = EVIDENCE / "campaign.json"
    campaign_path.write_text(json.dumps(campaign, indent=2, sort_keys=True) + "\n")

    print(json.dumps({"unique_layouts": len(dataset["layouts"]), "observations": len(schedule),
                      "fingerprint": campaign_fingerprint}, sort_keys=True))


if __name__ == "__main__":
    main()
