#!/usr/bin/env python3
import hashlib, json, sys
from collections import Counter
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'benchmarks/phase_e_multinet_replacement'


def sha(p):
 h=hashlib.sha256()
 with open(p,'rb') as f:
  for b in iter(lambda:f.read(65536),b''): h.update(b)
 return h.hexdigest()

def main():
 schedule=json.loads((OUT/'observation-schedule.json').read_text())
 ledger=json.loads((OUT/'scored-ledger.json').read_text())
 manifest=json.loads((OUT/'dataset-manifest.json').read_text())
 campaign=json.loads((ROOT/'docs/upgrade/evidence/phase-e-multinet-replacement/campaign.json').read_text())
 auth=json.loads((ROOT/'build/phase-e-multinet-replacement/owner-authorization.json').read_text())
 sid=[o['observation_id'] for o in schedule['observations']]; rid=[r['observation_id'] for r in ledger['observations']]
 errors=[]
 if len(manifest['layouts'])!=48: errors.append('layout count mismatch')
 if len(sid)!=960 or len(set(sid))!=960 or set(sid)!=set(rid): errors.append('schedule ledger mismatch')
 if len(ledger['observations'])!=960: errors.append('ledger count mismatch')
 statuses=Counter(r['status'] for r in ledger['observations'])
 if statuses.keys()-{'COMPLETED_COMPLETE','COMPLETED_INCOMPLETE','COMPLETED_OVERFLOW','TIMEOUT','PROCESS_ERROR','VALIDATION_ERROR','INFRASTRUCTURE_ERROR','INTERRUPTED','MISSING_OUTPUT','INVALID_RESULT'}: errors.append('unknown status')
 if statuses.keys() & {'PENDING','RUNNING'}: errors.append('active observation remains')
 if sum(len(r['attempts']) for r in ledger['observations'])!=960: errors.append('attempt count mismatch')
 output_count=0
 for r in ledger['observations']:
  if len(r['attempts'])!=1: errors.append('not exactly one attempt '+r['observation_id']); continue
  a=r['attempts'][0]; route=OUT/'attempts'/r['observation_id']/f"attempt-{a['attempt']}.json"
  if not route.is_file(): errors.append('missing route '+r['observation_id']); continue
  output_count+=1
  if sha(route)!=a.get('result_sha256'): errors.append('route hash mismatch '+r['observation_id'])
 if auth.get('campaign_fingerprint')!=campaign['campaign_fingerprint']: errors.append('authorization fingerprint mismatch')
 if auth.get('approved') is not True: errors.append('authorization not approved')
 if campaign['campaign_fingerprint']!='674e2ef65791b274d9ea1fd94de8cd1485f5e6c95ed3f46ef13ad07c7ebf3866': errors.append('campaign fingerprint mismatch')
 source_match=(campaign.get('runner_sha256')==sha(ROOT/'benchmarks/phase_e_runner.py') and campaign.get('physical_validator_sha256')==sha(ROOT/'benchmarks/validate_physical.py') and campaign.get('executable_sha256')==sha(ROOT/'router'))
 if not source_match: errors.append('protected source executable mismatch')
 result={'valid':not errors,'campaign_fingerprint':campaign['campaign_fingerprint'],'scheduled_observations':960,'ledger_observations':len(ledger['observations']),
         'attempts':sum(len(r['attempts']) for r in ledger['observations']),'route_outputs':output_count,'ledger_status_counts':dict(statuses),
         'authorization_verified':auth.get('campaign_fingerprint')==campaign['campaign_fingerprint'] and auth.get('approved') is True,
         'source_fingerprints_match':source_match,'errors':errors}
 print(json.dumps(result,sort_keys=True)); raise SystemExit(0 if not errors else 1)

if __name__=='__main__': main()
