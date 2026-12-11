# Phase E — Execution Blocker Report

## Blocking defect

The frozen E1 observations use `config: null` because repeated and multisource legacy routing does not use a physical configuration file. The benchmark runner dereferences `obs['config']` for every observation before dispatch:

- `benchmarks/phase_e_runner.py`
- raw `TypeError: expected str, bytes or PathLike object, not NoneType`

## Reproduction

The first E1 observation `E1-certified_01-repeated-r1` was isolated in a disposable development manifest. The runner exited 1 with the TypeError above. No held-out scored observation was executed and no route output or attempt was created.

## Scope

This is a concrete pre-launch infrastructure defect, not an algorithm result. It prevents the 600 E1 observations from reaching the actual legacy router.

## Required repair

Update the runner to route legacy observations without resolving or validating a physical configuration. Preserve physical/D3 observations unchanged. Add a guarded unit test for `config: null` and rerun the campaign verifier and process-control suites.

Because this changes runner source and campaign protected runner provenance, the campaign fingerprint must be rederived and the owner must authorize the new campaign before scored execution.

## Historical pre-repair status

The original report was written before the E1 runner repair. The E1 defect was subsequently repaired, and the repaired campaign was independently authorized.

## Scored execution stop — 2026-12-05

### Confirmed blocking defect

The frozen E2 configuration files include `CONGESTION_ALPHA` and related congestion settings. `benchmarks/validate_physical.py::read_config` rejects unsupported keys in its final `else` branch. Re-running the independent validator on the immutable output for `E2-certified_01-d0-r1` produced:

```text
INVALID: unknown config key CONGESTION_ALPHA
validator_exit=1
```

The router itself exited 0 and reported a successful, complete, zero-overflow route. The production runner nevertheless records `VALIDATION_ERROR` with `validator_process_error:` because the independent validator exits nonzero before checking the route. This prevents trustworthy E2 acceptance and is a blocker; no validator or runner source was changed after the campaign was authorized.

### Actual launch and safe-stop evidence

- Campaign: `530ad38553d0988a9231e3d562f4d99068f45ca4703a23a7d8647eeeb15b4958`.
- Pre-launch `python3 benchmarks/verify_phase_e_campaign.py`: PASS; 1,800 PENDING, zero attempts or outputs.
- Authorization verification: `python3 benchmarks/scored_authorization.py verify --campaign docs/upgrade/evidence/phase-e-campaign/campaign.json --authorization build/phase-e-launch-repair/owner-authorization.json`: PASS.
- Runner command: `python3 benchmarks/phase_e_runner.py --scored --campaign docs/upgrade/evidence/phase-e-campaign/campaign.json --authorization build/phase-e-launch-repair/owner-authorization.json --manifest benchmarks/phase_e/heldout/observation-schedule.json --ledger benchmarks/phase_e/heldout/scored-ledger.json --timeout 30 --resume`.
- The runner was interrupted after the validator failure was established. SIGINT marked an observation interrupted but the runner continued its loop; the runner was then stopped with SIGTERM while no managed child process was active.
- The remaining RUNNING ledger record was reconciled with `recover_running_attempt` under the exclusive ledger lock. All child process checks were empty, there are no RUNNING records, and lock reacquisition succeeded.
- Partial ledger: 939 `VALIDATION_ERROR`, 2 `INTERRUPTED`, 859 `PENDING`, 0 `RUNNING`; 941 immutable route attempt artifacts.
- Of the 941 attempts, 320 were E1 and 621 were E2. E1 validation errors include independently detected empty routes and metric mismatches; E2 validation errors include the validator configuration rejection.
- All 619 completed E2 validation attempts recorded `validator_process_error:`. The sum of recorded per-attempt `wall_ms` values is 123,479.5 ms; the runner did not persist total campaign wall-clock duration.
- The partial ledger is preserved. Its post-run hash differs from the frozen initial ledger hash, so the original campaign verifier is expected not to pass against this mutated in-progress ledger.

### Disposition

Do not resume this campaign. Preserve the partial results as historical evidence. The smallest sufficient repair is to teach the independent physical validator to parse and validate the frozen congestion configuration keys without weakening route validation, then create and verify a new versioned campaign identity that explicitly accounts for the preserved partial observations. Fresh owner authorization is required before execution under that new identity. No analysis of the partial outcomes should be presented as complete Phase E results.
