import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class PhaseEMultiNetReplacementTests(unittest.TestCase):
    def test_replacement_freeze_verifier(self):
        proc = subprocess.run([sys.executable, str(ROOT/'benchmarks/verify_phase_e_multinet_replacement_final.py')],
                              cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stdout+proc.stderr)
        data=json.loads(proc.stdout)
        self.assertTrue(data['valid'])
        self.assertEqual(data['ledger_observations'],960)
        self.assertEqual(data['attempts'],960)
        self.assertEqual(data['route_outputs'],960)
        self.assertEqual(data['scheduled_observations'],960)

    def test_original_malformed_layout_is_negative_control(self):
        layout=ROOT/'build/multinet-negative/missing-target.txt'
        proc=subprocess.run([str(ROOT/'build/multinet-layout-config-parser'),str(layout),
                             str(ROOT/'build/multinet-negative/valid.cfg')],cwd=ROOT,capture_output=True,text=True)
        self.assertEqual(proc.returncode,1)
        self.assertIn('source',proc.stderr.lower())

    def test_missing_duplicate_and_mismatched_negative_controls(self):
        for name in ('missing-source.txt','missing-target.txt','mismatch.txt','duplicate.txt'):
            layout=ROOT/'build/multinet-negative'/name
            proc=subprocess.run([str(ROOT/'build/multinet-layout-config-parser'),str(layout),
                                 str(ROOT/'build/multinet-negative/valid.cfg')],cwd=ROOT,capture_output=True,text=True)
            self.assertEqual(proc.returncode,1,name)

    def test_failfast_second_observation_not_launched(self):
        ledger=json.loads((ROOT/'build/multinet-negative/ledger.json').read_text())
        by={r['observation_id']:r for r in ledger['observations']}
        self.assertEqual(by['bad-first']['status'],'PROCESS_ERROR')
        self.assertEqual(by['good-second']['status'],'PENDING')
        self.assertFalse(by['good-second']['attempts'])


if __name__=='__main__': unittest.main()
