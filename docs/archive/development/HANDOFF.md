# Handoff

## Current state

The fresh owner-authorized Phase E campaign `7c5709055610849860d4c70f22ba2275b7b503163af6a0d3d711453767e94eb6` completed its frozen 1,800-observation schedule. Authorization was created and verified for this exact fingerprint. The campaign ledger contains 1,710 `COMPLETED_COMPLETE` and 90 `COMPLETED_INCOMPLETE` observations, with one attempt and one output per scheduled observation. All 1,800 outputs passed independent semantic validation; there were no validator errors, infrastructure errors, timeouts, interruptions, or missing outputs.

The campaign began at `2026-12-05T09:19:11Z` and ended at `2026-12-05T09:52:51Z` (2,020 seconds). No runner/router processes remain and the exclusive lock was reacquired after execution.

## Final scientific scope

- E1 repeated versus multisource is interpretable on this synthetic, single-net corpus: multisource reduced expanded nodes and searches while matching route quality on all 285 paired complete outcomes. Its runtime difference is small in absolute terms.
- All four E2 variants completed zero-overflow routes on 285/300 observations and retained 15 valid incomplete outcomes each. The variants produced identical observed completion and complete-route quality.
- Every one of the 60 layouts contains exactly one net. Consequently, this campaign does not test inter-net negotiated congestion and cannot support broad E2 congestion claims, industrial scalability, infeasibility, or global-optimality claims.
- Phase E operational execution is accepted; Phase E negotiated-congestion conclusions are limited/NO-GO pending a separately designed multi-net confirmatory corpus and protocol review.

See [PHASE_E_CONFIRMATORY_RESULTS.md](./PHASE_E_CONFIRMATORY_RESULTS.md), the machine-readable [execution summary](./evidence/phase-e-candidate-20261205/execution-summary.json), and [PHASE_E_FINAL_ACCEPTANCE_MATRIX.json](./PHASE_E_FINAL_ACCEPTANCE_MATRIX.json).

## Historical aborted campaign

The earlier fingerprint `530ad38553d0988a9231e3d562f4d99068f45ca4703a23a7d8647eeeb15b4958` remains `ABORTED_VALIDATION_INTEGRATION_FAILURE` and must never be resumed or mixed into confirmatory analysis. Its 941 original attempt artifacts and historical ledger classifications remain preserved: 939 `VALIDATION_ERROR`, 2 `INTERRUPTED`, 859 `PENDING`, and 0 `RUNNING`. Offline forensic revalidation found 320 complete structurally valid E1 outputs and 621 complete zero-overflow E2 outputs; the two historically interrupted observations had available outputs and are included in those 621 validations. These are forensic counts, not new Phase E results.

## Reproducibility and next step

The scored ledger, attempt JSON, observation CSV, paired-comparison CSV, primary-analysis JSON, figures, authorization, campaign manifest, source hashes, and execution summary are retained at the paths listed in [EVIDENCE_REGISTER.md](./EVIDENCE_REGISTER.md). The frozen campaign is complete; do not resume or rerun it.

## Phase H final release closure

Independent release audit completed at HEAD `4bba9d10a719b5d31e2c6cfb33641063fd6a15f9`. A broken `make clean` recipe, legacy validator command syntax, and flaky process-control test margins were repaired. Clean build, 32 C++ groups, 82 Python tests with 2 optional skips, 32 sanitizer groups, `make ci`, CLI smoke, clean-source reproduction, visualization, both campaign verifiers, and documentation links pass. No license file exists and none was added. Hosted CI has not executed in this session. Final verdict: **READY FOR OWNER-APPROVED RELEASE WITH DOCUMENTED LIMITATIONS**.

## Phase F/G engineering closeout

The repository now includes a static PNG routing workflow, reproducible architecture/algorithm/reproduction docs, a technical report, portfolio guide, changelog/release checklist, and bounded local CI improvements. No algorithms or historical results were changed. Generated and source evidence remain separate.

## Supplementary multi-net freeze

The original multi-net campaign `57754ddb56e3d39946a133bfbebaafd1bdd19c4bac4807eb796271abe41de4f6` was aborted after 909 attempts by malformed `infeasible_control_05`; all evidence remains preserved separately.

The repaired replacement campaign `674e2ef65791b274d9ea1fd94de8cd1485f5e6c95ed3f46ef13ad07c7ebf3866` completed all 960 observations: 780 `COMPLETED_COMPLETE`, 180 `COMPLETED_INCOMPLETE`, no overflow, timeout, process, infrastructure, validator, pending, running, or missing-output entries. It has 48 parser-compatible layouts and 36 independently witnessed feasible layouts. The primary feasible result was 100% complete zero-overflow for D0-D3, with zero paired effects and no quality benefit. D1/D2 doubled node expansion and rerouted without benefit; D3 retained D0 work in feasible cases. This is a negative/conservative negotiated-congestion result, not superiority evidence.

Phase F/G work must not claim broad congestion readiness until this separate corpus is independently reviewed, freshly authorized, executed, and analyzed. It must also remain separate from the 60-layout campaign and the abandoned campaign. See [PHASE_E_MULTINET_DESIGN_AND_PROTOCOL.md](./PHASE_E_MULTINET_DESIGN_AND_PROTOCOL.md), [PHASE_E_MULTINET_FEASIBILITY_REPORT.md](./PHASE_E_MULTINET_FEASIBILITY_REPORT.md), [PHASE_E_MULTINET_READINESS_REPORT.md](./PHASE_E_MULTINET_READINESS_REPORT.md), and [PHASE_E_MULTINET_ACCEPTANCE_MATRIX.json](./PHASE_E_MULTINET_ACCEPTANCE_MATRIX.json).
