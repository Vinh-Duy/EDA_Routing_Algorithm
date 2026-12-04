import json, os, signal, subprocess, sys, tempfile, time, unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]


class PhaseEProcessControlTests(unittest.TestCase):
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

    def test_sigkill_runner_is_recovered_by_verified_session_on_resume(self):
        with tempfile.TemporaryDirectory(dir=str(ROOT/'build')) as td:
            d=Path(td); manifest,ledger,fake=self.make_manifest(d,'sigkill')
            runner=subprocess.Popen([sys.executable,str(ROOT/'benchmarks/phase_e_runner.py'),'--manifest',str(manifest),'--ledger',str(ledger),'--router',str(fake),'--timeout','30'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
            deadline=time.monotonic()+5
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
