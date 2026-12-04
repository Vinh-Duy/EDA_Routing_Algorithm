#!/usr/bin/env python3
import csv, glob, json, os, subprocess, time
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
LAYOUTS=sorted(glob.glob(str(ROOT/'benchmarks/steiner/layouts/*.txt')))
OUT=ROOT/'build/phase-b'; OUT.mkdir(parents=True,exist_ok=True)
RAW=OUT/'raw'; RAW.mkdir(parents=True,exist_ok=True)
ROUTER=ROOT/'router'

if not ROUTER.exists():
    raise SystemExit('router executable missing; run make first')

rows=[]
for layout in LAYOUTS:
    baseline=None
    optimized=None
    for selector in ('repeated','multisource'):
        for warm in range(1):
            subprocess.run([str(ROUTER),'--input',layout,'--algorithm','astar','--terminal-order','nearest','--nearest-selector',selector,'--output',str(RAW/(Path(layout).stem+'_'+selector+'_warmup.json')),'--max-iterations','1'],check=False,capture_output=True,text=True)
        timings=[]
        result=None
        for rep in range(1,6):
            out=RAW/(Path(layout).stem+'_'+selector+'_r'+str(rep).zfill(2)+'.json')
            started=time.perf_counter_ns()
            proc=subprocess.run([str(ROUTER),'--input',layout,'--algorithm','astar','--terminal-order','nearest','--nearest-selector',selector,'--output',str(out),'--max-iterations','1'],capture_output=True,text=True)
            elapsed=(time.perf_counter_ns()-started)/1e6
            timings.append(elapsed)
            if proc.returncode not in (0,2):
                rows.append({'layout':Path(layout).stem,'selector':selector,'repetition':rep,'status':'process_error','wall_ms':elapsed,'stderr':proc.stderr.strip()[:200]})
                continue
            if not out.exists():
                rows.append({'layout':Path(layout).stem,'selector':selector,'repetition':rep,'status':'missing_output','wall_ms':elapsed})
                continue
            result=json.load(open(out))
            metrics=result['metrics']
            rows.append({'layout':Path(layout).stem,'selector':selector,'repetition':rep,'status':'ok','wall_ms':elapsed,
                         'success':result['success'],'search_count':metrics['search_count'],
                         'nodes_expanded':metrics['nodes_expanded'],'selection_dijkstra_runs':metrics['selection_dijkstra_runs'],
                         'selection_settled_vertices':metrics['selection_settled_vertices'],
                         'selection_edges_examined':metrics['selection_edges_examined'],
                         'selection_heap_pushes':metrics['selection_heap_pushes'],'selection_heap_pops':metrics['selection_heap_pops'],
                         'route_nodes_expanded':metrics['route_nodes_expanded'],'selection_runtime_ms':metrics['selection_runtime_ms'],
                         'route_runtime_ms':metrics['route_runtime_ms'],'runtime_ms':metrics['runtime_ms'],
                         'wirelength':metrics['wirelength'],'via_count':metrics['via_count'],'weighted_cost':metrics['weighted_cost']})
        if selector=='repeated': baseline=result
        else: optimized=result
    if baseline and optimized:
        def shape(r):
            return ([net['attached_terminals'] for net in r['nets']], [[sorted([[e[0]['z'],e[0]['x'],e[0]['y']],[e[1]['z'],e[1]['x'],e[1]['y']]]) for e in net.get('tree_edges',[])] for net in r['nets']], r['success'], r['metrics']['wirelength'],r['metrics']['via_count'],r['metrics']['weighted_cost'])
        rows.append({'layout':Path(layout).stem,'selector':'equivalence','repetition':0,'status':'ok','success':shape(baseline)==shape(optimized),
                     'baseline_success':baseline['success'],'optimized_success':optimized['success']})

with open(OUT/'raw_runs.csv','w',newline='') as f:
    fields=['layout','selector','repetition','status','wall_ms','success','search_count','nodes_expanded','selection_dijkstra_runs','selection_settled_vertices','selection_edges_examined','selection_heap_pushes','selection_heap_pops','route_nodes_expanded','selection_runtime_ms','route_runtime_ms','runtime_ms','wirelength','via_count','weighted_cost','stderr','baseline_success','optimized_success']
    w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(rows)
print(json.dumps({'layouts':len(LAYOUTS),'raw_rows':len(rows),'csv':str(OUT/'raw_runs.csv')},indent=2))
