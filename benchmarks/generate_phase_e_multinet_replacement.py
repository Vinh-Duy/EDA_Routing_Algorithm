#!/usr/bin/env python3
import hashlib, json, random, subprocess, sys
from collections import deque
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'benchmarks/phase_e_multinet_replacement'
EVIDENCE=ROOT/'docs/upgrade/evidence/phase-e-multinet-replacement'
SEED=2026121208


def sha(p):
 h=hashlib.sha256()
 with open(p,'rb') as f:
  for b in iter(lambda:f.read(65536),b''): h.update(b)
 return h.hexdigest()

def canonical(o): return json.dumps(o,sort_keys=True,separators=(',',':')).encode()

def nbr(layers,rows,cols,p):
 z,x,y=p
 q=[(z,x-1,y),(z,x+1,y),(z,x,y-1),(z,x,y+1)]
 if layers>1: q += [(z-1,x,y),(z+1,x,y)]
 return [n for n in q if 0<=n[0]<layers and 0<=n[1]<rows and 0<=n[2]<cols]

def dist(goal,layers,rows,cols,blocked,foreign=set()):
 d={goal:0}; q=deque([goal])
 while q:
  p=q.popleft()
  for n in nbr(layers,rows,cols,p):
   if n in blocked or n in foreign or n in d: continue
   d[n]=d[p]+1; q.append(n)
 return d

def resource(a,b):
 if a[0]==b[0]: return ('P',)+tuple(sorted((a,b)))
 a,b=sorted((a,b)); return ('V',a,b)

def route_net(nets,net_id,layers,rows,cols,blocked,usage,default_capacity,bottlenecks):
 data=nets[net_id]; terminals=list(dict.fromkeys(data['terminals']))
 foreign=set()
 for other,n in nets.items():
  if other!=net_id: foreign.update(n['terminals'])
 owned=set(); edges=[]
 tree={terminals[0]}
 for goal in terminals[1:]:
  ds=dist(goal,layers,rows,cols,blocked,foreign)
  candidates=[p for p in tree if p in ds]
  if not candidates: return None
  start=min(candidates,key=lambda p:ds[p]); path=[start]; p=start
  while p!=goal:
   choices=[n for n in nbr(layers,rows,cols,p) if n not in blocked and n not in foreign and n in ds and ds[n]==ds[p]-1]
   if not choices: return None
   p=choices[0]; path.append(p)
  for a,b in zip(path,path[1:]):
   r=resource(a,b)
   if r in owned: continue
   cap=bottlenecks.get(r,default_capacity)
   if usage.get(r,0)>=cap: return None
   owned.add(r); edges.append((a,b,r)); usage[r]=usage.get(r,0)+1
   tree.add(a); tree.add(b)
 return edges


