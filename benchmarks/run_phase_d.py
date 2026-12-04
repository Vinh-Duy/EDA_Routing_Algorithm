#!/usr/bin/env python3
import csv, json, subprocess, time
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'build/phase-d-screening'; (OUT/'raw').mkdir(parents=True,exist_ok=True)
fixtures=[
    ('horizontal','benchmarks/physical/fixtures/horizontal.txt','benchmarks/physical/fixtures/horizontal.cfg'),
    ('via','benchmarks/physical/fixtures/via.txt','benchmarks/physical/fixtures/via.cfg'),
    ('blocked','benchmarks/physical/fixtures/blocked_edge.txt','benchmarks/physical/fixtures/blocked_edge.cfg'),
]
rows=[]
for name,layout,config in fixtures:
    for variant in ('d0','d1','d2','d3'):
        out=OUT/'raw'/(name+'_'+variant+'.json')
        started=time.perf_counter_ns()
        proc=subprocess.run([str(ROOT/'router'),'--physical-routing','--physical-config',str(ROOT/config),'--congestion',variant,'--congestion-max-iterations','3','--input',str(ROOT/layout),'--output',str(out),'--algorithm','dijkstra'],capture_output=True,text=True)
        wall=(time.perf_counter_ns()-started)/1e6
        if proc.returncode not in (0,2) or not out.exists():
            rows.append({'fixture':name,'variant':variant,'status':'process_error','wall_ms':wall,'stderr':proc.stderr[:200]}); continue
        data=json.loads(out.read_text())
        m=data['metrics']; q=m['incumbent_quality']
        rows.append({'fixture':name,'variant':variant,'status':'ok','wall_ms':wall,
                     'success':data['success'],'termination':data['termination_reason'],
                     'unrouted':q['unrouted'],'total_overflow':q['total_overflow'],'max_overflow':q['max_overflow'],
                     'wirelength':q['wirelength'],'vias':q['vias'],'objective':q['objective'],
                     'nodes':m['nodes_expanded'],'searches':m['search_count'],'reroute_attempts':m['reroute_attempts'],
                     'failed_reroutes':m['failed_reroutes'],'runtime_ms':m['runtime_ms']})
with open(OUT/'raw_runs.csv','w',newline='') as f:
    fields=['fixture','variant','status','wall_ms','success','termination','unrouted','total_overflow','max_overflow','wirelength','vias','objective','nodes','searches','reroute_attempts','failed_reroutes','runtime_ms','stderr']
    w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(rows)
print(json.dumps({'fixtures':len(fixtures),'variants':4,'rows':len(rows),'csv':str(OUT/'raw_runs.csv')},indent=2))
