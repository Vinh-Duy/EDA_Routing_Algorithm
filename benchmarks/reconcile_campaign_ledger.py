#!/usr/bin/env python3
import csv, json, sys
from pathlib import Path


def reconcile(schedule_path,ledger_path):
    schedule=json.load(open(schedule_path)); ledger=json.load(open(ledger_path))
    scheduled={o['observation_id']:o for o in schedule['observations']}
    observed={o['observation_id']:o for o in ledger['observations']}
    missing=set(scheduled)-set(observed); extra=set(observed)-set(scheduled)
    duplicates=sum(1 for oid in scheduled if sum(x['observation_id']==oid for x in ledger['observations'])!=1)
    errors=[]
    if missing: errors.append('missing observations')
    if extra: errors.append('extra observations')
    if duplicates: errors.append('duplicate observations')
    counts={'PENDING':0,'COMPLETED_COMPLETE':0,'COMPLETED_INCOMPLETE':0,'COMPLETED_OVERFLOW':0,'TIMEOUT':0,'PROCESS_ERROR':0,'VALIDATION_ERROR':0,'INFRASTRUCTURE_ERROR':0,'INTERRUPTED':0,'MISSING_OUTPUT':0,'INVALID_RESULT':0}
    for r in ledger['observations']:
        counts[r['status']]=counts.get(r['status'],0)+1
    return {'valid':not errors,'errors':errors,'scheduled':len(scheduled),'observed':len(observed),'counts':counts}


if __name__=='__main__':
    if len(sys.argv)!=3:
        print('usage: reconcile_campaign_ledger.py schedule ledger'); raise SystemExit(2)
    print(json.dumps(reconcile(*sys.argv[1:]),sort_keys=True))
