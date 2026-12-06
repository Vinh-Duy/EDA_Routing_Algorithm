#!/usr/bin/env python3
import csv, hashlib, json, os, random, shutil, sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'benchmarks/phase_e/heldout'
EVIDENCE=ROOT/'docs/upgrade/evidence/phase-e-campaign'


def sha(path):
    h=hashlib.sha256()
    with open(path,'rb') as f:
        for chunk in iter(lambda:f.read(65536),b''): h.update(chunk)
    return h.hexdigest()


def canonical(obj):
    return json.dumps(obj,sort_keys=True,separators=(',',':')).encode()


def generate_layout(seed,category,index):
    r=random.Random(seed)
    rows=r.choice([4,5,6]); cols=r.choice([5,6,7]); layers=r.choice([1,2,3])
    grid=[['.' for _ in range(cols)] for _ in range(layers*rows)]
    obstacles=[]
    density={'certified':0.05,'sparse':0.08,'dense':0.22,'multilayer':0.12,'controls':0.28}[category]
    for z in range(layers):
        for x in range(rows):
            for y in range(cols):
                if r.random()<density:
                    grid[z*rows+x][y]='#'; obstacles.append((z,x,y))
    src=(0,r.randrange(rows),0)
    dst=(layers-1,r.randrange(rows),cols-1)
    while dst in obstacles: dst=(layers-1,r.randrange(rows),cols-1)
    z,x,y=src
    if grid[z*rows+x][y]=='#': grid[z*rows+x][y]='.'
    z,x,y=dst
    if grid[z*rows+x][y]=='#': grid[z*rows+x][y]='.'
    grid[src[0]*rows+src[1]][src[2]]=f'S{index+1}'
    grid[dst[0]*rows+dst[1]][dst[2]]=f'T{index+1}'
    extra_count=1 if category=='certified' or category=='sparse' else r.choice([1,2])
    extras=[]
    for k in range(extra_count):
        for _ in range(100):
            p=(r.randrange(layers),r.randrange(rows),r.randrange(cols))
            z,x,y=p
            if grid[z*rows+x][y]=='.':
                grid[z*rows+x][y]=f'P{index+1}'; extras.append(p); break
    header=f'{layers} {rows} {cols}' if layers>1 else f'{rows} {cols}'
    text=header+'\n'+'\n'.join(' '.join(row) for row in grid)+'\n'
    feasibility='UNKNOWN_FEASIBILITY'
    return text,rows,cols,layers,src,dst,extras,feasibility


