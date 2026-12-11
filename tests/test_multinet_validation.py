import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

VALID_CFG = (
    'LAYERS 1\nDIRECTION 0 horizontal\nPLANAR_HORIZONTAL_COST 1\n'
    'PLANAR_VERTICAL_COST 2\nNONPREFERRED_PENALTY 3\nVIA_COST 6\n'
    'SOFT_OVERFLOW_PENALTY 100\nDEFAULT_CAPACITY 1\nMODE hard\n'
    'CONGESTION_VARIANT d0\nCONGESTION_ALPHA 100\nCONGESTION_BETA 50\n'
    'CONGESTION_MAX_ITERATIONS 3\nCONGESTION_RUNTIME_MS 1000\n'
    'CONGESTION_NET_ORDER numeric\nCONGESTION_SELECTIVE_LIMIT 64\n'
)

NEGATIVE_LAYOUTS = {
    'missing-source.txt': '3 4\n. . . .\nT1 . . .\n. . . .\n',
    'missing-target.txt': '3 4\nS1 . . .\n. . . .\n. . . .\n',
    'mismatch.txt': '3 4\nS1 . T2 .\nS2 . . .\n. . . .\n',
    'duplicate.txt': '3 4\nS1 . . .\nS1 . T1 .\n. . . .\n',
}


class MultiNetValidationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        (ROOT/'build').mkdir(exist_ok=True)

    def test_multinet_campaign_verifier(self):
        proc = subprocess.run([sys.executable, str(ROOT/'benchmarks/verify_multinet_campaign.py')],
                              cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stdout+proc.stderr)
        data=json.loads(proc.stdout)
        self.assertTrue(data['valid'])
        self.assertEqual(data['ledger_observations'],960)
        self.assertEqual(data['attempts'],960)
        self.assertEqual(data['route_outputs'],960)
        self.assertEqual(data['scheduled_observations'],960)

    def test_original_malformed_layout_is_negative_control(self):
        with tempfile.TemporaryDirectory(dir=str(ROOT/'build')) as td:
            d=Path(td)
            layout=d/'missing-target.txt'; layout.write_text(NEGATIVE_LAYOUTS['missing-target.txt'])
            cfg=d/'valid.cfg'; cfg.write_text(VALID_CFG)
            proc=subprocess.run([str(ROOT/'build/multinet-layout-config-parser'),str(layout),str(cfg)],
                                cwd=ROOT,capture_output=True,text=True)
            self.assertEqual(proc.returncode,1)
            self.assertIn('source',proc.stderr.lower())

    def test_missing_duplicate_and_mismatched_negative_controls(self):
        with tempfile.TemporaryDirectory(dir=str(ROOT/'build')) as td:
            d=Path(td)
            cfg=d/'valid.cfg'; cfg.write_text(VALID_CFG)
            for name,content in NEGATIVE_LAYOUTS.items():
                layout=d/name; layout.write_text(content)
                proc=subprocess.run([str(ROOT/'build/multinet-layout-config-parser'),str(layout),str(cfg)],
                                    cwd=ROOT,capture_output=True,text=True)
                self.assertEqual(proc.returncode,1,name)

    def test_failfast_second_observation_not_launched(self):
        with tempfile.TemporaryDirectory(dir=str(ROOT/'build')) as td:
            d=Path(td)
            bad=d/'missing-target.txt'; bad.write_text(NEGATIVE_LAYOUTS['missing-target.txt'])
            good=d/'second.txt'; good.write_text('1 3 4\nS1 . T1 .\n. . . .\n. . . .\n')
            cfg=d/'valid.cfg'; cfg.write_text(VALID_CFG)
            manifest=d/'manifest.json'
            manifest.write_text(json.dumps({
                'mode': 'development',
                'observations': [
                    {'observation_id': 'bad-first', 'experiment': 'E2', 'family': 'physical',
                     'layout': str(bad), 'config': str(cfg), 'variant': 'd0', 'repeat': 1},
                    {'observation_id': 'good-second', 'experiment': 'E2', 'family': 'physical',
                     'layout': str(good), 'config': str(cfg), 'variant': 'd0', 'repeat': 1},
                ],
            }))
            ledger_path=d/'ledger.json'
            proc=subprocess.run([sys.executable,str(ROOT/'benchmarks/phase_e_runner.py'),
                                 '--manifest',str(manifest),'--ledger',str(ledger_path),
                                 '--timeout','20','--router',str(ROOT/'router')],
                                cwd=ROOT,capture_output=True,text=True)
            self.assertEqual(proc.returncode,0,proc.stderr)
            self.assertIn('fatal_stop',proc.stdout)
            ledger=json.loads(ledger_path.read_text())
            by={r['observation_id']:r for r in ledger['observations']}
            self.assertEqual(by['bad-first']['status'],'PROCESS_ERROR')
            self.assertTrue(by['bad-first']['attempts'][0].get('systemic_parser_or_config_failure'))
            self.assertEqual(by['good-second']['status'],'PENDING')
            self.assertFalse(by['good-second']['attempts'])


if __name__=='__main__': unittest.main()
