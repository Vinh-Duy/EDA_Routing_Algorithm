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
| `build/phase-b/raw_runs.csv` | Paired 6-layout Phase B measurements | Recorded; 30 rows per strategy |\n| `build/phase-c-independent-audit/` | Independent Phase C audit state, hashes, tests, sanitizers, smoke, evidence | Recorded |\n| `docs/upgrade/PHASE_C_INDEPENDENT_ACCEPTANCE_AUDIT.md` | Independent audit report | COMPLETE |\n| `docs/upgrade/PHASE_C_INDEPENDENT_FINDINGS.json` | Independent defect and repair register | COMPLETE |\n| `docs/upgrade/PHASE_D_NEGOTIATED_CONGESTION_SPEC.md` | Design-only Phase D model | COMPLETE; no implementation |
| `build/phase-b/raw/` | Raw repeated/multi-source JSON outputs | Recorded |
