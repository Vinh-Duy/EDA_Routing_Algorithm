# Phase E — Scored Execution Runbook

## Current status: FRESH CAMPAIGN COMPLETED; OLD CAMPAIGN NEVER RESUME

The fresh campaign `7c5709055610849860d4c70f22ba2275b7b503163af6a0d3d711453767e94eb6` was explicitly owner-authorized, verified, and executed to completion. The frozen schedule contains 600 E1 and 1,200 E2 observations. The final ledger contains 1,710 `COMPLETED_COMPLETE`, 90 `COMPLETED_INCOMPLETE`, and no active, interrupted, timed-out, validator-error, or infrastructure-error entries. All 1,800 scheduled outputs were independently validated.

The campaign ran from `2026-12-05T09:19:11Z` through `2026-12-05T09:52:51Z` (2,020 seconds). It is complete; do not use `--resume` or launch it again. The campaign verifier and exact authorization verification commands are recorded below.

The earlier campaign `530ad38553d0988a9231e3d562f4d99068f45ca4703a23a7d8647eeeb15b4958` remains aborted after the validator/config integration failure. Preserve its 941 attempts and classifications; never authorize or resume it.

## Verified authorization artifact

```sh
python3 benchmarks/scored_authorization.py verify \
  --campaign docs/upgrade/evidence/phase-e-candidate-20261205/campaign.json \
  --authorization build/phase-e-candidate-20261205/owner-authorization.json
```

The artifact binds to the exact fingerprint above and was accepted by the supported verification CLI. Do not create another authorization for this completed campaign.

## Completed campaign verification

```sh
python3 benchmarks/verify_phase_e_campaign.py \
  docs/upgrade/evidence/phase-e-candidate-20261205/campaign.json
```

Expected state: `COMPLETED`, 60 unique layouts, 1,800 scheduled observations and attempts, and no verifier errors. The successful final output is retained at `build/phase-e-candidate-20261205/final-verifier.json`.

## Historical launch command (do not rerun)

The following is the accepted runner invocation shape for the completed fresh campaign. It is documented for reproducibility only and must not be run again against the completed ledger:

```sh
python3 benchmarks/scored_authorization.py verify \
  --campaign docs/upgrade/evidence/phase-e-candidate-20261205/campaign.json \
  --authorization build/phase-e-candidate-20261205/owner-authorization.json
python3 benchmarks/phase_e_runner.py \
  --scored --campaign docs/upgrade/evidence/phase-e-candidate-20261205/campaign.json \
  --authorization build/phase-e-candidate-20261205/owner-authorization.json \
  --manifest benchmarks/phase_e/candidate_20261205/observation-schedule.json \
  --ledger benchmarks/phase_e/candidate_20261205/scored-ledger.json \
  --timeout 30
```

## Evidence preservation and interpretation

Retain every attempt, output, validator record, source hash, executable hash, ledger transition, runtime, termination reason, and process status. Never overwrite completed observations. The new campaign outputs were independently validated; the old campaign's validator failures remain historical forensic evidence and are not merged with the confirmatory corpus.

The scored campaign is operationally complete, but every candidate layout has one net. Do not interpret its zero-overflow E2 routes as evidence about inter-net congestion, and do not claim mathematical infeasibility, global optimality, or industrial-router comparability.

## Replacement multi-net repair campaign

The replacement corpus is frozen at fingerprint `674e2ef65791b274d9ea1fd94de8cd1485f5e6c95ed3f46ef13ad07c7ebf3866`; it has 48 layouts, 960 PENDING observations, zero attempts, zero route outputs, and no live authorization. All 48 layouts pass the actual C++ layout/config parser harness and 36 feasible witnesses pass independent physical validation. The former campaign `57754...` remains aborted diagnostic evidence and must never be resumed or mixed with the replacement.

Use a new authorization for the replacement fingerprint only. Do not execute it during this repair session.
