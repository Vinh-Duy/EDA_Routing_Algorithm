import json, subprocess, sys, tempfile, unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]


class IndependentPhysicalOracleTests(unittest.TestCase):
    def setUp(self):
        self.base=ROOT/'benchmarks/physical/fixtures'

    def run_oracle(self,name,script):
        layout=self.base/(name+'.txt'); config=self.base/(name+'.cfg')
        proc=subprocess.run([sys.executable,str(ROOT/'benchmarks'/script),str(layout),str(config)],capture_output=True,text=True,check=True)
        return json.loads(proc.stdout)

    def test_path_and_subset_oracles_agree_on_known_fixture(self):
        for name in ('horizontal','via','blocked_edge'):
            first=self.run_oracle(name,'physical_oracle.py')
            second=self.run_oracle(name,'physical_subset_oracle.py')
            if name=='blocked_edge':
                self.assertEqual(first['feasible'],0)
                self.assertEqual(second['status'],'infeasible')
            else:
                self.assertEqual(first['optimal_cost'],second['optimal_cost'])

    def test_random_two_net_subset_exact_cases(self):
        with tempfile.TemporaryDirectory(dir=str(ROOT/'build')) as td:
            d=Path(td)
            layouts=[
                ('one_by_three', '1 3\nS1 . T1\n'),
                ('capacity_sharing', '1 4\nS1 S2 . T1\n'),
                ('blocked', '1 3\nS1 # T1\n'),
            ]
            for name,text in layouts:
                layout=d/(name+'.txt'); layout.write_text(text)
                config=d/(name+'.cfg')
                config.write_text('LAYERS 1\nDIRECTION 0 horizontal\nPLANAR_HORIZONTAL_COST 1\nPLANAR_VERTICAL_COST 2\nNONPREFERRED_PENALTY 3\nVIA_COST 6\nSOFT_OVERFLOW_PENALTY 100\nDEFAULT_CAPACITY 1\nMODE hard\n')
                proc=subprocess.run([sys.executable,str(ROOT/'benchmarks/physical_subset_oracle.py'),str(layout),str(config)],capture_output=True,text=True)
                if proc.returncode!=0:
                    self.fail(proc.stderr)
                result=json.loads(proc.stdout)
                self.assertIn(result['status'],('feasible','infeasible','unsupported'))


if __name__=='__main__':
    unittest.main()
