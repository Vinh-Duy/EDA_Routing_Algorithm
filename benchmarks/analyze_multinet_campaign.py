#!/usr/bin/env python3
import csv, hashlib, json, math, os, random, statistics
from collections import Counter, defaultdict
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'benchmarks/phase_e_multinet_replacement/analysis'
OUT.mkdir(parents=True,exist_ok=True)
BOOT=10000


def quantile(values,p):
    values=sorted(values)
    if not values:return None
    pos=(len(values)-1)*p; lo=int(math.floor(pos)); hi=int(math.ceil(pos))
    return values[lo] if lo==hi else values[lo]+(values[hi]-values[lo])*(pos-lo)


def ci(values,seed):
    if not values:return None,[None,None]
    rng=random.Random(seed); n=len(values)
    means=[statistics.fmean(values[rng.randrange(n)] for _ in range(n)) for _ in range(BOOT)]
    return statistics.fmean(values),[quantile(means,.025),quantile(means,.975)]


def summarize(values):
    values=list(values)
    return {'n':len(values),'mean':statistics.fmean(values) if values else None,'median':statistics.median(values) if values else None,
            'p05':quantile(values,.05),'p95':quantile(values,.95),'min':min(values) if values else None,'max':max(values) if values else None}

ledger=json.loads((ROOT/'benchmarks/phase_e_multinet_replacement/scored-ledger.json').read_text())
schedule=json.loads((ROOT/'benchmarks/phase_e_multinet_replacement/observation-schedule.json').read_text())
dataset=json.loads((ROOT/'benchmarks/phase_e_multinet_replacement/dataset-manifest.json').read_text())
case={x['case_id']:x for x in dataset['layouts']}
records={r['observation_id']:r for r in ledger['observations']}
defs={o['observation_id']:o for o in schedule['observations']}
rows=[]
for oid,d in defs.items():
    r=records[oid]; attempt=r['attempts'][0]
    route=ROOT/'benchmarks/phase_e_multinet_replacement/attempts'/oid/f"attempt-{attempt['attempt']}.json"
    data=json.loads(route.read_text()); m=data['metrics']; c=case[d['case_id']]
    complete=r['status']=='COMPLETED_COMPLETE'; overflow=m['total_overflow']
    zero=complete and overflow==0 and m['unrouted_nets']==0
    rows.append({'observation_id':oid,'case_id':d['case_id'],'variant':d['variant'],'repeat':d['repeat'],
                 'family':c['family'],'feasibility':c['feasibility'],'net_count':c['net_count'],
                 'terminal_count':c['terminal_count'],'layers':c['grid']['layers'],'rows':c['grid']['rows'],'cols':c['grid']['cols'],
                 'obstacle_count':c['obstacle_count'],'overlap':c['pairwise_shortest_overlap_max'],
                 'shared_bottlenecks':c['shared_bottleneck_resource_count'],'status':r['status'],
                 'complete':complete,'zero_overflow_complete':zero,'termination_reason':data['termination_reason'],
                 'unrouted_nets':m['unrouted_nets'],'total_overflow':overflow,'max_overflow':m['max_overflow'],
                 'wirelength':m['wirelength'],'via_count':m['via_count'],'objective':m['objective'],
                 'nodes_expanded':m['nodes_expanded'],'edges_examined':m['edges_examined'],'search_count':m['search_count'],
                 'reroute_attempts':m['reroute_attempts'],'successful_reroutes':m['successful_reroutes'],
                 'failed_reroutes':m['failed_reroutes'],'attempted_iterations':m['attempted_iterations'],
                 'completed_iterations':m['completed_iterations'],'runtime_ms':m['runtime_ms'],'wall_ms':attempt['wall_ms'],
                 'validator_valid':attempt['validator_valid'],'result_sha256':attempt['result_sha256']})