def place(seed,stratum,index):
 r=random.Random(seed)
 if stratum=='low_feasible':
  net_count=r.choice([2,3,4]); layers=1; rows=r.choice([5,6,7]); cols=r.choice([6,7,8]); density=0.0
 elif stratum=='feasible_competing':
  net_count=r.choice([3,4]); layers=r.choice([1,2]); rows=r.choice([6,7]); cols=r.choice([7,8]); density=r.choice([0.03,0.06])
 elif stratum=='feasible_high_contention':
  net_count=6 if index==11 else r.choice([4,5,6]); layers=r.choice([2,3]); rows=r.choice([6,7]); cols=r.choice([7,8]); density=r.choice([0.08,0.12])
 elif stratum=='infeasible_control':
  net_count=r.choice([2,3,4]); layers=1; rows=r.choice([5,6]); cols=r.choice([6,7]); density=0.0
 else:
  net_count=r.choice([3,4,5]); layers=r.choice([2,3]); rows=r.choice([6,7]); cols=r.choice([7,8]); density=r.choice([0.12,0.16])
 blocked=set()
 if stratum=='infeasible_control':
  mid=cols//2
  blocked={(0,x,mid) for x in range(rows)}
 else:
  for z in range(layers):
   for x in range(rows):
    for y in range(cols):
     if r.random()<density: blocked.add((z,x,y))
 nets={}; occupied=set()
 for net_id in range(1,net_count+1):
  if stratum=='low_feasible':
   z=(net_id-1)%layers; x=(net_id-1)%rows; src=(z,x,0); dst=(z,x,cols-1)
  elif stratum=='infeasible_control':
   if net_id==1:
    src=(0,r.randrange(rows),0); dst=(0,r.randrange(rows),cols-1)
   else:
    side=r.choice([0,1]); src=(0,r.randrange(rows),r.randrange(1,cols//2)); dst=(0,r.randrange(rows),r.randrange(cols//2+1,cols-1))
    if side==1: src,dst=dst,src
  else:
   for _ in range(100):
    src=(r.randrange(layers),r.randrange(rows),r.choice([0,1]))
    dst=(r.randrange(layers),r.randrange(rows),r.choice([cols-2,cols-1]))
    if src not in blocked and dst not in blocked and src not in occupied and dst not in occupied and src!=dst: break
  terminals=[src,dst]; occupied.update(terminals)
  if stratum in ('feasible_competing','feasible_high_contention','unknown_stress'):
   extra_count=r.choice([1,1,2])
   for _ in range(extra_count):
    for _attempt in range(100):
     p=(r.randrange(layers),r.randrange(rows),r.randrange(cols))
     if p not in blocked and p not in occupied:
      terminals.append(p); occupied.add(p); break
  nets[net_id]={'src':src,'dst':dst,'terminals':terminals}
 grid=[['.' for _ in range(cols)] for _ in range(layers*rows)]
 for z,x,y in blocked: grid[z*rows+x][y]='#'
 for net_id,n in nets.items():
  z,x,y=n['src']; grid[z*rows+x][y]=f'S{net_id}'
  z,x,y=n['dst'];
  if grid[z*rows+x][y]!='.': return None
  grid[z*rows+x][y]=f'T{net_id}'
  for k,p in enumerate(n['terminals']):
   z,x,y=p
   if k>=2:
    if grid[z*rows+x][y]!='.': return None
    grid[z*rows+x][y]=f'P{net_id}'
 header=f'{layers} {rows} {cols}' if layers>1 else f'{rows} {cols}'
 text=header+'\n'+'\n'.join(' '.join(row) for row in grid)+'\n'
 bottlenecks={}
 if stratum=='feasible_high_contention':
  mid=cols//2
  for x in range(rows):
   a=(0,x,mid-1); b=(0,x,mid)
   if a not in blocked and b not in blocked:
    bottlenecks[resource(a,b)]=1
 return text,layers,rows,cols,blocked,nets,bottlenecks


def make_config(layers,stratum,bottlenecks):
 lines=[f'LAYERS {layers}']+[f'DIRECTION {z} '+('horizontal' if z%2==0 else 'both') for z in range(layers)]
 lines += ['PLANAR_HORIZONTAL_COST 1','PLANAR_VERTICAL_COST 2','NONPREFERRED_PENALTY 3','VIA_COST 6','SOFT_OVERFLOW_PENALTY 100',f'DEFAULT_CAPACITY {2 if stratum=="low_feasible" else 1}','MODE hard','CONGESTION_VARIANT d0','CONGESTION_ALPHA 100','CONGESTION_BETA 50','CONGESTION_MAX_ITERATIONS 10','CONGESTION_RUNTIME_MS 1000','CONGESTION_NET_ORDER numeric','CONGESTION_SELECTIVE_LIMIT 64']
 for idx,line in enumerate(lines):
  if line.startswith('DEFAULT_CAPACITY '): lines[idx]='DEFAULT_CAPACITY '+line.split()[-1]
 for r,cap in bottlenecks.items():
  kind,a,b=r[0],r[1],r[2]
  lines.append(f'EDGE {a[0]} {a[1]} {a[2]} {b[0]} {b[1]} {b[2]} {cap}')
 return '\n'.join(lines)+'\n'


def witness(layers,rows,cols,nets,blocked,bottlenecks,default_capacity):
 usage={}; out=[]
 for net_id in sorted(nets):
  e=route_net(nets,net_id,layers,rows,cols,blocked,usage,default_capacity,bottlenecks)
  if e is None: return None
  out.append({'name':f'Net{net_id}','routed':True,'edges':[{'z':a[0],'x':a[1],'y':a[2]} if False else [{'z':a[0],'x':a[1],'y':a[2]},{'z':b[0],'x':b[1],'y':b[2]}] for a,b,r in e]})
 wire=via=objective=0
 for net in out:
  for pair in net['edges']:
   a,b=pair
   if a['z']==b['z']:
    wire+=1; horizontal=a['y']!=b['y']; cost=1 if horizontal else 2
    if ((a['z']%2==0 and not horizontal)): cost+=3
    objective+=cost
   else: via+=1; objective+=6
 overflow=sum(max(0,u-bottlenecks.get(r,default_capacity)) for r,u in usage.items())
 maximum=max([max(0,u-bottlenecks.get(r,default_capacity)) for r,u in usage.items()] or [0])
 return {'schema_version':3,'routing_mode':'physical_capacity','mode':'hard','success':overflow==0,
         'metrics':{'wirelength':wire,'via_count':via,'objective':objective,'total_overflow':overflow,'max_overflow':maximum,'unrouted_nets':0},'nets':out}


def content(layers,rows,cols,nets,blocked):
 sets={}; dem={}
 for net_id,n in nets.items():
  src,dst=n['src'],n['dst']; d=dist(dst,layers,rows,cols,blocked); p=src; path=[p]
  if src not in d: rs=set()
  else:
   while p!=dst:
    p=min((q for q in nbr(layers,rows,cols,p) if q not in blocked and d.get(q)==d[p]-1),default=None)
    if p is None: break
    path.append(p)
   rs={resource(a,b) for a,b in zip(path,path[1:])}
  sets[net_id]=rs
  for r in rs: dem[r]=dem.get(r,0)+1
 overlap=0
 ids=list(sets)
 for i,a in enumerate(ids):
  for b in ids[i+1:]:
   u=sets[a]|sets[b]
   if u: overlap=max(overlap,len(sets[a]&sets[b])/len(u))
 return {'pairwise_shortest_overlap_max':round(overlap,6),'shared_bottleneck_resource_count':sum(v>=2 for v in dem.values())}


def main():
 OUT.mkdir(parents=True,exist_ok=True); (OUT/'layouts').mkdir(exist_ok=True); (OUT/'configs').mkdir(exist_ok=True); (OUT/'witnesses').mkdir(exist_ok=True); EVIDENCE.mkdir(parents=True,exist_ok=True)
 strata=[('low_feasible',12),('feasible_competing',12),('feasible_high_contention',12),('infeasible_control',6),('unknown_stress',6)]
 manifest={'protocol_version':'phase-e-multinet-replacement-v1','seed':SEED,'strata':{},'layouts':[]}; schedule=[]; layout_hashes=set(); layout_index=0
 for stratum,count in strata:
  manifest['strata'][stratum]=count
  for i in range(count):
   accepted=None
   for attempt in range(1,201):
    seed=SEED*100000+layout_index*1009+i*17+attempt*791
    placed=place(seed,stratum,i)
    if placed is None: continue
    text,layers,rows,cols,blocked,nets,bottlenecks=placed
    lh=hashlib.sha256(text.encode()).hexdigest()
    if lh in layout_hashes: continue
    default=2 if stratum=='low_feasible' else 1
    stem=f'{stratum}_{i+1:02d}'; lp=OUT/'layouts'/f'{stem}.txt'; cp=OUT/'configs'/f'{stem}.cfg'; wp=OUT/'witnesses'/f'{stem}.json'
    lp.write_text(text); cp.write_text(make_config(layers,stratum,bottlenecks))
    if stratum in ('low_feasible','feasible_competing','feasible_high_contention'):
     w=witness(layers,rows,cols,nets,blocked,bottlenecks,default)
     if w is None or not w['success']: continue
     wp.write_text(json.dumps(w,indent=2,sort_keys=True)+'\n'); feasibility='CERTIFIED_FEASIBLE'
    elif stratum=='infeasible_control':
     cert={'status':'CERTIFIED_INFEASIBLE','type':'complete_barrier','net':'Net1','source':[0,nets[1]['src'][1],0],'target':[0,nets[1]['dst'][1],cols-1],'barrier_column':cols//2}
     wp.write_text(json.dumps(cert,indent=2,sort_keys=True)+'\n'); feasibility='CERTIFIED_INFEASIBLE'
    else:
     wp.write_text(json.dumps({'status':'UNKNOWN_FEASIBILITY','certificate':None},indent=2)+'\n'); feasibility='UNKNOWN_FEASIBILITY'
    accepted=(stem,lp,cp,wp,lh,seed,layers,rows,cols,blocked,nets,feasibility)
    break
   if accepted is None: raise RuntimeError(f'could not generate {stratum} {i+1}')
   stem,lp,cp,wp,lh,seed,layers,rows,cols,blocked,nets,feasibility=accepted
   layout_hashes.add(lh); indicators=content(layers,rows,cols,nets,blocked)
   terminal_count=sum(len(n['terminals']) for n in nets.values())
   manifest['layouts'].append({'case_id':stem,'family':stratum,'feasibility':feasibility,'layout':str(lp.relative_to(ROOT)),'config':str(cp.relative_to(ROOT)),'witness':str(wp.relative_to(ROOT)),'layout_sha256':lh,'config_sha256':sha(cp),'witness_sha256':sha(wp),'seed':seed,'net_count':len(nets),'terminal_count':terminal_count,'net_terminal_counts':{str(k):len(v['terminals']) for k,v in nets.items()},'grid':{'layers':layers,'rows':rows,'cols':cols},'obstacle_count':len(blocked),**indicators})
   for variant in ('d0','d1','d2','d3'):
    for repeat in range(1,6): schedule.append({'observation_id':f'E2-{stem}-{variant}-r{repeat}','experiment':'E2','case_id':stem,'family':'physical','layout':str(lp.relative_to(ROOT)),'config':str(cp.relative_to(ROOT)),'variant':variant,'repeat':repeat,'status':'PENDING'})
   layout_index+=1
 mp=OUT/'dataset-manifest.json'; sp=OUT/'observation-schedule.json'; lp=OUT/'scored-ledger.json'
 mp.write_text(json.dumps(manifest,indent=2,sort_keys=True)+'\n'); sp.write_text(json.dumps({'protocol_version':'phase-e-multinet-replacement-v1','mode':'scored','observation_count':960,'observations':schedule},indent=2,sort_keys=True)+'\n')
 ledger={'protocol_version':'phase-e-multinet-replacement-v1','campaign_mode':'scored','manifest_sha256':sha(sp),'scheduled_observation_count':960,'observations':[{'observation_id':o['observation_id'],'case_id':o['case_id'],'experiment':o['experiment'],'status':'PENDING','attempts':[]} for o in schedule]}; lp.write_text(json.dumps(ledger,indent=2,sort_keys=True)+'\n')
 campaign={'protocol_version':'phase-e-multinet-replacement-v1','dataset_manifest':str(mp.relative_to(ROOT)),'schedule':str(sp.relative_to(ROOT)),'ledger':str(lp.relative_to(ROOT)),'expected_observations':960,'source_snapshot':sha(ROOT/'src/NegotiatedRouting.hpp'),'generator_sha256':sha(ROOT/'benchmarks/generate_phase_e_multinet_replacement.py'),'parser_harness_sha256':sha(ROOT/'build/multinet-layout-config-parser'),'dataset_manifest_sha256':sha(mp),'schedule_sha256':sha(sp),'ledger_sha256':sha(lp),'executable_sha256':sha(ROOT/'router'),'runner_sha256':sha(ROOT/'benchmarks/phase_e_runner.py'),'physical_validator_sha256':sha(ROOT/'benchmarks/validate_physical.py'),'legacy_validator_sha256':sha(ROOT/'benchmarks/validate_legacy_output.py'),'analysis_version':'phase-e-multinet-analysis-v1','campaign_classification':'FRESH_NOT_AUTHORIZED','scored_executed':False,'parent_campaign':'7c5709055610849860d4c70f22ba2275b7b503163af6a0d3d711453767e94eb6','aborted_replacement_source':'57754ddb56e3d39946a133bfbebaafd1bdd19c4bac4807eb796271abe41de4f6'}
 fp=hashlib.sha256(canonical(campaign)).hexdigest(); campaign['campaign_fingerprint']=fp
 campaign_path=EVIDENCE/'campaign.json'; campaign_path.write_text(json.dumps(campaign,indent=2,sort_keys=True)+'\n')
 print(json.dumps({'layouts':len(manifest['layouts']),'observations':len(schedule),'fingerprint':fp},sort_keys=True))

if __name__=='__main__': main()
