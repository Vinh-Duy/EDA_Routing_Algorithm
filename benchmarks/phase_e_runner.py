#!/usr/bin/env python3
import argparse, fcntl, hashlib, json, os, shlex, signal, subprocess, sys, tempfile, time
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]


def sha(path):
    h=hashlib.sha256()
    with open(path,'rb') as f:
        for chunk in iter(lambda:f.read(65536),b''): h.update(chunk)
    return h.hexdigest()


def atomic_json(path,data):
    path=Path(path); path.parent.mkdir(parents=True,exist_ok=True)
    fd,tmp=tempfile.mkstemp(prefix='.ledger-',dir=str(path.parent))
    try:
        with os.fdopen(fd,'w') as f:
            json.dump(data,f,indent=2,sort_keys=True); f.flush(); os.fsync(f.fileno())
        os.replace(tmp,path)
        dir_fd=os.open(str(path.parent),os.O_RDONLY)
        try: os.fsync(dir_fd)
        finally: os.close(dir_fd)
    except Exception:
        try: os.unlink(tmp)
        except FileNotFoundError: pass
        raise


TERMINAL={"COMPLETED","COMPLETED_COMPLETE","COMPLETED_INCOMPLETE","COMPLETED_OVERFLOW","TIMEOUT","PROCESS_ERROR","INVALID_RESULT","VALIDATION_ERROR","INFRASTRUCTURE_ERROR","INTERRUPTED","MISSING_OUTPUT"}


def reconcile(ledger_path,manifest_path,manifest):
    if not ledger_path.exists():
        records=[{"observation_id":o['observation_id'],"case_id":o.get('case_id'),"variant":o.get('variant'),"status":"PENDING","attempts":[]} for o in manifest['observations']]
        ledger={"protocol_version":manifest.get('protocol_version','development-v1'),"manifest_sha256":sha(manifest_path),"observations":records}
        atomic_json(ledger_path,ledger)
    else:
        ledger=json.load(open(ledger_path))
        if ledger.get('manifest_sha256')!=sha(manifest_path): raise SystemExit('resume bundle mismatch: manifest changed')
    schedule={r['observation_id']:r for r in ledger['observations']}
    ids=[o['observation_id'] for o in manifest['observations']]
    if len(schedule)!=len(ledger['observations']) or set(ids)!=set(schedule) or len(ids)!=len(set(ids)):
        raise SystemExit('resume bundle mismatch: observation schedule changed or duplicated')
    return ledger


def validate_output(layout,config,out,family="physical",timeout=30.0,ledger_path=None,ledger=None,attempt_record=None):
    validator='validate_legacy_output.py' if family=='legacy' else 'validate_physical.py'
    command=[sys.executable,str(ROOT/'benchmarks'/validator),str(layout),str(config),str(out)] if family=='physical' else [sys.executable,str(ROOT/'benchmarks'/validator),str(layout),str(out)]
    override=os.environ.get('EDA_VALIDATOR_COMMAND')
    if override:
        command=shlex.split(override)+[str(layout),str(config),str(out)] if family=='physical' else shlex.split(override)+[str(layout),str(out)]
    proc=subprocess.Popen(command,cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,start_new_session=True)
    if attempt_record is not None:
        attempt_record['validator_pid']=proc.pid
        attempt_record['validator_pgid']=proc.pid
        attempt_record['validator_command']=command
        if ledger_path is not None and ledger is not None:
            atomic_json(ledger_path,ledger)
    try:
        stdout,stderr=proc.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        try: os.killpg(proc.pid,signal.SIGTERM)
        except ProcessLookupError: pass
        end=time.monotonic()+0.5
        while proc.poll() is None and time.monotonic()<end: time.sleep(0.02)
        if proc.poll() is None:
            try: os.killpg(proc.pid,signal.SIGKILL)
            except ProcessLookupError: pass
        proc.wait(timeout=2)
        return False,'validator_timeout'
    except KeyboardInterrupt:
        try: os.killpg(proc.pid,signal.SIGTERM)
        except ProcessLookupError: pass
        end=time.monotonic()+0.5
        while proc.poll() is None and time.monotonic()<end: time.sleep(0.02)
        if proc.poll() is None:
            try: os.killpg(proc.pid,signal.SIGKILL)
            except ProcessLookupError: pass
        proc.wait(timeout=2)
        if attempt_record is not None:
            attempt_record['validator_status']='INTERRUPTED'
            if ledger_path is not None and ledger is not None:
                atomic_json(ledger_path,ledger)
        raise
    if proc.returncode not in (0,2): return False,'validator_process_error:'+stderr.strip()[:200]
    try:
        result=json.loads(stdout)
        return bool(result.get('success')),stdout.strip()
    except Exception:
        return False,'malformed_validator_output'


