# Phase E — Scored Execution Runbook

## Precondition

Final campaign fingerprint: `d40a8fabe903c10110a2765d7eb779664695a83b8ee5e5d23485b594a1fe80a2`.

Do not execute until the owner explicitly replaces NO-GO with GO and supplies a live campaign authorization.

## Verification

```sh
python3 benchmarks/verify_phase_e_campaign.py
python3 benchmarks/scored_authorization.py verify --campaign docs/upgrade/evidence/phase-e-campaign/campaign.json --authorization authorization.json
```

## Execution

After the owner creates a matching live authorization, the scored runner must receive:

```sh
python3 benchmarks/phase_e_runner.py \
  --scored --campaign docs/upgrade/evidence/phase-e-campaign/campaign.json \
  --authorization authorization.json \
  --manifest benchmarks/phase_e/heldout/observation-schedule.json \
  --ledger benchmarks/phase_e/heldout/scored-ledger.json \
  --timeout 30 --resume
```

The repository does not create `authorization.json` or execute this command in this session.

Interrupt with `SIGINT` (`Ctrl-C`) once; the runner terminates the managed router process group and records interrupted status. Resume only after process-state reconciliation.

## Evidence preservation

Retain every attempt, output, validator record, source hash, executable hash, ledger transaction, timeout, and process status. Never overwrite completed observations.
