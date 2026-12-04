import unittest, json, tempfile, subprocess, sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'benchmarks'))
from validate_physical import validate


class PhysicalTests(unittest.TestCase):
    def fixture(self,name):
        base=ROOT/'benchmarks/physical/fixtures'
        return base/(name+'.txt'),base/(name+'.cfg')

    def test_known_horizontal_and_via_oracles(self):
        for name,expected in [('horizontal',2),('via',12)]:
            layout,config=self.fixture(name)
            proc=subprocess.run([sys.executable,str(ROOT/'benchmarks/physical_oracle.py'),str(layout),str(config)],capture_output=True,text=True,check=True)
            result=json.loads(proc.stdout)
            self.assertEqual(result['optimal_cost'],expected)
            self.assertEqual(result['feasible'],1)

    def test_blocked_edge_is_exactly_infeasible(self):
        layout,config=self.fixture('blocked_edge')
        proc=subprocess.run([sys.executable,str(ROOT/'benchmarks/physical_oracle.py'),str(layout),str(config)],capture_output=True,text=True,check=True)
        result=json.loads(proc.stdout)
        self.assertEqual(result['feasible'],0)
        self.assertIsNone(result['optimal_cost'])

    def test_production_horizontal_and_via_validate_independently(self):
        for name in ('horizontal','via'):
            layout,config=self.fixture(name)
            with tempfile.TemporaryDirectory(dir=str(ROOT/'build')) as td:
                output=Path(td)/'result.json'
                proc=subprocess.run([str(ROOT/'router'),'--physical-routing','--physical-config',str(config),'--input',str(layout),'--output',str(output),'--algorithm','dijkstra'],capture_output=True,text=True)
                self.assertIn(proc.returncode,(0,))
                result=validate(str(layout),str(config),str(output))
                self.assertTrue(result['success'],result['errors'])

    def test_negative_mutation_duplicate_resource_is_detected(self):
        layout,config=self.fixture('horizontal')
        with tempfile.TemporaryDirectory(dir=str(ROOT/'build')) as td:
            output=Path(td)/'mutant.json'
            proc=subprocess.run([str(ROOT/'router'),'--physical-routing','--physical-config',str(config),'--input',str(layout),'--output',str(output),'--algorithm','dijkstra'],check=True)
            data=json.loads(output.read_text())
            if data['nets'][0]['edges']:
                data['nets'][0]['edges'].append(data['nets'][0]['edges'][0])
            mutant=Path(td)/'mutant.json'; mutant.write_text(json.dumps(data))
            result=validate(str(layout),str(config),str(mutant))
            self.assertFalse(result['success'])
            self.assertTrue(any('duplicate resource' in e for e in result['errors']))


if __name__=='__main__':
    unittest.main()