with open(OUT/'observations.csv','w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]))
    w.writeheader(); w.writerows(rows)

populations={'certified_feasible':[r for r in rows if r['feasibility']=='CERTIFIED_FEASIBLE'],
             'certified_infeasible':[r for r in rows if r['feasibility']=='CERTIFIED_INFEASIBLE'],
             'unknown_feasibility':[r for r in rows if r['feasibility']=='UNKNOWN_FEASIBILITY'],
             'all_layouts':rows}
summary={}
for pop,prs in populations.items():
    summary[pop]={}
    for v in ('d0','d1','d2','d3'):
        vr=[r for r in prs if r['variant']==v]
        summary[pop][v]={
            'observations':len(vr),'complete_zero_overflow_rate':statistics.fmean(r['zero_overflow_complete'] for r in vr),
            'complete_rate':statistics.fmean(r['complete'] for r in vr),
            'termination_reasons':dict(Counter(r['termination_reason'] for r in vr)),
            'metrics':{m:summarize(r[m] for r in vr) for m in ('unrouted_nets','total_overflow','max_overflow','wirelength','via_count','objective','nodes_expanded','edges_examined','search_count','reroute_attempts','successful_reroutes','failed_reroutes','attempted_iterations','completed_iterations','runtime_ms','wall_ms')}
        }

# layout-level paired analysis for certified feasible primary population
feasible=[r for r in rows if r['feasibility']=='CERTIFIED_FEASIBLE']
layout_rates={v:{} for v in ('d0','d1','d2','d3')}
for v in layout_rates:
    for case_id in {r['case_id'] for r in feasible if r['variant']==v}:
        vals=[r['zero_overflow_complete'] for r in feasible if r['case_id']==case_id and r['variant']==v]
        layout_rates[v][case_id]=statistics.fmean(vals)
contrasts={}
for other in ('d1','d2','d3'):
    diffs=[]
    # exact requested contrasts: d1-d0, d2-d1, d3-d2
    if other=='d1': diffs=[layout_rates['d1'][c]-layout_rates['d0'][c] for c in layout_rates['d0']]
    elif other=='d2': diffs=[layout_rates['d2'][c]-layout_rates['d1'][c] for c in layout_rates['d1']]
    else: diffs=[layout_rates['d3'][c]-layout_rates['d2'][c] for c in layout_rates['d2']]
    mean,interval=ci(diffs,2026121208+ord(other[-1])*100)
    baseline=statistics.fmean([layout_rates['d0'][c] for c in layout_rates['d0']]) if other=='d1' else statistics.fmean([layout_rates['d1'][c] for c in layout_rates['d1']]) if other=='d2' else statistics.fmean([layout_rates['d2'][c] for c in layout_rates['d2']])
    alt=statistics.fmean([layout_rates[other][c] for c in layout_rates[other]])
    relative=(alt-baseline)/baseline if baseline else None
    contrasts[other+'-vs-'+('d0' if other=='d1' else 'd1' if other=='d2' else 'd2')]={'absolute_effect':mean,'ci95':interval,'baseline_mean':baseline,'alternative_mean':alt,'relative_effect':relative,'layout_differences':dict(zip(sorted(layout_rates['d0']),diffs)) if len(diffs)==len(layout_rates['d0']) else {}}

# Strata summaries
strata={}
for family in sorted({r['family'] for r in rows}):
    fr=[r for r in rows if r['family']==family]
    strata[family]={v:{'observations':sum(r['variant']==v for r in fr),'complete_zero_overflow':sum(r['variant']==v and r['zero_overflow_complete'] for r in fr),'complete':sum(r['variant']==v and r['complete'] for r in fr)} for v in ('d0','d1','d2','d3')}

ledger_counts=dict(Counter(r['status'] for r in ledger['observations']))
result={'campaign_fingerprint':'674e2ef65791b274d9ea1fd94de8cd1485f5e6c95ed3f46ef13ad07c7ebf3866',
        'execution':{'scheduled':960,'attempts':sum(len(r['attempts']) for r in ledger['observations']),'route_outputs':960,'ledger_status_counts':ledger_counts},
        'population_summary':summary,'primary_contrasts':contrasts,'strata':strata,
        'method':{'layout_is_independent_unit':True,'repetitions_aggregated_within_layout':True,'bootstrap_replicates':BOOT,'bootstrap_unit':'layout','multiplicity':'descriptive intervals; no multiplicity adjustment'}}
(OUT/'primary-analysis.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')

# machine-readable layout paired table
with open(OUT/'layout-paired-comparisons.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['case_id','variant','layout_complete_zero_overflow_rate','net_count','terminal_count','family','overlap','shared_bottlenecks'])
    for c in sorted(layout_rates['d0']):
        cc=case[c]
        for v in ('d0','d1','d2','d3'):
            w.writerow([c,v,layout_rates[v][c],cc['net_count'],cc['terminal_count'],cc['family'],cc['pairwise_shortest_overlap_max'],cc['shared_bottleneck_resource_count']])

# figures
os.environ.setdefault('MPLCONFIGDIR',str(ROOT/'build/matplotlib'))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
variants=['d0','d1','d2','d3']; colors=['#2874a6','#e67e22','#26865b','#8e44ad']

fig,ax=plt.subplots(figsize=(8,5))
for pop in ('certified_feasible','certified_infeasible','unknown_feasibility','all_layouts'):
    vals=[summary[pop][v]['complete_zero_overflow_rate'] for v in variants]
    ax.plot(variants,[100*x for x in vals],marker='o',label=pop.replace('_',' '))
ax.set_ylabel('Complete zero-overflow rate (%)'); ax.set_xlabel('Variant'); ax.set_ylim(0,105); ax.grid(alpha=.25); ax.legend(); fig.tight_layout(); fig.savefig(OUT/'complete-zero-overflow-by-population.png',dpi=170); plt.close(fig)

fig,ax=plt.subplots(figsize=(8,5))
vals=[summary['certified_feasible'][v]['complete_zero_overflow_rate']*100 for v in variants]
ax.bar(variants,vals,color=colors); ax.set_ylabel('Certified-feasible layout-observation rate (%)'); ax.set_ylim(0,105); ax.grid(axis='y',alpha=.25); fig.tight_layout(); fig.savefig(OUT/'certified-feasible-primary.png',dpi=170); plt.close(fig)

fig,ax=plt.subplots(figsize=(8,5))
for i,v in enumerate(variants):
    ax.boxplot([r['runtime_ms'] for r in feasible if r['variant']==v],positions=[i],widths=.6)
ax.set_xticklabels(['D0','D1','D2','D3']); ax.set_ylabel('Runtime (ms)'); ax.set_yscale('log'); ax.grid(axis='y',alpha=.25); fig.tight_layout(); fig.savefig(OUT/'runtime-distributions.png',dpi=170); plt.close(fig)

fig,ax=plt.subplots(figsize=(8,5))
labels=['D1-D0','D2-D1','D3-D2']
for i,label in enumerate(labels):
    key=['d1-vs-d0','d2-vs-d1','d3-vs-d2'][i]; e=contrasts[key]
    ax.errorbar(i,e['absolute_effect'],yerr=[[e['absolute_effect']-e['ci95'][0]],[e['ci95'][1]-e['absolute_effect']]],fmt='o',capsize=5,color=colors[i+0])
ax.axhline(0,color='black',lw=.8); ax.set_xticks(range(3),labels); ax.set_ylabel('Absolute layout-level effect'); ax.grid(axis='y',alpha=.25); fig.tight_layout(); fig.savefig(OUT/'paired-primary-contrasts.png',dpi=170); plt.close(fig)

print(json.dumps(result,sort_keys=True))
