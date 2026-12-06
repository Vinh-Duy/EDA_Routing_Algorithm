#!/usr/bin/env python3
import hashlib
import importlib.util
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "benchmarks" / "phase_e_multinet"


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""): h.update(chunk)
    return h.hexdigest()


def read_layout(path):
    lines = [line.strip() for line in path.read_text().splitlines() if line.strip()]
    dims = [int(v) for v in lines[0].split()]
    layers, rows, cols = (dims if len(dims) == 3 else (1, dims[0], dims[1]))
    nets = set()
    cells = []
    for line in lines[1:]:
        row = line.split(); cells.append(row)
        for cell in row:
            if cell.startswith(("S", "T", "P")):
                nets.add(cell[1:])
    return layers, rows, cols, nets, cells


def main():
    manifest_path = OUT / "dataset-manifest.json"
    schedule_path = OUT / "observation-schedule.json"
    ledger_path = OUT / "scored-ledger.json"
    campaign_path = ROOT / "docs" / "upgrade" / "evidence" / "phase-e-multinet" / "campaign.json"

    manifest = json.loads(manifest_path.read_text())
    schedule = json.loads(schedule_path.read_text())
    ledger = json.loads(ledger_path.read_text())
    campaign = json.loads(campaign_path.read_text())

    layouts = manifest["layouts"]
    if len(layouts) != 48:
        raise SystemExit(f"expected 48 layouts, found {len(layouts)}")

    expected = {"low_feasible": 12, "feasible_competing": 12,
                "feasible_high_contention": 12, "infeasible_control": 6,
                "unknown_stress": 6}
    for stratum, count in expected.items():
        actual = sum(x["family"] == stratum for x in layouts)
        if actual != count:
            raise SystemExit(f"{stratum}: expected {count}, found {actual}")

    hashes = set(); feasible = 0; infeasible = 0; unknown = 0
    witness_valid = 0
    net_distribution = {}
    for item in layouts:
        layout = ROOT / item["layout"]
        config = ROOT / item["config"]
        witness = ROOT / item["witness"]
        lh = sha(layout)
        if lh in hashes:
            raise SystemExit("duplicate layout: " + item["case_id"])
        hashes.add(lh)
        if lh != item["layout_sha256"]:
            raise SystemExit("layout hash mismatch: " + item["case_id"])
        if sha(config) != item["config_sha256"]:
            raise SystemExit("config hash mismatch: " + item["case_id"])
        if sha(witness) != item["witness_sha256"]:
            raise SystemExit("witness hash mismatch: " + item["case_id"])

        layers, rows, cols, net_ids, cells = read_layout(layout)
        if len(net_ids) < 2:
            raise SystemExit("degenerate net count: " + item["case_id"])
        if len(net_ids) != item["net_count"]:
            raise SystemExit("net count mismatch: " + item["case_id"])
        net_distribution[str(len(net_ids))] = net_distribution.get(str(len(net_ids)), 0) + 1

        feasibility = item["feasibility"]
        if feasibility == "CERTIFIED_FEASIBLE":
            feasible += 1
            witness_data = json.loads(witness.read_text())
            with tempfile.TemporaryDirectory(dir=str(ROOT / "build")) as td:
                out = Path(td) / "witness-output.json"
                out.write_text(json.dumps(witness_data))
                proc = subprocess.run([sys.executable, str(ROOT / "benchmarks" / "validate_physical.py"),
                                       str(layout), str(config), str(out)], cwd=ROOT,
                                      capture_output=True, text=True)
                if proc.returncode not in (0, 2):
                    raise SystemExit("witness validator process error: " + proc.stderr)
                result = json.loads(proc.stdout)
                if not result["success"]:
                    raise SystemExit("invalid feasible witness " + item["case_id"] + ": " + str(result["errors"]))
                witness_valid += 1
        elif feasibility == "CERTIFIED_INFEASIBLE":
            infeasible += 1
            cert = json.loads(witness.read_text())
            if cert.get("status") != "CERTIFIED_INFEASIBLE" or cert.get("type") != "complete_barrier":
                raise SystemExit("invalid infeasibility certificate: " + item["case_id"])
        elif feasibility == "UNKNOWN_FEASIBILITY":
            unknown += 1
            cert = json.loads(witness.read_text())
            if cert.get("status") != "UNKNOWN_FEASIBILITY":
                raise SystemExit("invalid unknown label: " + item["case_id"])
        else:
            raise SystemExit("unknown feasibility label: " + item["case_id"])

    observations = schedule["observations"]
    if schedule["observation_count"] != 960 or len(observations) != 960:
        raise SystemExit("expected 960 scheduled observations")
    ids = [o["observation_id"] for o in observations]
    if len(ids) != len(set(ids)):
        raise SystemExit("duplicate observation ID")
    if any(o["status"] != "PENDING" for o in observations):
        raise SystemExit("non-PENDING schedule entry")

    records = ledger["observations"]
    if ledger["scheduled_observation_count"] != 960 or len(records) != 960:
        raise SystemExit("ledger count mismatch")
    ledger_ids = [r["observation_id"] for r in records]
    if set(ids) != set(ledger_ids) or len(set(ledger_ids)) != 960:
        raise SystemExit("ledger schedule mismatch")
    if ledger["manifest_sha256"] != sha(schedule_path):
        raise SystemExit("ledger manifest fingerprint mismatch")
    if any(r["status"] != "PENDING" or r["attempts"] for r in records):
        raise SystemExit("ledger is not all-PENDING with zero attempts")

    if campaign["scored_executed"] is not False:
        raise SystemExit("held-out corpus marked executed")
    if campaign["dataset_manifest_sha256"] != sha(manifest_path):
        raise SystemExit("campaign dataset fingerprint mismatch")
    if campaign["schedule_sha256"] != sha(schedule_path):
        raise SystemExit("campaign schedule fingerprint mismatch")
    if campaign["ledger_sha256"] != sha(ledger_path):
        raise SystemExit("campaign ledger fingerprint mismatch")

    print(json.dumps({"valid": True, "layouts": 48, "scheduled_observations": 960,
                      "certified_feasible": feasible, "witnesses_validated": witness_valid,
                      "certified_infeasible": infeasible, "unknown_feasibility": unknown,
                      "net_count_distribution": dict(sorted(net_distribution.items(), key=lambda x:int(x[0]))),
                      "campaign_fingerprint": campaign["campaign_fingerprint"]}, sort_keys=True))


if __name__ == "__main__":
    main()
