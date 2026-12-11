#!/usr/bin/env python3
import hashlib, json, subprocess, sys, tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'benchmarks/phase_e_multinet_replacement'
PARSER=ROOT/'build/multinet-layout-config-parser'


def sha(p):
 h=hashlib.sha256()
 with open(p,'rb') as f:
  for b in iter(lambda:f.read(65536),b''): h.update(b)
 return h.hexdigest()

def layout_parse(p):
 proc=subprocess.run([str(PARSER),str(p),str(p.with_suffix('.cfg'))],cwd=ROOT,capture_output=True,text=True)
 return proc,json.loads(proc.stdout) if proc.returncode==0 else None

def main():
 mp=OUT/'dataset-manifest.json'; sp=OUT/'observation-schedule.json'; lp=OUT/'scored-ledger.json'
 cp=ROOT/'docs/upgrade/evidence/phase-e-multinet-replacement/campaign.json'
 m=json.loads(mp.read_text()); s=json.loads(sp.read_text()); ledger=json.loads(lp.read_text()); campaign=json.loads(cp.read_text())
 if len(m['layouts'])!=48: raise SystemExit('layout count != 48')
 counts={x['family']:sum(y['family']==x['family'] for y in m['layouts']) for x in m['layouts']}
 expected={'low_feasible':12,'feasible_competing':12,'feasible_high_contention':12,'infeasible_control':6,'unknown_stress':6}
 if counts!=expected: raise SystemExit('stratum mismatch: '+repr(counts))
 hashes=set(); feasible=infeasible=unknown=witnesses=0
 net_dist={}
 for x in m['layouts']:
  layout=ROOT/x['layout']; config=ROOT/x['config']; witness=ROOT/x['witness']
  lh=sha(layout)
  if lh in hashes: raise SystemExit('duplicate layout '+x['case_id'])
  hashes.add(lh)
  if lh!=x['layout_sha256']: raise SystemExit('layout hash mismatch '+x['case_id'])
  if sha(config)!=x['config_sha256']: raise SystemExit('config hash mismatch '+x['case_id'])
  if sha(witness)!=x['witness_sha256']: raise SystemExit('witness hash mismatch '+x['case_id'])
  lines=[v.strip() for v in layout.read_text().splitlines() if v.strip()]; dims=list(map(int,lines[0].split()))
  if len(dims)==2: layers,rows,cols=1,dims[0],dims[1]
  elif len(dims)==3: layers,rows,cols=dims
  else: raise SystemExit('bad header '+x['case_id'])
  if len(lines)!=1+layers*rows or any(len(v.split())!=cols for v in lines[1:]): raise SystemExit('bad dimensions '+x['case_id'])
  sources=set(); targets=set(); extras=set(); seen=set()
  for li,line in enumerate(lines[1:],2):
   for y,cell in enumerate(line.split()):
    if cell in ('.','#'): continue
    if len(cell)<2 or cell[0] not in 'STP': raise SystemExit('bad pin '+x['case_id'])
    try: net=int(cell[1:])
    except: raise SystemExit('bad pin id '+x['case_id'])
    if net<1: raise SystemExit('nonpositive net '+x['case_id'])
    key=(cell[0],net)
    if key in seen and cell[0]!='P': raise SystemExit('duplicate pin '+x['case_id'])
    seen.add(key)
    if cell[0]=='S': sources.add(net)
    elif cell[0]=='T': targets.add(net)
    else: extras.add(net)
  if sources!=targets: raise SystemExit('source target mismatch '+x['case_id'])
  if len(sources)<2: raise SystemExit('degenerate nets '+x['case_id'])
  if extras-sources: raise SystemExit('orphan P terminal '+x['case_id'])
  if len(sources)!=x['net_count']: raise SystemExit('net count mismatch '+x['case_id'])
  net_dist[str(len(sources))]=net_dist.get(str(len(sources)),0)+1
  parsed=subprocess.run([str(PARSER),str(layout),str(config)],cwd=ROOT,capture_output=True,text=True)
  if parsed.returncode!=0: raise SystemExit('production parser rejected '+x['case_id']+': '+parsed.stderr.strip())
  pjson=json.loads(parsed.stdout)
  if pjson['nets']!=x['net_count']: raise SystemExit('parser manifest mismatch '+x['case_id'])

  if x['feasibility']=='CERTIFIED_FEASIBLE':
   feasible+=1
   with tempfile.TemporaryDirectory(dir=str(ROOT/'build')) as td:
    out=Path(td)/'witness.json'; out.write_text(witness.read_text())
    vp=subprocess.run([sys.executable,str(ROOT/'benchmarks/validate_physical.py'),str(layout),str(config),str(out)],cwd=ROOT,capture_output=True,text=True)
    if vp.returncode not in (0,2): raise SystemExit('witness validator process error '+x['case_id'])
    vr=json.loads(vp.stdout)
    if not vr['success']: raise SystemExit('invalid witness '+x['case_id']+': '+str(vr['errors']))
   witnesses+=1
  elif x['feasibility']=='CERTIFIED_INFEASIBLE':
   infeasible+=1
   cert=json.loads(witness.read_text())
   if cert.get('status')!='CERTIFIED_INFEASIBLE': raise SystemExit('bad infeasible cert '+x['case_id'])
  elif x['feasibility']=='UNKNOWN_FEASIBILITY':
   unknown+=1
  else: raise SystemExit('bad feasibility '+x['case_id'])

 obs=s['observations']
 if s['observation_count']!=960 or len(obs)!=960: raise SystemExit('schedule count')
 ids=[o['observation_id'] for o in obs]
 if len(ids)!=len(set(ids)): raise SystemExit('duplicate observation id')
 if any(o['status']!='PENDING' for o in obs): raise SystemExit('schedule not PENDING')
 records=ledger['observations']
 if ledger['scheduled_observation_count']!=960 or len(records)!=960: raise SystemExit('ledger count')
 rid=[r['observation_id'] for r in records]
 if set(ids)!=set(rid): raise SystemExit('ledger schedule mismatch')
 if any(r['status']!='PENDING' or r['attempts'] for r in records): raise SystemExit('ledger not all PENDING')
 if ledger['manifest_sha256']!=sha(sp): raise SystemExit('ledger schedule hash mismatch')
 if campaign['dataset_manifest_sha256']!=sha(mp) or campaign['schedule_sha256']!=sha(sp) or campaign['ledger_sha256']!=sha(lp): raise SystemExit('campaign hash mismatch')
 print(json.dumps({'valid':True,'layouts':48,'production_parser_accepted':48,'feasible':feasible,'witnesses_validated':witnesses,'infeasible':infeasible,'unknown':unknown,'net_count_distribution':dict(sorted(net_dist.items(),key=lambda q:int(q[0]))),'scheduled_observations':960,'campaign_fingerprint':campaign['campaign_fingerprint']},sort_keys=True))

if __name__=='__main__': main()
