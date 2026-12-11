import hashlib
import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "benchmarks" / "phase_e_multinet_replacement"


class MultiNetCampaignTests(unittest.TestCase):
    def test_corpus_counts_hashes_and_completed_observations(self):
        proc = subprocess.run([sys.executable, str(ROOT / "benchmarks" / "verify_multinet_campaign.py")],
                              cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        result = json.loads(proc.stdout)
        self.assertTrue(result["valid"])
        self.assertEqual(result["ledger_observations"], 960)
        self.assertEqual(result["scheduled_observations"], 960)
        self.assertEqual(result["ledger_status_counts"].get("COMPLETED_COMPLETE"), 780)
        self.assertEqual(result["ledger_status_counts"].get("COMPLETED_INCOMPLETE"), 180)

    def test_minimum_two_nets_is_enforced(self):
        manifest = json.loads((OUT / "dataset-manifest.json").read_text())
        for item in manifest["layouts"]:
            text = (ROOT / item["layout"]).read_text()
            ids = set()
            for line in text.splitlines()[1:]:
                for cell in line.split():
                    if cell.startswith(("S", "T", "P")):
                        ids.add(cell[1:])
            self.assertGreaterEqual(len(ids), 2)

    def test_acceptance_and_freeze_documents_exist(self):
        for name in ("PHASE_E_MULTINET_DESIGN_AND_PROTOCOL.md",
                     "PHASE_E_MULTINET_FEASIBILITY_REPORT.md",
                     "PHASE_E_MULTINET_READINESS_REPORT.md",
                     "PHASE_E_MULTINET_ACCEPTANCE_MATRIX.json"):
            self.assertTrue((ROOT / "docs" / "archive" / "development" / name).is_file(), name)


if __name__ == "__main__":
    unittest.main()
