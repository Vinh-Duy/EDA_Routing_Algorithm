import json, os, signal, subprocess, sys, tempfile, time, unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]


class ProcessControlTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        (ROOT/'build').mkdir(exist_ok=True)

    def make_manifest(self,d,name='process'):
        layout=d/'layout.txt'; layout.write_text('1 3\nS1 . T1\n')
        config=d/'config.cfg'; config.write_text('LAYERS 1\nDIRECTION 0 horizontal\nMODE hard\n')
        fake=d/'fake_router.py'
        fake.write_text("#!/usr/bin/env python3\nimport os,subprocess,sys,time\nopen(sys.argv[-1]+'.pid','w').write(str(os.getpid())+'\\n')\nsubprocess.Popen([sys.executable,'-c','import time; time.sleep(30)'])\ntime.sleep(30)\n")
        fake.chmod(0o755)
        manifest=d/'manifest.json'
        manifest.write_text(json.dumps({'mode':'development','observations':[{'observation_id':name,'case_id':name,'family':'physical','variant':'d0','layout':str(layout),'config':str(config),'iterations':1}]}))
        ledger=d/'ledger.json'; return manifest,ledger,fake

    def test_sigint_router_running_marks_interrupted_and_cleans_group(self):
        with tempfile.TemporaryDirectory(dir=str(ROOT/'build')) as td:
            d=Path(td); manifest,ledger,fake=self.make_manifest(d,'sigint')
            runner=subprocess.Popen([sys.executable,str(ROOT/'benchmarks/phase_e_runner.py'),'--manifest',str(manifest),'--ledger',str(ledger),'--router',str(fake),'--timeout','30'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
            deadline=time.monotonic()+3
            while time.monotonic()<deadline:
                if ledger.exists():
                    data=json.loads(ledger.read_text())
                    if data['observations'][0]['status']=='RUNNING': break
                time.sleep(0.02)
            runner.send_signal(signal.SIGINT)
            stdout,stderr=runner.communicate(timeout=5)
            data=json.loads(ledger.read_text())
            attempt=data['observations'][0]['attempts'][-1]
            self.assertEqual(data['observations'][0]['status'],'INTERRUPTED')
            self.assertEqual(attempt['status'],'INTERRUPTED')
            pid=attempt.get('router_pid')
            if pid:
                probe=subprocess.run(['ps','-o','pid=','-p',str(pid)],capture_output=True,text=True)
                self.assertNotIn(str(pid),probe.stdout)

    def test_sigint_during_validator_cleans_process_and_marks_interrupted(self):
        with tempfile.TemporaryDirectory(prefix='eda-val-sigint-',dir='/tmp') as td:
            d=Path(td)
            layout=d/'layout.txt'; layout.write_text('1 3\nS1 . T1\n')
            config=d/'config.cfg'; config.write_text('LAYERS 1\nDIRECTION 0 horizontal\nMODE hard\n')
            router=d/'fast_router.py'
            router.write_text("#!/usr/bin/env python3\nimport json,sys\nout=sys.argv[sys.argv.index('--output')+1]\njson.dump({'schema_version':4,'routing_mode':'physical_capacity','mode':'hard','success':True,'nets':[{'name':'Net1','routed':True,'edges':[[{'z':0,'x':0,'y':0},{'z':0,'x':0,'y':1}],[{'z':0,'x':0,'y':1},{'z':0,'x':0,'y':2}]]}],'metrics':{'wirelength':2,'via_count':0,'objective':2,'total_overflow':0,'max_overflow':0,'unrouted_nets':0}},open(out,'w'))\n")
            router.chmod(0o755)
            validator=d/'slow_validator.py'
            validator.write_text("#!/usr/bin/env python3\nimport os,sys,time\nout=sys.argv[-1]\nopen(out+'.validator.pid','w').write(str(os.getpid()))\ntime.sleep(30)\n")
            validator.chmod(0o755)
            manifest=d/'manifest.json'; manifest.write_text(json.dumps({'mode':'development','observations':[{'observation_id':'validator-sigint','case_id':'validator-sigint','family':'physical','variant':'d0','layout':str(layout),'config':str(config),'iterations':1}]}))
            ledger=d/'ledger.json'
            env=os.environ.copy(); env['EDA_VALIDATOR_COMMAND']=str(validator)
            runner=subprocess.Popen([sys.executable,str(ROOT/'benchmarks/phase_e_runner.py'),'--manifest',str(manifest),'--ledger',str(ledger),'--router',str(router),'--timeout','30'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
            deadline=time.monotonic()+15; validator_pid=None
            while time.monotonic()<deadline:
                if ledger.exists():
                    data=json.loads(ledger.read_text())
                    attempts=data['observations'][0].get('attempts',[])
                    if attempts:
                        validator_pid=attempts[-1].get('validator_pid')
                        if validator_pid: break
                time.sleep(0.02)
            if validator_pid is None:
                data=json.loads(ledger.read_text()) if ledger.exists() else None
                if runner.poll() is None:
                    runner.send_signal(signal.SIGINT)
                    runner.communicate(timeout=5)
                self.fail('validator did not become active: '+repr(data))
            runner.send_signal(signal.SIGINT)
            runner.communicate(timeout=5)
            data=json.loads(ledger.read_text())
            attempt=data['observations'][0]['attempts'][-1]
            self.assertEqual(data['observations'][0]['status'],'INTERRUPTED')
            self.assertEqual(attempt['status'],'INTERRUPTED')
            self.assertEqual(attempt.get('validator_status'),'INTERRUPTED')
            probe=subprocess.run(['ps','-o','pid=','-p',str(validator_pid)],capture_output=True,text=True)
            self.assertNotIn(str(validator_pid),probe.stdout)

    def test_validator_process_error_stops_before_second_observation(self):
        with tempfile.TemporaryDirectory(prefix='eda-fail-fast-',dir='/tmp') as td:
            d=Path(td)
            layout=d/'layout.txt'; layout.write_text('1 3\nS1 . T1\n')
            config=d/'config.cfg'; config.write_text('LAYERS 1\nDIRECTION 0 horizontal\nMODE hard\n')
            router=d/'fast_router.py'
            router.write_text("#!/usr/bin/env python3\nimport json,sys\nout=sys.argv[sys.argv.index('--output')+1]\njson.dump({'routing_mode':'physical_capacity','mode':'hard','success':True,'nets':[],'metrics':{'wirelength':0,'via_count':0,'objective':0,'total_overflow':0,'max_overflow':0,'unrouted_nets':0}},open(out,'w'))\n")
            router.chmod(0o755)
            failing=d/'failing_validator.py'
            failing.write_text("#!/usr/bin/env python3\nimport sys\nprint('broken validator',file=sys.stderr)\nsys.exit(1)\n")
            failing.chmod(0o755)
            manifest=d/'manifest.json'; manifest.write_text(json.dumps({'mode':'development','observations':[{'observation_id':'fail-first','case_id':'x','experiment':'E2','family':'physical','variant':'d0','layout':str(layout),'config':str(config),'iterations':1},{'observation_id':'must-not-launch','case_id':'y','experiment':'E2','family':'physical','variant':'d1','layout':str(layout),'config':str(config),'iterations':1}]}))
            ledger=d/'ledger.json'; env=os.environ.copy(); env['EDA_VALIDATOR_COMMAND']=str(failing)
            proc=subprocess.run([sys.executable,str(ROOT/'benchmarks/phase_e_runner.py'),'--manifest',str(manifest),'--ledger',str(ledger),'--router',str(router),'--timeout','30'],cwd=ROOT,capture_output=True,text=True,env=env,timeout=30)
            data=json.loads(ledger.read_text())
            self.assertEqual(data['observations'][0]['status'],'VALIDATION_ERROR')
            self.assertEqual(data['observations'][1]['status'],'PENDING')

    def test_sigkill_during_validator_is_recovered_on_resume(self):
        with tempfile.TemporaryDirectory(prefix='eda-val-sigkill-',dir='/tmp') as td:
            d=Path(td)
            layout=d/'layout.txt'; layout.write_text('1 3\nS1 . T1\n')
            config=d/'config.cfg'; config.write_text('LAYERS 1\nDIRECTION 0 horizontal\nMODE hard\n')
            router=d/'fast_router.py'
            router.write_text("#!/usr/bin/env python3\nimport json,sys\nout=sys.argv[sys.argv.index('--output')+1]\njson.dump({'schema_version':4,'routing_mode':'physical_capacity','mode':'hard','success':True,'nets':[],'metrics':{'wirelength':2,'via_count':0,'objective':2,'total_overflow':0,'max_overflow':0,'unrouted_nets':0}},open(out,'w'))\n")
            router.chmod(0o755)
            validator=d/'slow_validator.py'
            validator.write_text("#!/usr/bin/env python3\nimport os,sys,time\nout=sys.argv[-1]\nopen(out+'.validator.pid','w').write(str(os.getpid()))\ntime.sleep(30)\n")
            validator.chmod(0o755)
            manifest=d/'manifest.json'; manifest.write_text(json.dumps({'mode':'development','observations':[{'observation_id':'validator-sigkill','case_id':'validator-sigkill','family':'physical','variant':'d0','layout':str(layout),'config':str(config),'iterations':1}]}))
            ledger=d/'ledger.json'
            env=os.environ.copy(); env['EDA_VALIDATOR_COMMAND']=str(validator)
            runner=subprocess.Popen([sys.executable,str(ROOT/'benchmarks/phase_e_runner.py'),'--manifest',str(manifest),'--ledger',str(ledger),'--router',str(router),'--timeout','30'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
            deadline=time.monotonic()+15; validator_pid=None
            while time.monotonic()<deadline:
                if ledger.exists():
                    data=json.loads(ledger.read_text())
                    attempts=data['observations'][0].get('attempts',[])
                    if not attempts:
                        time.sleep(.02)
                        continue
                    attempt=attempts[-1]
                    validator_pid=attempt.get('validator_pid')
                    if validator_pid: break
                time.sleep(.02)
            self.assertIsNotNone(validator_pid,'validator did not become active')
            runner.kill(); runner.wait(timeout=5)
            probe=subprocess.run(['ps','-o','pid=','-p',str(validator_pid)],capture_output=True,text=True)
            self.assertIn(str(validator_pid),probe.stdout)
            resume=subprocess.run([sys.executable,str(ROOT/'benchmarks/phase_e_runner.py'),'--manifest',str(manifest),'--ledger',str(ledger),'--router',str(router),'--timeout','30','--resume'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,timeout=15,env=env)
            self.assertEqual(resume.returncode,0,resume.stderr)
            data=json.loads(ledger.read_text())
            attempt=data['observations'][0]['attempts'][-1]
            self.assertEqual(data['observations'][0]['status'],'INTERRUPTED')
            self.assertTrue(attempt.get('recovered_after_runner_death'))
            probe=subprocess.run(['ps','-o','pid=','-p',str(validator_pid)],capture_output=True,text=True)
            self.assertNotIn(str(validator_pid),probe.stdout)

    def test_sigkill_runner_is_recovered_by_verified_session_on_resume(self):
        with tempfile.TemporaryDirectory(dir=str(ROOT/'build')) as td:
            d=Path(td); manifest,ledger,fake=self.make_manifest(d,'sigkill')
            runner=subprocess.Popen([sys.executable,str(ROOT/'benchmarks/phase_e_runner.py'),'--manifest',str(manifest),'--ledger',str(ledger),'--router',str(fake),'--timeout','30'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
            deadline=time.monotonic()+15
            router_pid=None
            while time.monotonic()<deadline:
                if ledger.exists():
                    data=json.loads(ledger.read_text())
                    if data['observations'][0]['status']=='RUNNING':
                        attempt=data['observations'][0]['attempts'][-1]
                        router_pid=attempt.get('router_pid')
                        if router_pid: break
                time.sleep(0.02)
            self.assertIsNotNone(router_pid)
            runner.kill(); runner.wait(timeout=5)
            probe=subprocess.run(['ps','-o','pid=','-p',str(router_pid)],capture_output=True,text=True)
            self.assertIn(str(router_pid),probe.stdout)
            resume=subprocess.run([sys.executable,str(ROOT/'benchmarks/phase_e_runner.py'),'--manifest',str(manifest),'--ledger',str(ledger),'--router',str(fake),'--timeout','30','--resume'],cwd=ROOT,capture_output=True,text=True,timeout=5)
            self.assertEqual(resume.returncode,0,resume.stderr)
            data=json.loads(ledger.read_text())
            attempts=data['observations'][0]['attempts']
            self.assertEqual(attempts[0]['status'],'INTERRUPTED')
            self.assertTrue(attempts[0].get('recovered_after_runner_death'))
            probe=subprocess.run(['ps','-o','pid=','-p',str(router_pid)],capture_output=True,text=True)
            self.assertNotIn(str(router_pid),probe.stdout)


if __name__=='__main__': unittest.main()
