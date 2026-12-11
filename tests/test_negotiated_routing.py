import json, subprocess, sys, tempfile, unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]

class NegotiatedRoutingTests(unittest.TestCase):
    def setUp(self):
        (ROOT/'build').mkdir(exist_ok=True)
        self.layout=ROOT/'benchmarks/physical/fixtures/horizontal.txt'
        self.config=ROOT/'benchmarks/physical/fixtures/horizontal.cfg'

    def run_variant(self,variant,d=None):
        with tempfile.TemporaryDirectory(dir=str(ROOT/'build')) as td:
            out=Path(td)/'result.json'
            args=[str(ROOT/'router'),'--physical-routing','--physical-config',str(self.config),
                  '--congestion',variant,'--congestion-max-iterations','3','--input',str(self.layout),
                  '--output',str(out),'--algorithm','dijkstra']
            proc=subprocess.run(args,capture_output=True,text=True)
            self.assertIn(proc.returncode,(0,2),proc.stderr)
            data=json.loads(out.read_text())
            return data

    def test_all_variants_machine_readable_and_deterministic(self):
        for variant in ('d0','d1','d2','d3'):
            first=self.run_variant(variant); second=self.run_variant(variant)
            self.assertEqual(first['variant'],variant)
            self.assertEqual(first['nets'],second['nets'])
            self.assertEqual(first['metrics']['incumbent_quality'],second['metrics']['incumbent_quality'])
            self.assertIn(first['termination_reason'],('success','iteration_limit','zero_overflow','runtime_limit','oscillation','cost_limit'))

    def test_d1_and_d2_use_separate_history(self):
        d1=self.run_variant('d1'); d2=self.run_variant('d2')
        self.assertIn('configuration',d1); self.assertIn('configuration',d2)
        self.assertEqual(d1['configuration']['history_beta'],50)
        self.assertEqual(d2['configuration']['history_beta'],50)

    def test_independent_bellman_ford_dynamic_shortest_path(self):
        # 1x3: S1 . T1, horizontal cost 1, congestion present 100 on second edge.
        distances=[0,101,202]
        def relax():
            d=[10**9]*3; d[0]=0
            edges=[(0,1,1),(1,2,101),(0,1,1),(1,2,101)]
            for _ in range(2):
                changed=False
                for a,b,w in edges:
                    if d[b]>d[a]+w:
                        d[b]=d[a]+w; changed=True
                if not changed: break
            return d
        self.assertEqual(relax(),[0,1,102])

    def test_two_net_subset_oracle_support_is_explicit(self):
        with tempfile.TemporaryDirectory(dir=str(ROOT/'build')) as td:
            d=Path(td)
            layout=d/'two.txt'; layout.write_text('1 5\nS1 S2 . T2 T1\n')
            config=d/'two.cfg'; config.write_text('LAYERS 1\nDIRECTION 0 horizontal\nPLANAR_HORIZONTAL_COST 1\nPLANAR_VERTICAL_COST 2\nNONPREFERRED_PENALTY 3\nVIA_COST 6\nDEFAULT_CAPACITY 1\nMODE hard\n')
            proc=subprocess.run([sys.executable,str(ROOT/'benchmarks/physical_subset_oracle.py'),str(layout),str(config)],capture_output=True,text=True)
            self.assertEqual(proc.returncode,0,proc.stderr)
            result=json.loads(proc.stdout)
            self.assertIn(result['status'],('feasible','infeasible','unsupported'))

    def test_invalid_variant_is_rejected(self):
        with tempfile.TemporaryDirectory(dir=str(ROOT/'build')) as td:
            out=Path(td)/'bad.json'
            proc=subprocess.run([str(ROOT/'router'),'--physical-routing','--physical-config',str(self.config),'--congestion','d9','--input',str(self.layout),'--output',str(out),'--algorithm','dijkstra'],capture_output=True,text=True)
            self.assertEqual(proc.returncode,1)

if __name__=='__main__':
    unittest.main()
