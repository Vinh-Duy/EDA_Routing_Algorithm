import copy, json, subprocess, sys, tempfile, unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'benchmarks'))
from validate_physical import validate


class IndependentPhysicalNegativeControls(unittest.TestCase):
    def setUp(self):
        self.base=ROOT/'benchmarks/physical/fixtures'
        self.layout=self.base/'horizontal.txt'
        self.config=self.base/'horizontal.cfg'

    def valid_result(self,directory):
        output=directory/'valid.json'
        proc=subprocess.run([str(ROOT/'router'),'--physical-routing','--physical-config',str(self.config),'--input',str(self.layout),'--output',str(output),'--algorithm','dijkstra'],capture_output=True,text=True)
        self.assertEqual(proc.returncode,0,proc.stderr)
        return json.loads(output.read_text())

    def run_mutants(self):
        with tempfile.TemporaryDirectory(dir=str(ROOT/'build')) as td:
            d=Path(td); data=self.valid_result(d)
            mutants={}

            disconnected=copy.deepcopy(data)
            disconnected['nets'][0]['edges']=[[{'z':0,'x':0,'y':0},{'z':0,'x':0,'y':1}],
                                               [{'z':0,'x':0,'y':2},{'z':0,'x':0,'y':2}]]
            disconnected['success']=True
            mutants['disconnected_component']=disconnected

            diagonal=copy.deepcopy(data)
            diagonal['nets'][0]['edges']=[[{'z':0,'x':0,'y':0},{'z':0,'x':1,'y':1}]]
            mutants['diagonal_movement']=diagonal

            out_of_bounds=copy.deepcopy(data)
            out_of_bounds['nets'][0]['edges']=[[{'z':0,'x':0,'y':0},{'z':0,'x':9,'y':9}]]
            mutants['out_of_bounds']=out_of_bounds

            wrong_via=copy.deepcopy(data)
            wrong_via['nets'][0]['edges']=[[{'z':0,'x':0,'y':0},{'z':0,'x':0,'y':1}],
                                           [{'z':0,'x':0,'y':1},{'z':1,'x':0,'y':1}]]
            mutants['illegal_layer_transition']=wrong_via

            duplicate=copy.deepcopy(data)
            duplicate['nets'][0]['edges'].append(copy.deepcopy(duplicate['nets'][0]['edges'][0]))
            mutants['duplicate_resource']=duplicate

            wrong_metric=copy.deepcopy(data)
            wrong_metric['metrics']['total_overflow']=999
            mutants['incorrect_overflow']=wrong_metric

            wrong_objective=copy.deepcopy(data)
            wrong_objective['metrics']['objective']=999
            mutants['incorrect_objective']=wrong_objective

            malformed=copy.deepcopy(data)
            malformed['nets'][0]['edges']='not-an-array'
            mutants['malformed_edges']=malformed

            malformed_success=copy.deepcopy(data)
            malformed_success['success']='yes'
            mutants['malformed_success']=malformed_success

            results={}
            for name,mutant in mutants.items():
                p=d/(name+'.json'); p.write_text(json.dumps(mutant))
                try:
                    result=validate(str(self.layout),str(self.config),str(p))
                except Exception as exc:
                    result={'success':False,'errors':['parser rejection: '+str(exc)]}
                results[name]=result
            return results

    def test_semantic_negative_controls(self):
        results=self.run_mutants()
        for name,result in results.items():
            self.assertFalse(result['success'],(name,result))

    def test_malformed_config_duplicates_and_overflow_are_rejected(self):
        bad_configs=[
            'LAYERS 1\nLAYERS 1\nDIRECTION 0 horizontal\nMODE hard\n',
            'LAYERS 1\nDIRECTION 0 horizontal\nMODE hard\nMODE soft\n',
            'LAYERS 1\nDIRECTION 0 horizontal\nMODE hard\nEDGE 0 0 0 0 0 1 1 extra\n',
            'LAYERS 1\nDIRECTION 0 horizontal\nMODE hard\nEDGE 0 0 0 0 0 1 1\nEDGE 0 0 1 0 0 0 2\n',
            'LAYERS 1\nDIRECTION 0 horizontal\nMODE hard\nPLANAR_HORIZONTAL_COST 1000000000001\n',
        ]
        for i,text in enumerate(bad_configs):
            with tempfile.TemporaryDirectory(dir=str(ROOT/'build')) as td:
                p=Path(td)/('bad'+str(i)+'.cfg'); p.write_text(text)
                proc=subprocess.run([str(ROOT/'router'),'--physical-routing','--physical-config',str(p),'--input',str(self.layout),'--output',str(Path(td)/'bad.json'),'--algorithm','dijkstra'],capture_output=True,text=True)
                self.assertEqual(proc.returncode,1,(i,proc.stdout,proc.stderr))


if __name__=='__main__':
    unittest.main()
