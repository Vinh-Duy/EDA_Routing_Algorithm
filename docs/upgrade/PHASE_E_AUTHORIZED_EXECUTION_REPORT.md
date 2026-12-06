# Phase E — Authorized Execution Gate Report

> **Current result:** the repaired fresh campaign is complete under fingerprint `7c5709055610849860d4c70f22ba2275b7b503163af6a0d3d711453767e94eb6`. This report's earlier NO-GO state describes the preceding aborted campaign, not the current campaign. See [PHASE_E_CONFIRMATORY_RESULTS.md](./PHASE_E_CONFIRMATORY_RESULTS.md) for final results and scope.

## Previous campaign

- Previous campaign fingerprint: `d5738d9025997e2f7d031881ec480a2f6ea910ef29f382cab2ae10fb64ebec5d`
- Preserved evidence: `docs/upgrade/evidence/phase-e-campaign-previous-d573/`

## Post-repair campaign

- New campaign fingerprint: `c4d37de71d81ee0588447c45fc313e925ff9c45417d5a7a22f173d3c41f3febd`
- 60 layouts and 1,800 PENDING observations.
- Zero attempts and zero route outputs.
- Standalone campaign verification passes.

## Validator interruption closure

- Real SIGINT while a router was running: PASS.
- Real SIGKILL while a runner held a router process: PASS.
- Real SIGINT/SIGKILL while a separate validator is active: PASS in the post-repair disposable test scope; validator PID and process group are recorded, and cleanup/resume are tested.

## Authorization and execution status

The preceding status is historical and was superseded by the owner authorization for the repaired campaign.

## Historical initial authorized campaign outcome — 2026-12-05

- Authorized fingerprint: `530ad38553d0988a9231e3d562f4d99068f45ca4703a23a7d8647eeeb15b4958`.
- Authorization verified with `benchmarks/scored_authorization.py verify`.
- The scored runner started with the frozen schedule and ledger.
- Execution stopped after independent validation of a frozen E2 config failed with `INVALID: unknown config key CONGESTION_ALPHA`.
- Partial ledger: 939 `VALIDATION_ERROR`, 2 `INTERRUPTED`, 859 `PENDING`, 0 `RUNNING`; 941 immutable route attempt artifacts.
- The runner and managed child processes are stopped; the campaign lock is released.
- **Technical readiness at that point:** NO-GO until the physical validator correctly handled the frozen congestion keys. The validator was subsequently repaired before the separate fresh campaign.
- **Resume:** prohibited. Preserve the partial ledger and artifacts; repair and version the campaign, then obtain fresh owner authorization.

## Final fresh campaign outcome

- Fresh fingerprint: `7c5709055610849860d4c70f22ba2275b7b503163af6a0d3d711453767e94eb6`; owner authorization was created and verified against that exact identity.
- The frozen 600 E1 + 1,200 E2 schedule completed in 2,020 seconds. Ledger: 1,710 complete, 90 valid incomplete, one attempt per observation, and zero validator or infrastructure failures.
- All 1,800 outputs passed independent semantic validation. No retries, timeouts, interruptions, or missing outputs occurred.
- Operational execution acceptance: PASS. Broad negotiated-congestion acceptance: LIMITED/NO-GO because every layout has one net.
- The older `530ad385...` campaign remains aborted, preserved, and non-resumable.