def terminate_group(proc):
    if proc.poll() is not None: return
    try: os.killpg(proc.pid,signal.SIGTERM)
    except ProcessLookupError: return
    end=time.monotonic()+0.5
    while proc.poll() is None and time.monotonic()<end: time.sleep(0.02)
    if proc.poll() is None:
        try: os.killpg(proc.pid,signal.SIGKILL)
        except ProcessLookupError: pass
    proc.wait(timeout=2)


def process_group_matches(pid,expected_command):
    if pid is None or pid <= 1: return False
    try:
        out=subprocess.run(['ps','-o','pid=','-o','pgid=','-o','command=','-p',str(pid)],capture_output=True,text=True,timeout=1)
        line=out.stdout.strip()
        if not line: return False
        parts=line.split(None,2)
        if len(parts)<3: return False
        observed_pid=int(parts[0]); observed_pgid=int(parts[1]); command=parts[2]
        if observed_pid!=pid or observed_pgid!=pid: return False
        return all(str(part) in command for part in expected_command)
    except Exception:
        return False


def recover_running_attempt(rec):
    for attempt in reversed(rec.setdefault('attempts',[])):
        if attempt.get('status')!='RUNNING': continue
        for pid_key,command_key in (('validator_pid','validator_command'),('router_pid','command')):
            pid=attempt.get(pid_key); command=attempt.get(command_key)
            if process_group_matches(pid,command):
                try: os.killpg(pid,signal.SIGTERM)
                except ProcessLookupError:
                    pass
                end=time.monotonic()+0.5
                while process_group_matches(pid,command) and time.monotonic()<end:
                    time.sleep(0.02)
                if process_group_matches(pid,command):
                    try: os.killpg(pid,signal.SIGKILL)
                    except ProcessLookupError:
                        pass
        attempt['status']='INTERRUPTED'; attempt['recovered_after_runner_death']=True
    rec['status']='INTERRUPTED'


