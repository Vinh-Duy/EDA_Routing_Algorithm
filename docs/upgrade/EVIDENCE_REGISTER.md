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
