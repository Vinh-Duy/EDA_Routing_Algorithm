#!/usr/bin/env python3
import hashlib, json, sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]


def sha(path):
    h=hashlib.sha256()
    with open(path,'rb') as f:
        for chunk in iter(lambda:f.read(65536),b''): h.update(chunk)
    return h.hexdigest()


def main():
    campaign_path=ROOT/'docs/upgrade/evidence/phase-e-campaign/campaign.json'
    if len(sys.argv)==2: campaign_path=Path(sys.argv[1]).resolve()
    campaign=json.load(open(campaign_path))
    dataset=ROOT/campaign['dataset_manifest']; schedule=ROOT/campaign['schedule']; ledger=ROOT/campaign['ledger']
    ds=json.load(open(dataset)); sc=json.load(open(schedule)); ld=json.load(open(ledger))
    layout_count=len(ds['layouts']); schedule_count=sc['observation_count']; ledger_count=len(ld['observations'])
    unique_layouts=len(set(x['case_id'] for x in ds['layouts']))
    scheduled_ids=[x['observation_id'] for x in sc['observations']]
    ledger_ids=[x['observation_id'] for x in ld['observations']]
    statuses={x['status'] for x in ld['observations']}
    errors=[]
    if layout_count!=60 or unique_layouts!=60: errors.append('layout count mismatch')
    if schedule_count!=1800 or ledger_count!=1800: errors.append('observation count mismatch')
    if len(set(scheduled_ids))!=1800 or len(set(ledger_ids))!=1800 or set(scheduled_ids)!=set(ledger_ids): errors.append('schedule/ledger reconciliation mismatch')
    attempts=sum(len(x.get('attempts',[])) for x in ld['observations'])
    initial_pending=statuses=={'PENDING'} and attempts==0
    known_statuses={
        'PENDING','RUNNING','COMPLETED_COMPLETE','COMPLETED_INCOMPLETE',
        'COMPLETED_OVERFLOW','TIMEOUT','PROCESS_ERROR','VALIDATION_ERROR',
        'INFRASTRUCTURE_ERROR','INTERRUPTED','MISSING_OUTPUT','INVALID_RESULT',
    }
    if not statuses.issubset(known_statuses): errors.append('unknown ledger status')
    fatal_statuses={
        'PROCESS_ERROR','VALIDATION_ERROR','INFRASTRUCTURE_ERROR','INTERRUPTED',
        'MISSING_OUTPUT','INVALID_RESULT',
    }
    aborted=bool(statuses & fatal_statuses)
    in_progress=not aborted and bool(statuses & {'PENDING','RUNNING'})
    completed=not aborted and not in_progress
    for row in ld['observations']:
        row_attempts=row.get('attempts',[])
        if row['status']=='PENDING' and row_attempts:
            errors.append('pending observation has attempts '+row['observation_id'])
        if row['status']!='PENDING' and not row_attempts:
            errors.append('non-pending observation has no attempt '+row['observation_id'])
    if initial_pending:
        if campaign.get('ledger_sha256')!=sha(ledger): errors.append('ledger hash mismatch')
    for layout in ds['layouts']:
        p=ROOT/layout['layout']; c=ROOT/layout['config']
        if sha(p)!=layout['layout_sha256']: errors.append('layout hash mismatch '+layout['case_id'])
        if sha(c)!=layout['config_sha256']: errors.append('config hash mismatch '+layout['case_id'])
    campaign_fields={k:v for k,v in campaign.items() if k!='campaign_fingerprint'}
    import json as _json
    recomputed=__import__('hashlib').sha256(_json.dumps(campaign_fields,sort_keys=True,separators=(',',':')).encode()).hexdigest()
    if recomputed!=campaign['campaign_fingerprint']: errors.append('campaign fingerprint mismatch')
    if campaign.get('dataset_manifest_sha256')!=sha(dataset): errors.append('dataset manifest hash mismatch')
    if campaign.get('schedule_sha256')!=sha(schedule): errors.append('schedule hash mismatch')
    if initial_pending:
        if campaign.get('ledger_sha256')!=sha(ledger): errors.append('ledger hash mismatch')
    source_fingerprints_match=(
        campaign.get('runner_sha256')==sha(ROOT/'benchmarks/phase_e_runner.py')
        and campaign.get('physical_validator_sha256')==sha(ROOT/'benchmarks/validate_physical.py')
        and campaign.get('legacy_validator_sha256')==sha(ROOT/'benchmarks/validate_legacy_output.py')
        and campaign.get('executable_sha256')==sha(ROOT/'router')
    )
    if not aborted and not completed and not source_fingerprints_match:
        errors.append('protected source or executable fingerprint mismatch')
    if initial_pending:
        state='INITIAL_ALL_PENDING'
    elif aborted:
        state='ABORTED_VALIDATION_INTEGRATION_FAILURE'
    elif in_progress:
        state='AUTHORIZED_IN_PROGRESS'
    elif completed:
        state='COMPLETED'
    else:
        state='UNKNOWN'
    print(json.dumps({'valid':not errors,'campaign_state':state,'source_fingerprints_match':source_fingerprints_match,'unique_layouts':unique_layouts,'scheduled_observations':schedule_count,'ledger_observations':ledger_count,'attempts':attempts,'statuses':sorted(statuses),'errors':errors,'campaign_fingerprint':campaign['campaign_fingerprint'],'fingerprint_recomputed':recomputed},sort_keys=True))
    raise SystemExit(0 if not errors else 1)

if __name__=='__main__': main()
