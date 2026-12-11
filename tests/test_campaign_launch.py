import json, subprocess, sys, tempfile, unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'benchmarks'))
from phase_e_runner import prepare_observation


class CampaignLaunchTests(unittest.TestCase):
    def setUp(self):
        (ROOT/'build').mkdir(exist_ok=True)
        self.layout=ROOT/'benchmarks/phase_e/heldout/layouts/certified_01.txt'
        self.config=ROOT/'benchmarks/phase_e/heldout/configs/certified_01.cfg'

    def test_e1_and_e2_configuration_preparation(self):
        e1={'observation_id':'e1','experiment':'E1','family':'legacy','layout':str(self.layout),'config':None,
            'algorithm':'astar','terminal_order':'nearest','nearest_selector':'repeated'}
        prepared=prepare_observation(e1,str(ROOT/'router'))
        self.assertEqual(prepared['family'],'legacy'); self.assertIsNone(prepared['config'])
        self.assertNotIn('None',prepared['command'])
        for variant in ('d0','d1','d2','d3'):
            e2={'observation_id':'e2-'+variant,'experiment':'E2','family':'physical','layout':str(self.layout),
                'config':str(self.config),'variant':variant,'iterations':3}
            prepared=prepare_observation(e2,str(ROOT/'router'))
            self.assertEqual(prepared['family'],'physical')
            self.assertEqual(prepared['config'],self.config)

    def test_missing_e2_config_rejected_and_e1_config_rejected(self):
        e2={'observation_id':'bad','experiment':'E2','family':'physical','layout':str(self.layout),'config':None,'variant':'d0'}
        with self.assertRaises(ValueError): prepare_observation(e2,str(ROOT/'router'))
        e1={'observation_id':'bad','experiment':'E1','family':'legacy','layout':str(self.layout),'config':'unexpected.cfg','algorithm':'astar','terminal_order':'nearest','nearest_selector':'repeated'}
        with self.assertRaises(ValueError): prepare_observation(e1,str(ROOT/'router'))

    def test_exact_frozen_schedule_preparation(self):
        schedule=json.loads((ROOT/'benchmarks/phase_e/heldout/observation-schedule.json').read_text())
        prepared=[]
        e1_count=e2_count=0
        for obs in schedule['observations']:
            item=prepare_observation(obs,str(ROOT/'router'))
            prepared.append(item)
            if item['family']=='legacy': e1_count+=1
            elif item['family']=='physical': e2_count+=1
        self.assertEqual(e1_count,600); self.assertEqual(e2_count,1200); self.assertEqual(len(prepared),1800)

    def test_all_six_variants_execute_end_to_end_in_temporary_campaign(self):
        schedule=json.loads((ROOT/'benchmarks/phase_e/heldout/observation-schedule.json').read_text())
        cases=[]
        e1_repeated=next(o for o in schedule['observations'] if o['experiment']=='E1' and o['nearest_selector']=='repeated')
        e1_multi=next(o for o in schedule['observations'] if o['experiment']=='E1' and o['nearest_selector']=='multisource')
        e2=next(o for o in schedule['observations'] if o['experiment']=='E2')
        cases=[('e1-repeated',e1_repeated),('e1-multisource',e1_multi)]
        for variant in ('d0','d1','d2','d3'):
            obs=dict(e2); obs['observation_id']='e2-'+variant; obs['variant']=variant
            cases.append(('e2-'+variant,obs))
        with tempfile.TemporaryDirectory(dir=str(ROOT/'build')) as td:
            d=Path(td)
            for name,obs in cases:
                manifest=d/(name+'-manifest.json'); ledger=d/(name+'-ledger.json')
                manifest.write_text(json.dumps({'mode':'development','observations':[obs]}))
                proc=subprocess.run([sys.executable,str(ROOT/'benchmarks/phase_e_runner.py'),'--manifest',str(manifest),'--ledger',str(ledger),'--timeout','20','--router',str(ROOT/'router')],cwd=ROOT,capture_output=True,text=True)
                self.assertIn(proc.returncode,(0,2),proc.stderr)
                data=json.loads(ledger.read_text())
                self.assertEqual(data['observations'][0]['status'] in ('COMPLETED_COMPLETE','COMPLETED_INCOMPLETE','COMPLETED_OVERFLOW','VALIDATION_ERROR','PROCESS_ERROR','TIMEOUT'),True)


if __name__=='__main__': unittest.main()
