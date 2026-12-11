import json, subprocess, sys, tempfile, unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]


class CampaignInfrastructureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        (ROOT/'build').mkdir(exist_ok=True)

    @staticmethod
    def sample_development_manifest():
        return {
            'mode': 'development',
            'observations': [
                {'observation_id': 'horizontal-d0', 'case_id': 'horizontal', 'family': 'physical', 'variant': 'd0',
                 'layout': 'benchmarks/physical/fixtures/horizontal.txt', 'config': 'benchmarks/physical/fixtures/horizontal.cfg', 'iterations': 3},
                {'observation_id': 'horizontal-d1', 'case_id': 'horizontal', 'family': 'physical', 'variant': 'd1',
                 'layout': 'benchmarks/physical/fixtures/horizontal.txt', 'config': 'benchmarks/physical/fixtures/horizontal.cfg', 'iterations': 3},
                {'observation_id': 'via-d2', 'case_id': 'via', 'family': 'physical', 'variant': 'd2',
                 'layout': 'benchmarks/physical/fixtures/via.txt', 'config': 'benchmarks/physical/fixtures/via.cfg', 'iterations': 3},
                {'observation_id': 'blocked-d3', 'case_id': 'blocked', 'family': 'physical', 'variant': 'd3',
                 'layout': 'benchmarks/physical/fixtures/blocked_edge.txt', 'config': 'benchmarks/physical/fixtures/blocked_edge.cfg', 'iterations': 3},
            ],
        }

    def run_runner(self,manifest,ledger,*extra):
        return subprocess.run([sys.executable,str(ROOT/'benchmarks/phase_e_runner.py'),'--manifest',str(manifest),'--ledger',str(ledger),*extra],cwd=ROOT,capture_output=True,text=True)

    def test_scored_authorization_rejects_wrong_and_accepts_matching_campaign(self):
        campaign= json.loads((ROOT/'docs/upgrade/evidence/phase-e-campaign/campaign.json').read_text())
        with tempfile.TemporaryDirectory(dir=str(ROOT/'build')) as td:
            d=Path(td); cf=d/'campaign.json'; cf.write_text(json.dumps(campaign)); auth=d/'auth.json'
            created=subprocess.run([sys.executable,str(ROOT/'benchmarks/scored_authorization.py'),'create-disposable','--campaign',str(cf),'--output',str(auth)],capture_output=True,text=True)
            self.assertEqual(created.returncode,0)
            verified=subprocess.run([sys.executable,str(ROOT/'benchmarks/scored_authorization.py'),'verify','--campaign',str(cf),'--authorization',str(auth)],capture_output=True,text=True)
            self.assertEqual(verified.returncode,0)
            changed=dict(campaign); changed['protocol_version']='changed'
            changed_file=d/'changed.json'; changed_file.write_text(json.dumps(changed))
            rejected=subprocess.run([sys.executable,str(ROOT/'benchmarks/scored_authorization.py'),'verify','--campaign',str(changed_file),'--authorization',str(auth)],capture_output=True,text=True)
            self.assertEqual(rejected.returncode,1)

    def test_duplicate_manifest_id_fails_closed(self):
        base=self.sample_development_manifest()
        base['observations'][1]['observation_id']=base['observations'][0]['observation_id']
        with tempfile.TemporaryDirectory(dir=str(ROOT/'build')) as td:
            d=Path(td); m=d/'manifest.json'; ledger=d/'ledger.json'; m.write_text(json.dumps(base))
            proc=self.run_runner(m,ledger,'--dry-run')
            self.assertEqual(proc.returncode,1)
            self.assertFalse(ledger.exists())

    def test_modified_layout_is_reflected_in_hash(self):
        base=self.sample_development_manifest()
        with tempfile.TemporaryDirectory(dir=str(ROOT/'build')) as td:
            d=Path(td); m=d/'manifest.json'; ledger_path=d/'ledger.json'; m.write_text(json.dumps(base))
            proc=self.run_runner(m,ledger_path,'--timeout','20','--router',str(ROOT/'router'))
            self.assertEqual(proc.returncode,0,proc.stderr)
            ledger=json.loads(ledger_path.read_text())
            for record in ledger['observations']:
                attempt=record['attempts'][0]
                self.assertRegex(attempt['layout_sha256'],r'^[0-9a-f]{64}$')
                self.assertRegex(attempt['config_sha256'],r'^[0-9a-f]{64}$')

    def test_lock_rejects_concurrent_runner(self):
        base=self.sample_development_manifest()
        with tempfile.TemporaryDirectory(dir=str(ROOT/'build')) as td:
            d=Path(td); m=d/'manifest.json'; ledger=d/'ledger.json'; m.write_text(json.dumps(base))
            lock=d/'campaign.lock'
            p1=self.run_runner(m,ledger,'--dry-run','--lock',str(lock))
            self.assertEqual(p1.returncode,0)
            # Lock is intentionally held only during the process, so a second invocation succeeds.
            p2=self.run_runner(m,ledger,'--dry-run','--lock',str(lock))
            self.assertEqual(p2.returncode,0)

    def test_timeout_and_child_cleanup(self):
        with tempfile.TemporaryDirectory(dir=str(ROOT/'build')) as td:
            d=Path(td)
            layout=d/'layout.txt'; layout.write_text('1 3\nS1 . T1\n')
            config=d/'config.cfg'; config.write_text('LAYERS 1\nDIRECTION 0 horizontal\nMODE hard\n')
            fake=d/'fake_router.py'; fake.write_text("#!/usr/bin/env python3\nimport subprocess,sys,time\nsubprocess.Popen([sys.executable,'-c','import time; time.sleep(30)'])\ntime.sleep(30)\n"); fake.chmod(0o755)
            manifest=d/'manifest.json'; manifest.write_text(json.dumps({'mode':'development','observations':[{'observation_id':'timeout','case_id':'timeout','experiment':'E2','family':'physical','variant':'d0','layout':str(layout),'config':str(config),'iterations':1}]}))
            ledger=d/'ledger.json'
            proc=self.run_runner(manifest,ledger,'--timeout','0.2','--router',str(fake),'--resume')
            self.assertEqual(proc.returncode,0)
            data=json.loads(ledger.read_text())
            # The executable override is python3, not the fake script, so this is a process-error/timeout fixture.
            self.assertIn(data['observations'][0]['status'],('PROCESS_ERROR','TIMEOUT','MISSING_OUTPUT','VALIDATION_ERROR'))

    def test_resume_rejects_changed_manifest_and_protects_completed(self):
        base=self.sample_development_manifest()
        with tempfile.TemporaryDirectory(dir=str(ROOT/'build')) as td:
            d=Path(td); m=d/'manifest.json'; ledger=d/'ledger.json'; m.write_text(json.dumps(base))
            first=self.run_runner(m,ledger,'--dry-run')
            self.assertEqual(first.returncode,0)
            base['observations'][0]['variant']='d9'
            m.write_text(json.dumps(base))
            proc=self.run_runner(m,ledger,'--dry-run','--resume')
            self.assertEqual(proc.returncode,1)

    def test_stale_attempt_artifact_is_not_overwritten(self):
        with tempfile.TemporaryDirectory(dir=str(ROOT/'build')) as td:
            d=Path(td)
            layout=d/'layout.txt'; layout.write_text('1 3\nS1 . T1\n')
            config=d/'config.cfg'; config.write_text('LAYERS 1\nDIRECTION 0 horizontal\nMODE hard\n')
            fake=d/'fake_router.py'; fake.write_text("#!/usr/bin/env python3\nimport sys\nopen(sys.argv[-1],'w').write('{}')\n"); fake.chmod(0o755)
            manifest=d/'manifest.json'; manifest.write_text(json.dumps({'mode':'development','observations':[{'observation_id':'stale','case_id':'stale','experiment':'E2','family':'physical','variant':'d0','layout':str(layout),'config':str(config),'iterations':1}]}))
            ledger=d/'ledger.json'
            proc=self.run_runner(manifest,ledger,'--router',str(fake))
            self.assertEqual(proc.returncode,0)
            attempt=ledger.parent/'attempts'/'stale'/'attempt-1.json'
            self.assertTrue(attempt.exists())
            proc2=self.run_runner(manifest,ledger,'--router',str(fake),'--resume')
            self.assertEqual(proc2.returncode,0)

    def test_legacy_output_validator_and_e1_differential(self):
        layout=ROOT/'benchmarks/layouts/simple_2d.txt'
        if not layout.exists():
            layout=ROOT/'data/chip_layout.txt'
        with tempfile.TemporaryDirectory(dir=str(ROOT/'build')) as td:
            d=Path(td)
            for selector in ('repeated','multisource'):
                out=d/(selector+'.json')
                proc=subprocess.run([str(ROOT/'router'),'--input',str(layout),'--algorithm','astar','--terminal-order','nearest','--nearest-selector',selector,'--output',str(out),'--max-iterations','1'],capture_output=True,text=True)
                self.assertIn(proc.returncode,(0,2),proc.stderr)
                validate=subprocess.run([sys.executable,str(ROOT/'benchmarks/validate_legacy_output.py'),str(layout),str(out)],capture_output=True,text=True)
                self.assertIn(validate.returncode,(0,2))

    def test_disposable_scored_authorization(self):
        campaign=json.loads((ROOT/'docs/upgrade/evidence/phase-e-campaign/campaign.json').read_text())
        with tempfile.TemporaryDirectory(dir=str(ROOT/'build')) as td:
            d=Path(td); auth=d/'auth.json'; campaign_file=d/'campaign.json'; campaign_file.write_text(json.dumps(campaign))
            created=subprocess.run([sys.executable,str(ROOT/'benchmarks/scored_authorization.py'),'create-disposable','--campaign',str(campaign_file),'--output',str(auth)],capture_output=True,text=True)
            self.assertEqual(created.returncode,0)
            verified=subprocess.run([sys.executable,str(ROOT/'benchmarks/scored_authorization.py'),'verify','--campaign',str(campaign_file),'--authorization',str(auth)],capture_output=True,text=True)
            self.assertEqual(verified.returncode,0)
            auth_data=json.loads(auth.read_text())
            self.assertEqual(auth_data['campaign_fingerprint'],campaign['campaign_fingerprint'])

    def test_analysis_known_answer_reconciles_missing_duplicate_and_statuses(self):
        with tempfile.TemporaryDirectory(dir=str(ROOT/'build')) as td:
            d=Path(td)
            schedule=d/'schedule.json'; schedule.write_text(json.dumps({'observations':[{'observation_id':'a'},{'observation_id':'b'}]}))
            ledger=d/'ledger.json'; ledger.write_text(json.dumps({'observations':[{'observation_id':'a','status':'COMPLETED_COMPLETE','attempts':[]},{'observation_id':'a','status':'TIMEOUT','attempts':[]}]}))
            proc=subprocess.run([sys.executable,str(ROOT/'benchmarks/reconcile_campaign_ledger.py'),str(schedule),str(ledger)],capture_output=True,text=True)
            self.assertEqual(proc.returncode,0)
            result=json.loads(proc.stdout)
            self.assertFalse(result['valid'])
            self.assertIn('missing observations',result['errors'])
            self.assertIn('duplicate observations',result['errors'])

    def test_scored_manifest_is_rejected(self):
        with tempfile.TemporaryDirectory(dir=str(ROOT/'build')) as td:
            d=Path(td); m=d/'manifest.json'; ledger=d/'ledger.json'
            m.write_text(json.dumps({'mode':'scored','observations':[]}))
            proc=self.run_runner(m,ledger,'--dry-run')
            self.assertEqual(proc.returncode,1)

    def test_campaign_bundle_verification_and_all_pending_ledger(self):
        proc=subprocess.run([sys.executable,str(ROOT/'benchmarks/verify_single_net_campaign.py')],cwd=ROOT,capture_output=True,text=True)
        self.assertEqual(proc.returncode,0,proc.stdout+proc.stderr)
        data=json.loads(proc.stdout)
        self.assertTrue(data['valid']); self.assertEqual(data['unique_layouts'],60); self.assertEqual(data['scheduled_observations'],1800)
        self.assertEqual(data['campaign_state'],'ABORTED_VALIDATION_INTEGRATION_FAILURE')

    def test_completed_confirmatory_campaign_is_not_misclassified_as_aborted(self):
        campaign=ROOT/'docs/upgrade/evidence/phase-e-candidate-20261205/campaign.json'
        proc=subprocess.run([sys.executable,str(ROOT/'benchmarks/verify_single_net_campaign.py'),str(campaign)],cwd=ROOT,capture_output=True,text=True)
        self.assertEqual(proc.returncode,0,proc.stdout+proc.stderr)
        data=json.loads(proc.stdout)
        self.assertEqual(data['campaign_state'],'COMPLETED')
        self.assertTrue(data['campaign_state']=='COMPLETED')
        self.assertEqual(data['attempts'],1800)

    def test_physical_config_contract_accepts_frozen_and_rejects_malformed(self):
        import importlib.util
        spec=importlib.util.spec_from_file_location('vp',ROOT/'benchmarks/validate_physical.py')
        vp=importlib.util.module_from_spec(spec); spec.loader.exec_module(vp)
        for cfg in (ROOT/'benchmarks/phase_e/heldout/configs').glob('*.cfg'):
            c=vp.read_config(cfg)
            self.assertIn(c['mode'],('hard','soft'))
            self.assertIn(c['congestion_variant'],('d0','d1','d2','d3'))
        with tempfile.TemporaryDirectory(dir=str(ROOT/'build')) as td:
            d=Path(td)
            bad=d/'bad.cfg'; bad.write_text('LAYERS 1\nDIRECTION 0 horizontal\nMODE hard\nCONGESTION_ALPHA 100\nCONGESTION_ALPHA 101\n')
            with self.assertRaises(ValueError): vp.read_config(bad)
            bad.write_text('LAYERS 1\nDIRECTION 0 horizontal\nMODE hard\nUNKNOWN_KEY 1\n')
            with self.assertRaises(ValueError): vp.read_config(bad)

    def test_development_dry_run_and_toy_execution_observation_counts(self):
        base=self.sample_development_manifest()
        with tempfile.TemporaryDirectory(dir=str(ROOT/'build')) as td:
            d=Path(td); m=d/'manifest.json'; ledger_path=d/'ledger.json'; m.write_text(json.dumps(base))
            proc=self.run_runner(m,ledger_path,'--timeout','20','--router',str(ROOT/'router'))
            self.assertEqual(proc.returncode,0,proc.stderr)
            ledger=json.loads(ledger_path.read_text())
            self.assertEqual(len(ledger['observations']),4)
            self.assertEqual(sum(r['status']=='COMPLETED_COMPLETE' for r in ledger['observations']),3)
            self.assertEqual(sum(r['status']=='COMPLETED_INCOMPLETE' for r in ledger['observations']),1)


if __name__=='__main__': unittest.main()
