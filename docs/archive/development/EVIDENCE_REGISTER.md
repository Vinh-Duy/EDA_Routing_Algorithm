# Evidence Register

| Artifact | Purpose | Status |
|---|---|---|
| `build/upgrade-baseline/status.txt` | Starting branch/status snapshot | Recorded |
| `build/upgrade-baseline/head.txt` | Starting HEAD | Recorded |
| `build/upgrade-baseline/branch.txt` | Starting branch | Recorded |
| `build/upgrade-baseline/working-tree.patch` | Preservation of starting unstaged/staged changes | Recorded |
| `build/upgrade-baseline/source-hashes.txt` | Starting source/evidence hash inventory | Recorded |
| `build/upgrade-baseline/toolchain.txt` | Compiler/Python/Make versions | Recorded |
| `build/upgrade-baseline/make-test.log` | Build and test baseline | PASS; 26 C++ groups, 36 Python tests, 2 skips |
| `build/upgrade-baseline/sanitize.log` | ASan/UBSan baseline | PASS; 26 C++ groups |
| `build/upgrade-baseline/cli-smoke.log` | CLI smoke baseline | PASS; 24 cases, 30 observations |
| `build/upgrade-baseline/evidence.log` | Historical evidence verification | PASS; archived measurements unchanged |
| `build/upgrade-baseline/post-randomized-tests.log` | Full suite after randomized selector test | PASS; 27 C++ groups, 36 Python tests, 2 skips |
| `build/upgrade-baseline/post-randomized-sanitize.log` | Post-change ASan/UBSan gate | PASS; 27 C++ groups |
| `build/upgrade-baseline/post-randomized-cli-smoke.log` | Post-change CLI smoke gate | PASS; 24 cases, 30 observations |
| `build/upgrade-baseline/post-randomized-evidence.log` | Post-change evidence preservation gate | PASS |
| `build/upgrade-feedback/status.txt` | Feedback-cycle starting state | Recorded |
| `build/upgrade-feedback/head.txt` | Feedback-cycle HEAD | Recorded |
| `build/upgrade-feedback/source-hashes.txt` | Feedback-cycle source hashes | Recorded |
| `build/upgrade-feedback/make-test-after-random-full.log` | Full suite including 500/200 differential and physical tests | PASS; 29 C++ groups, 40 Python tests, 2 skips |
| `build/upgrade-feedback/sanitize.log` | Phase C ASan/UBSan gate | PASS; 29 C++ groups |
| `build/upgrade-feedback/cli-smoke.log` | Legacy CLI smoke after Phase C | PASS; 24 cases, 30 observations |
| `build/upgrade-feedback/evidence.log` | Historical evidence after Phase C | PASS |
| `build/upgrade-feedback/final-make-test.log` | Final full suite | PASS; 29 C++ groups, 40 Python tests, 2 skips |
| `build/upgrade-feedback/final-sanitize.log` | Final ASan/UBSan gate | PASS; 29 C++ groups |
| `build/upgrade-feedback/final-cli-smoke.log` | Final CLI smoke gate | PASS; 24 cases, 30 observations |
| `build/upgrade-feedback/final-evidence.log` | Final historical evidence gate | PASS |
| `build/phase-b/raw_runs.csv` | Paired 6-layout Phase B measurements | Recorded; 30 rows per strategy |
| `build/phase-b/raw/` | Raw repeated/multi-source JSON outputs | Recorded |
| `build/phase-c-independent-audit/` | Independent Phase C audit state, hashes, tests, sanitizers, smoke, evidence | Recorded |
| `docs/upgrade/PHASE_C_INDEPENDENT_ACCEPTANCE_AUDIT.md` | Independent audit report | COMPLETE |
| `docs/upgrade/PHASE_C_INDEPENDENT_FINDINGS.json` | Independent defect and repair register | COMPLETE |
| `docs/upgrade/PHASE_D_NEGOTIATED_CONGESTION_SPEC.md` | Phase D mathematical model | COMPLETE |
| `build/phase-d-baseline/make-test-phase-d.log` | Full Phase D test gate | PASS; 31 C++ groups, 49 Python tests, 2 skips |
| `build/phase-d-baseline/sanitize.log` | Phase D ASan/UBSan gate | PASS; 31 C++ groups |
| `build/phase-d-baseline/cli-smoke.log` | Phase D CLI smoke gate after rebuild | PASS; 24 cases, 30 observations |
| `build/phase-d-baseline/evidence.log` | Historical evidence verification after Phase D | PASS |
| `build/phase-d-screening/raw_runs.csv` | 3-fixture x 4-variant bounded screening | Recorded; post-repair reroute counters; no superiority claim |
| `benchmarks/phase_e/heldout/dataset-manifest.json` | 60-layout synthetic held-out freeze | Recorded; no routing outcomes |
| `benchmarks/phase_e/heldout/observation-schedule.json` | 1,800-observation schedule | Reconciled |
| `benchmarks/phase_e/heldout/scored-ledger.json` | All-PENDING scored ledger | 1,800 PENDING; zero attempts/outputs |
| `docs/upgrade/evidence/phase-e-campaign/campaign.json` | Campaign fingerprint and file references | Recorded |
| `build/phase-e-final-readiness/process-control.log` | Real SIGINT/SIGKILL process recovery tests | PASS; 2 tests |
| `build/phase-e-final-readiness/make-test.log` | Final full regression | PASS; 32 C++ groups, 64 Python tests, 2 skips |
| `build/phase-e-final-readiness/sanitize.log` | Final sanitizer | PASS; 32 C++ groups |
| `build/phase-e-final-readiness/cli-smoke.log` | Final CLI smoke | PASS; 24 cases, 30 observations |
| `build/phase-e-final-readiness/campaign-verifier.log` | Final 1,800-observation reconciliation | PASS |
| `docs/upgrade/evidence/phase-e-campaign/scored-ledger.json` | Durable all-PENDING ledger copy | Reconciled |
| `build/phase-e-final-audit/make-test.log` | Final Phase D/E infrastructure full suite | PASS; 32 C++ groups, 57 Python tests, 2 skips |
| `build/phase-e-final-audit/end-to-end.log` | Four toy end-to-end Phase E observations | PASS; 3 complete, 1 expected incomplete control |
| `build/phase-e-end-to-end-ledger.json` | Independent toy ledger | 4 observations; no scored status |
| `docs/upgrade/evidence/phase-e-preflight/ledger.json` | Earlier 4-observation development ledger | PRESERVED; toy only |
| `build/phase-d-independent-audit/make-test.log` | Post-repair independent audit full suite | PASS; 32 C++ groups, 49 Python tests, 2 skips |
| `build/phase-d-independent-audit/sanitize.log` | Independent audit ASan/UBSan | PASS; 32 C++ groups |
| `build/phase-d-independent-audit/cli-smoke.log` | Independent audit CLI smoke | PASS; 24 cases, 30 observations |
| `build/phase-d-independent-audit/evidence.log` | Independent audit evidence verifier | PASS |
| `build/phase-e-dry-run-ledger.json` | 4 toy development observations | PASS; 4 valid statuses; not held-out |
| `build/phase-e-dry-run-manifest.json` | Development-only Phase E toy manifest | Frozen and scored mode disabled |
| `build/phase-d-screening/raw/` | Raw Phase D JSON outputs | Recorded |
| `docs/upgrade/evidence/phase-e-aborted/failure-inventory.json` | Original campaign forensic classifications | Preserved; 941 attempts, 939 validation errors, 2 interrupted |
| `docs/upgrade/evidence/phase-e-integration/config-compatibility-matrix.json` | Repaired independent physical configuration schema | All frozen E2 configurations accepted |
| `build/phase-e-candidate-20261205/owner-authorization.json` | Live owner authorization for exact fresh fingerprint | Verified; not valid for the aborted campaign |
| `docs/upgrade/evidence/phase-e-candidate-20261205/campaign.json` | Frozen fresh campaign identity and fingerprint | `7c5709055610849860d4c70f22ba2275b7b503163af6a0d3d711453767e94eb6` |
| `benchmarks/phase_e/candidate_20261205/scored-ledger.json` | Final ledger for the fresh scored schedule | Completed; 1,710 complete, 90 incomplete; 1,800 attempts |
| `benchmarks/phase_e/candidate_20261205/attempts/` | Immutable fresh campaign route outputs | 1,800 outputs; one per scheduled observation |
| `benchmarks/phase_e/candidate_20261205/analysis/observations.csv` | Per-observation runtimes, validation, outcomes, and metrics | 1,800 rows; machine-readable |
| `benchmarks/phase_e/candidate_20261205/analysis/layout-paired-comparisons.csv` | Layout-level paired metrics | Repetitions aggregated within layout |
| `benchmarks/phase_e/candidate_20261205/analysis/primary-analysis.json` | Frozen primary metrics, intervals, and methodological limitations | Reproducible analysis; no aborted-campaign data |
| `benchmarks/phase_e/candidate_20261205/analysis/e1-selector-summary.png` | E1 selector comparison figure | Generated from fresh observations |
| `benchmarks/phase_e/candidate_20261205/analysis/e2-complete-zero-overflow.png` | E2 zero-overflow completion figure | Generated from fresh observations; single-net limitation applies |
| `benchmarks/phase_e/candidate_20261205/analysis/e3-grid-size-work.png` | Descriptive grid-size/work figure | Synthetic 20-126 vertex range only |
| `benchmarks/phase_e_multinet/` | Owner-authorized 48-layout, 960-observation supplementary corpus | PARTIAL STOP; 909 attempted, 51 pending, 20 process errors, 1 interrupted |
| `benchmarks/generate_phase_e_multinet.py` | Independent multi-net corpus generator | Development and freeze code |
| `benchmarks/verify_phase_e_multinet.py` | Independent corpus, witness, schedule, ledger, and fingerprint verifier | PASS |
| `build/multinet-development/pilot-results.json` | 10-layout, 40-observation bounded D0-D3 development pilot | Development-only; not confirmatory |
| `build/multinet-regression.log` | Post-multinet full suite and sanitizer capture | PASS; 32 C++ groups, 73 Python tests, 2 skips; 32 sanitizer groups |
| `docs/upgrade/PHASE_E_MULTINET_DESIGN_AND_PROTOCOL.md` | Supplementary protocol and experimental design | Frozen |
| `docs/upgrade/PHASE_E_MULTINET_FEASIBILITY_REPORT.md` | Witness, infeasibility, unknown-feasibility, and contention evidence | 36 feasible, 6 infeasible, 6 unknown |
| `docs/upgrade/PHASE_E_MULTINET_READINESS_REPORT.md` | Technical readiness and authorization procedure | Replacement execution completed; no further cycle |
| `docs/upgrade/PHASE_E_MULTINET_ACCEPTANCE_MATRIX.json` | Machine-readable multi-net acceptance state | Fingerprint 57754ddb56e3d39946a133bfbebaafd1bdd19c4bac4807eb796271abe41de4f6 |
| `build/phase-e-candidate-20261205/final-verifier.json` | Final campaign reconciliation and source-fingerprint check | PASS; completed campaign, 1,800 attempts, zero errors |
| `docs/upgrade/evidence/phase-e-candidate-20261205/execution-summary.json` | Execution timestamps, per-variant results, validator outcome, and fingerprints | 2,020 seconds; exact campaign reconciliation |
| `docs/upgrade/PHASE_E_CONFIRMATORY_RESULTS.md` | Phase E quantitative report and final scope verdict | Operational PASS; broad E2 congestion claims LIMITED/NO-GO |
| `build/phase-e-candidate-20261205/python-tests.log` | Full regression after process-control test race fix | PASS; 32 C++ groups, 73 Python tests, 2 optional skips |
| `build/phase-e-final-readiness/sanitize.log` | C++ ASan/UBSan gate | PASS; 32 C++ groups |
| `docs/upgrade/PHASE_E_FINAL_TECHNICAL_READINESS_AUDIT.md` | Final operational and scientific acceptance decision | Operational PASS; E2 inter-net congestion LIMITATION/NO-GO |
| `docs/upgrade/PHASE_E_AUTHORIZED_EXECUTION_REPORT.md` | Authorization and execution history | Updated with completed fresh-campaign outcome; old failed campaign remains historical |
| `build/phase-e-multinet/owner-authorization.json` | Live owner authorization for exact multi-net fingerprint | VERIFIED |
| `docs/upgrade/evidence/phase-e-multinet/execution-status.json` | Partial execution timestamps and ledger reconciliation | STOPPED_MANDATORY_BLOCKER |
| `docs/upgrade/PHASE_E_MULTINET_EXECUTION_REPORT.md` | Execution account and corpus parser blocker | 909 attempts; no confirmatory completion |
| `docs/upgrade/PHASE_E_MULTINET_FINAL_RESULTS.md` | Confirmatory result state | NOT_AVAILABLE_DUE_BLOCKER |
| `docs/upgrade/PHASE_E_MULTINET_STATISTICAL_ANALYSIS.md` | Frozen analysis protocol status | NOT_RUN_CONFIRMATORILY |
| `docs/upgrade/PHASE_E_MULTINET_LIMITATIONS.md` | Malformed layout and partial-campaign limitations | DOCUMENTED |
| `benchmarks/phase_e_multinet_replacement/` | Repaired replacement corpus | 48 layouts, 960 completed observations, 960 outputs |
| `benchmarks/generate_phase_e_multinet_replacement.py` | Predetermined-seed replacement generator | Seed 2026121208 |
| `benchmarks/parse_layout_config.cpp` | Actual C++ layout/config parser-only harness | 48/48 replacement layouts accepted |
| `benchmarks/verify_phase_e_multinet_replacement.py` | Independent replacement structural and witness verifier | PASS |
| `build/multinet-negative/` | Missing/duplicate/mismatched parser negative controls | All rejected |
| `build/multinet-negative/ledger.json` | Disposable systemic fail-fast campaign | Second observation remained PENDING |
| `build/multinet-replacement-development/` | Bounded four-variant development integration | 20 observations, 12 complete, 8 incomplete |
| `build/multinet-replacement-make-test.log` | Final repaired-suite and sanitizer evidence | PASS; 80 Python tests, 32 C++ groups, 32 sanitizer groups |
| `docs/upgrade/PHASE_E_MULTINET_CORPUS_REPAIR_AND_ACCEPTANCE.md` | Final corpus repair and freeze report | Fingerprint 674e2ef65791b274d9ea1fd94de8cd1485f5e6c95ed3f46ef13ad07c7ebf3866 |
| `docs/upgrade/evidence/phase-e-multinet-aborted/` | Durably copied failed campaign manifest, ledger, authorization, and campaign | PRESERVED |
| `benchmarks/phase_e_multinet_replacement/scored-ledger.json` | Final replacement scored ledger | 780 complete, 180 incomplete, 960 attempts |
| `benchmarks/phase_e_multinet_replacement/attempts/` | Immutable replacement route outputs | 960 outputs |
| `benchmarks/phase_e_multinet_replacement/analysis/observations.csv` | Per-observation replacement analysis | 960 rows |
| `benchmarks/phase_e_multinet_replacement/analysis/primary-analysis.json` | Primary and secondary replacement analysis | Layout-bootstrap results |
| `benchmarks/phase_e_multinet_replacement/analysis/layout-paired-comparisons.csv` | Layout-level paired primary table | 48 layouts × variants |
| `build/phase-e-multinet-replacement/owner-authorization.json` | Live replacement owner authorization | VERIFIED fingerprint 674e2e... |
| `build/phase-e-multinet-replacement/final-verifier.json` | Final 960-observation reconciliation | PASS; zero pending/running/errors |
| `docs/upgrade/evidence/phase-e-multinet-replacement/execution-status.json` | Final execution timestamps and counts | COMPLETED |
| `docs/upgrade/PHASE_E_MULTINET_EXECUTION_REPORT.md` | Replacement execution account | COMPLETED 960/960 |
| `docs/upgrade/evidence/phase-e-multinet-replacement/execution-summary.json` | Final execution timestamps and reconciled counts | COMPLETED 960/960 |
| `docs/upgrade/PHASE_E_MULTINET_FINAL_RESULTS.md` | Confirmatory quantitative results | 100% feasible primary; zero effects |
| `docs/upgrade/PHASE_E_MULTINET_STATISTICAL_ANALYSIS.md` | Layout-paired bootstrap analysis | 10,000 replicates |
| `docs/upgrade/PHASE_E_MULTINET_LIMITATIONS.md` | Scope and interpretive limitations | Synthetic bounded negative finding |
| `docs/upgrade/PHASE_E_MULTINET_FINAL_ACCEPTANCE_MATRIX.json` | Final acceptance state | SUPPORTED_NEGATIVE_MULTI_NET_FINDING; Phase E closed |
| `docs/upgrade/PHASE_E_MULTINET_SCOPE_CLOSURE.md` | Final Phase E scope closure | No additional algorithms or campaigns |
| `build/phase-h-make-ci.log` | Independent local CI target | 82 Python tests passed, 2 optional skips; CLI smoke passed |
| `build/phase-h-make-test.log` | Independent clean full regression gate | 32 C++ groups, 82 Python tests, 2 skips |
| `build/phase-h-sanitize.log` | Independent final sanitizer gate | 32 C++ groups passed |
| `build/phase-h-python-suite.log` | Independent Python suite capture | 82 tests, 2 optional skips |
| `build/phase-h-make-ci.log` | Independent local CI target | Passed 82 Python tests and CLI smoke |
| `build/phase-h-clean-source-summary.json` | Isolated clean-source reproduction summary | Build, legacy, physical, validator, visualization, and smoke passed |
| `build/phase-h-verified-route.png` | Clean-source static visualization route | Generated and inspected |
| `docs/upgrade/PHASE_H_FINAL_INDEPENDENT_RELEASE_AUDIT.md` | Final independent release audit | READY FOR OWNER-APPROVED RELEASE WITH DOCUMENTED LIMITATIONS |
| `docs/upgrade/PHASE_H_FINAL_ACCEPTANCE_MATRIX.json` | Machine-readable final release verdict | Phase H closed |
| `README.md` | Professional project landing page | Updated evidence-backed scope and quick-start |
| `build/phase-fg-make-test.log` | Final Phase F/G C++ and Python gate | 32 C++ groups, 82 Python tests, 2 optional skips |
| `build/phase-fg-sanitize.log` | Final ASan/UBSan gate | 32 C++ groups passed |
| `build/phase-fg-verified-route.png` | Static visualization of a validated route | Generated and link-tested |
| `build/phase-fg-cli-smoke.log` | Representative CLI/validator/benchmark smoke gate | 24 routing cases, 30 benchmark observations, zero errors |
| `docs/ARCHITECTURE.md` | Source/component architecture | Added |
| `docs/ALGORITHMS.md` | Implemented algorithm definitions | Added |
| `docs/REPRODUCTION.md` | Clean build, tests, visualization, campaign verification | Added |
| `docs/TECHNICAL_REPORT.md` | Coherent final engineering report | Added |
| `docs/portfolio/PROJECT_PORTFOLIO.md` | Portfolio and interview material | Added |
| `CHANGELOG.md` | Engineering and evidence changelog | Added |
| `docs/RELEASE_NOTES.md` | Suggested release summary | Added |
| `docs/RELEASE_CHECKLIST.md` | Owner-reviewed release gate | Added |
| `benchmarks/figures/multinet-low-feasible-d0.png` | Static visualization of a real validated route | Generated from preserved attempt artifact |
