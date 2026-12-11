# Phase E Aborted Campaign Forensic Report

Classification: `ABORTED_VALIDATION_INTEGRATION_FAILURE`

Campaign fingerprint: `530ad38553d0988a9231e3d562f4d99068f45ca4703a23a7d8647eeeb15b4958`

This report documents the partial execution that was stopped after integration defects were found. The old campaign is not resumed and remains historical evidence.

## Preservation

The stopped ledger contains 939 `VALIDATION_ERROR`, 2 `INTERRUPTED`, 859 `PENDING`, zero `RUNNING`, and 941 attempt artifacts. Original attempt JSON, schedules, manifests, authorization evidence, and ledger mutations are retained at their original paths. No old attempt status was rewritten.

Raw and machine-readable evidence:

- `benchmarks/phase_e/heldout/scored-ledger.json`
- `benchmarks/phase_e/heldout/attempts/`
- `benchmarks/phase_e/heldout/observation-schedule.json`
- `docs/upgrade/evidence/phase-e-campaign/campaign.json`
- `docs/upgrade/evidence/phase-e-aborted/failure-inventory.json`
- `docs/upgrade/evidence/phase-e-aborted/forensic-summary.json`

## Exact failure classification

- 619 E2 attempts: validator process/configuration incompatibility. The independent physical validator exited before route validation on `CONGESTION_ALPHA` and did not perform semantic route validation.
- 320 E1 attempts: independently rejected due to an E1 serialization mismatch. The rejected `path: []` representation was actually backed by valid `tree_edges`; this was a validator/serialization compatibility defect, not 320 separate route correctness defects.
- 2 interrupted observations: campaign process-control interruption. The first SIGINT reproduction also exposed the campaign loop continuing after interruption; that runner behavior was repaired.

All 941 original route outputs were preserved and revalidated offline with repaired independent validators, without rerouting the old corpus.

## Offline forensic revalidation

- 320 E1 outputs: structurally valid complete routes.
- 621 E2 outputs: valid complete zero-overflow routes after the repaired independent configuration parser accepted the frozen contract.
- 0 overflowing routes identified.
- 0 incomplete routes identified in the available outputs.

These counts are diagnostic and must not be used to tune congestion coefficients or algorithms.