def main():
    OUT.mkdir(parents=True,exist_ok=True); EVIDENCE.mkdir(parents=True,exist_ok=True)
    (OUT/'layouts').mkdir(parents=True,exist_ok=True)
    (OUT/'configs').mkdir(parents=True,exist_ok=True)
    dataset={'protocol_version':'phase-e-v1','seed':20261204,'families':{},'layouts':[]}
    schedule=[]
    layout_index=0
    categories=[('certified',12),('sparse',12),('dense',12),('multilayer',12),('controls',12)]
    for category,count in categories:
        dataset['families'][category]=count
        for i in range(count):
            seed=20261204*100000+layout_index*1009+i
            text,rows,cols,layers,src,dst,extras,feasibility=generate_layout(seed,category,layout_index)
            stem=f'{category}_{i+1:02d}'
            layout=OUT/'layouts'/f'{stem}.txt'; layout.write_text(text)
            config=OUT/'configs'/f'{stem}.cfg'; config.write_text(
                f'LAYERS {layers}\n'+''.join(f'DIRECTION {z} {("horizontal" if z%2==0 else "both")}\n' for z in range(layers))+
                'PLANAR_HORIZONTAL_COST 1\nPLANAR_VERTICAL_COST 2\nNONPREFERRED_PENALTY 3\nVIA_COST 6\nSOFT_OVERFLOW_PENALTY 100\nDEFAULT_CAPACITY 1\nMODE hard\nCONGESTION_ALPHA 100\nCONGESTION_BETA 50\nCONGESTION_MAX_ITERATIONS 10\nCONGESTION_RUNTIME_MS 1000\nCONGESTION_NET_ORDER numeric\nCONGESTION_SELECTIVE_LIMIT 64\n')
            dataset['layouts'].append({'case_id':stem,'family':category,'feasibility':feasibility,'layout':str(layout.relative_to(ROOT)),'config':str(config.relative_to(ROOT)),'layout_sha256':sha(layout),'config_sha256':sha(config),'seed':seed})
            for selector in ('repeated','multisource'):
                for repeat in range(1,6):
                    schedule.append({'experiment':'E1','observation_id':f'E1-{stem}-{selector}-r{repeat}','case_id':stem,'family':'legacy','layout':str(layout.relative_to(ROOT)),'config':None,'algorithm':'astar','terminal_order':'nearest','nearest_selector':selector,'repeat':repeat,'status':'PENDING'})
            for variant in ('d0','d1','d2','d3'):
                for repeat in range(1,6):
                    schedule.append({'experiment':'E2','observation_id':f'E2-{stem}-{variant}-r{repeat}','case_id':stem,'family':'physical','layout':str(layout.relative_to(ROOT)),'config':str(config.relative_to(ROOT)),'variant':variant,'repeat':repeat,'status':'PENDING'})
            layout_index+=1

    (OUT/'dataset-manifest.json').write_text(json.dumps(dataset,indent=2,sort_keys=True)+'\n')
    schedule_path=OUT/'observation-schedule.json'; schedule_path.write_text(json.dumps({'protocol_version':'phase-e-v1','observation_count':len(schedule),'observations':schedule},indent=2,sort_keys=True)+'\n')
    ledger={'protocol_version':'phase-e-v1','campaign_mode':'scored','manifest_sha256':sha(schedule_path),'scheduled_observation_count':len(schedule),'observations':[{'observation_id':o['observation_id'],'case_id':o['case_id'],'experiment':o['experiment'],'status':'PENDING','attempts':[]} for o in schedule]}
    ledger_path=OUT/'scored-ledger.json'; ledger_path.write_text(json.dumps(ledger,indent=2,sort_keys=True)+'\n')
    allocation=[{'experiment':'E1','family':'legacy','unique_layouts':60,'variants':2,'repetitions':5,'observations':600,'purpose':'nearest-terminal optimization'},
                {'experiment':'E2','family':'physical','unique_layouts':60,'variants':4,'repetitions':5,'observations':1200,'purpose':'negotiated congestion'},
                {'experiment':'E3','family':'scalability','unique_layouts':0,'variants':0,'repetitions':0,'observations':0,'purpose':'covered by E1/E2 strata'},
                {'experiment':'E4','family':'exact','unique_layouts':12,'variants':0,'repetitions':0,'observations':0,'purpose':'certification witnesses; no separate scored observations'}]
    (EVIDENCE/'allocation.csv').parent.mkdir(parents=True,exist_ok=True)
    with open(EVIDENCE/'allocation.csv','w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(allocation[0].keys())); w.writeheader(); w.writerows(allocation)
    campaign={'protocol_version':'phase-e-v1','dataset_manifest':str((OUT/'dataset-manifest.json').relative_to(ROOT)),'schedule':str(schedule_path.relative_to(ROOT)),'ledger':str(ledger_path.relative_to(ROOT)),'expected_observations':len(schedule),'source_snapshot':sha(ROOT/'src/NegotiatedRouting.hpp'),'dataset_manifest_sha256':sha(OUT/'dataset-manifest.json'),'schedule_sha256':sha(schedule_path),'ledger_sha256':sha(ledger_path),'executable_sha256':sha(ROOT/'router') if (ROOT/'router').exists() else 'NOT_BUILT','runner_sha256':sha(ROOT/'benchmarks/phase_e_runner.py'),'physical_validator_sha256':sha(ROOT/'benchmarks/validate_physical.py'),'legacy_validator_sha256':sha(ROOT/'benchmarks/validate_legacy_output.py'),'analysis_version':'phase-e-analysis-v1'}
    campaign_fingerprint=hashlib.sha256(canonical(campaign)).hexdigest(); campaign['campaign_fingerprint']=campaign_fingerprint
    (EVIDENCE/'campaign.json').write_text(json.dumps(campaign,indent=2,sort_keys=True)+'\n')
    print(json.dumps({'unique_layouts':60,'observations':len(schedule),'fingerprint':campaign_fingerprint},sort_keys=True))

if __name__=='__main__': main()