def prepare_observation(obs,router_default):
    if not isinstance(obs,dict): raise ValueError('observation must be an object')
    oid=obs.get('observation_id')
    if not isinstance(oid,str) or not oid: raise ValueError('missing observation_id')
    layout_value=obs.get('layout')
    if not isinstance(layout_value,str) or not layout_value: raise ValueError('missing layout')
    raw_layout=Path(layout_value)
    layout=raw_layout if raw_layout.is_absolute() else ROOT/raw_layout
    if not layout.is_file(): raise FileNotFoundError('layout not found: '+str(layout))

    family=obs.get('family')
    experiment=obs.get('experiment')
    if experiment=='E1' or family=='legacy':
        family='legacy'
        if obs.get('config') is not None:
            raise ValueError('E1 legacy observation must have config null')
        config=None
        algorithm=obs.get('algorithm','astar')
        terminal_order=obs.get('terminal_order','nearest')
        selector=obs.get('nearest_selector','repeated')
        if algorithm not in ('astar','dijkstra','bfs'): raise ValueError('invalid E1 algorithm')
        if terminal_order not in ('input','nearest'): raise ValueError('invalid E1 terminal order')
        if selector not in ('repeated','multisource'): raise ValueError('invalid E1 selector')
        command=[router_default,'--input',str(layout),'--algorithm',algorithm,
                 '--terminal-order',terminal_order,'--nearest-selector',selector,
                 '--output','{out}','--max-iterations',str(obs.get('iterations',1))]
        validator='validate_legacy_output.py'
    elif experiment=='E2' or family=='physical':
        family='physical'
        config_value=obs.get('config')
        if not isinstance(config_value,str) or not config_value:
            raise ValueError('E2 physical observation requires config')
        raw_config=Path(config_value)
        config=raw_config if raw_config.is_absolute() else ROOT/raw_config
        if not config.is_file(): raise FileNotFoundError('config not found: '+str(config))
        variant=obs.get('variant')
        if variant not in ('d0','d1','d2','d3'): raise ValueError('invalid E2 variant')
        iterations=obs.get('iterations',3)
        if isinstance(iterations,bool) or not isinstance(iterations,int) or iterations<1:
            raise ValueError('invalid E2 iterations')
        command=[router_default,'--physical-routing','--physical-config',str(config),
                 '--algorithm','dijkstra','--congestion',variant,
                 '--congestion-max-iterations',str(iterations),
                 '--input',str(layout),'--output','{out}']
        validator='validate_physical.py'
    else:
        raise ValueError('unknown experiment/family')
    return {'id':oid,'family':family,'layout':layout,'config':config,'validator':validator,'command':command}


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--manifest',required=True)
    parser.add_argument('--ledger',required=True)
    parser.add_argument('--lock',default=None)
    parser.add_argument('--dry-run',action='store_true')
    parser.add_argument('--timeout',type=float,default=30.0)
    parser.add_argument('--resume',action='store_true')
    parser.add_argument('--scored',action='store_true')
    parser.add_argument('--authorization')
    parser.add_argument('--campaign')
    parser.add_argument('--router',default=str(ROOT/'router'))
    args=parser.parse_args()
    manifest_path=Path(args.manifest).resolve(); ledger_path=Path(args.ledger).resolve()
    manifest=json.load(open(manifest_path))
    if manifest.get('mode')=='scored' or (args.scored and 'observations' in manifest):
        if os.environ.get('EDA_VALIDATOR_COMMAND'): raise SystemExit('refusing: validator override is not allowed for scored execution')
        if not args.scored or not args.authorization or not args.campaign: raise SystemExit('refusing: scored execution requires campaign and explicit authorization')
        auth=json.load(open(args.authorization)); campaign=json.load(open(args.campaign))
        base={k:v for k,v in manifest.items() if k!='campaign_fingerprint'}
        import importlib.util
        spec=importlib.util.spec_from_file_location('auth',ROOT/'benchmarks/scored_authorization.py')
        mod=importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
        expected=mod.campaign_fingerprint(campaign)
        if auth.get('campaign_fingerprint')!=expected or auth.get('approved') is not True:
            raise SystemExit('refusing: scored authorization does not match campaign fingerprint')
        if campaign.get('schedule_sha256')!=sha(manifest_path): raise SystemExit('refusing: schedule fingerprint mismatch')
        if campaign.get('ledger_sha256')!=sha(ledger_path): raise SystemExit('refusing: ledger fingerprint mismatch')
        if campaign.get('physical_validator_sha256')!=sha(ROOT/'benchmarks/validate_physical.py'):
            raise SystemExit('refusing: physical validator fingerprint mismatch')
        if campaign.get('legacy_validator_sha256')!=sha(ROOT/'benchmarks/validate_legacy_output.py'):
            raise SystemExit('refusing: legacy validator fingerprint mismatch')
        if campaign.get('executable_sha256')!='NOT_BUILT' and campaign.get('executable_sha256')!=sha(args.router):
            raise SystemExit('refusing: executable fingerprint mismatch')
    elif manifest.get('mode')!='development':
        raise SystemExit('refusing: unknown manifest mode')
    observations=manifest.get('observations')
    if not isinstance(observations,list): raise SystemExit('invalid observations')
    observation_ids=[o.get('observation_id') for o in observations]
    if any(not oid or not isinstance(oid,str) for oid in observation_ids) or len(observation_ids)!=len(set(observation_ids)):
        raise SystemExit('duplicate or missing observation_id')
    lock_path=Path(args.lock or str(ledger_path)+'.lock'); lock_path.parent.mkdir(parents=True,exist_ok=True)
    with open(lock_path,'a+') as lock:
        try: fcntl.flock(lock.fileno(),fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BlockingIOError: raise SystemExit('campaign lock busy')
        ledger=reconcile(ledger_path,manifest_path,manifest)
        by_id={r['observation_id']:r for r in ledger['observations']}
        campaign_cancelled=False
        fatal_stop=False
        systemic_failure_reason=''

        def cancel_campaign(signum,frame):
            nonlocal campaign_cancelled
            campaign_cancelled=True
            raise KeyboardInterrupt

        signal.signal(signal.SIGINT,cancel_campaign)
        signal.signal(signal.SIGTERM,cancel_campaign)
        for obs in observations:
            oid=obs['observation_id']; rec=by_id[oid]
            if rec['status']=='RUNNING':
                recover_running_attempt(rec)
                atomic_json(ledger_path,ledger)
            if rec['status'] in TERMINAL: continue
            try:
                prepared=prepare_observation(obs,args.router)
            except Exception as exc:
                rec['status']='INFRASTRUCTURE_ERROR'; rec.setdefault('attempts',[]).append({'status':'MISSING_INPUT','error':type(exc).__name__+':'+str(exc)}); atomic_json(ledger_path,ledger); continue
            layout=prepared['layout']; config=prepared['config']; family=prepared['family']; validator=prepared['validator']
            if args.dry_run:
                rec['status']='PENDING'; rec.setdefault('attempts',[]).append({'status':'DRY_RUN_PENDING'}); atomic_json(ledger_path,ledger); continue
            out_dir=ledger_path.parent/'attempts'/oid; out_dir.mkdir(parents=True,exist_ok=True)
            attempt=len(rec.setdefault('attempts',[]))+1
            out=out_dir/f'attempt-{attempt}.json'
            if out.exists(): raise SystemExit('refusing to overwrite existing attempt artifact')
            rec['status']='RUNNING'
            attempt_record={'attempt':attempt,'status':'RUNNING','layout_sha256':sha(layout)}
            if config is not None: attempt_record['config_sha256']=sha(config)
            rec['attempts'].append(attempt_record); atomic_json(ledger_path,ledger)
            command=[str(out) if token=='{out}' else token for token in prepared['command']]
            attempt_record['command']=command
            started=time.perf_counter_ns(); proc=None
            try:
                proc=subprocess.Popen(command,cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,start_new_session=True)
                attempt_record['router_pid']=proc.pid
                attempt_record['router_pgid']=proc.pid
                atomic_json(ledger_path,ledger)
                try:
                    stdout,stderr=proc.communicate(timeout=args.timeout)
                    elapsed=(time.perf_counter_ns()-started)/1e6
                    attempt_record.update({'wall_ms':elapsed,'process_exit':proc.returncode,'stdout':stdout[-4000:],'stderr':stderr[-4000:]})
                    if proc.returncode not in (0,2):
                        rec['status']='PROCESS_ERROR'; attempt_record['status']='PROCESS_ERROR'
                        if proc.returncode==1 or 'ERROR:' in stderr:
                            fatal_stop=True
                            systemic_failure_reason='systemic parser/config/process failure'
                            attempt_record['systemic_parser_or_config_failure']=True
                    elif not out.exists(): rec['status']='MISSING_OUTPUT'; attempt_record['status']='MISSING_OUTPUT'
                    else:
                        try:
                            data=json.loads(out.read_text())
                            attempt_record['validation_stage']='started'
                            atomic_json(ledger_path,ledger)
                            valid,detail=validate_output(layout,config,out,obs.get('family','physical'),args.timeout,ledger_path,ledger,attempt_record)
                            attempt_record['result_sha256']=sha(out); attempt_record['validator_detail']=detail
                            attempt_record['validator_valid']=valid
                            if detail.startswith(('validator_process_error','validator_timeout','malformed_validator_output')):
                                fatal_stop=True
                                systemic_failure_reason='systemic validator failure'
                                attempt_record['systemic_validator_failure']=True
                                rec['status']='VALIDATION_ERROR'; attempt_record['status']='VALIDATION_ERROR'
                            if not valid:
                                detail_json=None
                                try: detail_json=json.loads(detail)
                                except Exception: detail_json=None
                                if detail_json is not None and not detail_json.get('errors'):
                                    unrouted=detail_json.get('metrics',{}).get('unrouted_nets',0)
                                    overflow=detail_json.get('metrics',{}).get('total_overflow',0)
                                    if unrouted>0:
                                        rec['status']='COMPLETED_INCOMPLETE'; attempt_record['status']='COMPLETED_INCOMPLETE'
                                        attempt_record['success']=False
                                    elif overflow>0:
                                        rec['status']='COMPLETED_OVERFLOW'; attempt_record['status']='COMPLETED_OVERFLOW'
                                        attempt_record['success']=True
                                    else:
                                        rec['status']='VALIDATION_ERROR'; attempt_record['status']='VALIDATION_ERROR'
                                else:
                                    rec['status']='VALIDATION_ERROR'; attempt_record['status']='VALIDATION_ERROR'
                            elif isinstance(data.get('success'),bool):
                                rec['status']='COMPLETED_COMPLETE'; attempt_record['status']='COMPLETED_COMPLETE'; attempt_record['success']=data['success']
                            else:
                                rec['status']='INVALID_RESULT'; attempt_record['status']='INVALID_RESULT'
                        except Exception as exc:
                            rec['status']='INVALID_RESULT'; attempt_record['status']='INVALID_RESULT'
                            attempt_record['validation_exception']=type(exc).__name__+':'+str(exc)
                except subprocess.TimeoutExpired:
                    terminate_group(proc)
                    elapsed=(time.perf_counter_ns()-started)/1e6
                    rec['status']='TIMEOUT'; attempt_record['status']='TIMEOUT'; attempt_record['wall_ms']=elapsed
            except KeyboardInterrupt:
                if proc is not None: terminate_group(proc)
                rec['status']='INTERRUPTED'; attempt_record['status']='INTERRUPTED'
                campaign_cancelled=True
            except Exception as exc:
                if proc is not None: terminate_group(proc)
                rec['status']='INFRASTRUCTURE_ERROR'; attempt_record['status']='INFRASTRUCTURE_ERROR'; attempt_record['error']=type(exc).__name__
            atomic_json(ledger_path,ledger)
            if campaign_cancelled:
                print(json.dumps({'mode':'cancelled','termination_reason':'campaign signal cancellation','ledger':str(ledger_path),'observations':len(ledger['observations'])},sort_keys=True))
                break
            if fatal_stop:
                print(json.dumps({'mode':'fatal_stop','termination_reason':systemic_failure_reason,'ledger':str(ledger_path),'observations':len(ledger['observations'])},sort_keys=True))
                break
    print(json.dumps({'mode':'development','ledger':str(ledger_path),'observations':len(ledger['observations'])},sort_keys=True))

if __name__=='__main__': main()
