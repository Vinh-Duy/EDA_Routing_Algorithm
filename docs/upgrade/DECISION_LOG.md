# Decision Log

| Date | Decision | Rationale |
|---|---|---|
| 2026-12-04 | Preserve working tree and historical artifacts before changes | Explicit project rule; existing modifications may belong to the user. |
| 2026-12-04 | Treat baseline measurements as historical/current separately | Evidence hashes differ from current source for archived suites. |
| 2026-12-04 | Keep repeated nearest-terminal selector as explicit baseline | Allows isolated differential testing and exact behavior comparison. |
| 2026-12-04 | Keep legacy route exclusive-cell semantics unchanged | Backward compatibility and non-negotiable preservation rule. |
| 2026-12-04 | Defer capacity-mode implementation until baseline audit evidence is complete | Phase dependency; do not mix cost-model changes with legacy correctness. |
| 2026-12-04 | Implement D0-D3 only after the independent Phase C GO | Phase D depends on a defensible Phase C state model. |
| 2026-12-04 | Use integer present/history penalties and fixed 64-bit-checked arithmetic | Keeps the search model deterministic and overflow-auditable. |
| 2026-12-04 | Treat full reroute and selective reroute as separate variants | Preserves meaningful experimental isolation. |
| 2026-12-04 | Preserve all candidate routes in a transaction with rollback | Prevents stale usage and invalid incumbents. |
| 2026-12-05 | Preserve the first scored campaign as aborted and never resume it | Its independent validator rejected the frozen production configuration; original ledger classifications and all 941 attempt artifacts remain forensic evidence. |
| 2026-12-05 | Execute only the separately fingerprinted, explicitly owner-authorized fresh campaign | The exact new fingerprint was verified before running the frozen schedule; no routing algorithm, configuration, seed, budget, or repetition count was changed. |
| 2026-12-05 | Accept operational completion but limit E2 scientific acceptance | Every fresh layout has one net, so the run cannot test inter-net negotiated congestion regardless of zero-overflow results. |
| 2026-12-05 | Do not advance to broad Phase F/G congestion claims | New multi-net confirmatory evidence and a reviewed protocol are required; current feasibility labels remain unknown and the exact oracle is bounded. |
| 2026-12-05 | Freeze a separate 48-layout multi-net supplement rather than reopen Phase E | It adds genuine inter-net contention while preserving both prior campaigns and their observations unchanged. |
| 2026-12-05 | Require independent witnesses/certificates and all-PENDING ledger before authorization | 36 feasible witnesses, 6 structural infeasible controls, and 6 unknown-feasibility cases provide explicit denominators without scored execution. |
| 2026-12-05 | Do not execute or authorize the multi-net held-out corpus in this session | The user explicitly froze preparation and deferred fresh authorization/scored execution. |
| 2026-12-05 | Stop the owner-authorized campaign on systematic corpus parse failure | `infeasible_control_05` lacked `T1`; 20 process errors were invalid layout evidence, so continuing was not scientifically valid. |
| 2026-12-05 | Preserve partial execution separate and require re-freezing | The blocked campaign cannot be repaired in place or resumed under its old fingerprint; a changed corpus needs a new fingerprint and fresh authorization. |
| 2026-12-05 | Accept only replacement corpus with production-parser compatibility | All 48 replacement layouts must be accepted by the actual C++ layout/config parser before freeze. |
| 2026-12-05 | Make router exit-1/parser/config failures fatal to scheduling | Malformed inputs are systemic integrity failures, not legitimate routing outcomes. |
| 2026-12-05 | Complete the replacement campaign and close multi-net research | The replacement achieved 960 valid observations; all certified-feasible variants reached 100% with no paired quality effect, so no further campaign or algorithm work is justified. |
| 2026-12-05 | Classify multi-net negotiation evidence as negative/conservative | D1/D2 added work without benefit and D3 matched D0 work/quality in certified feasible layouts. |
| 2026-12-05 | Close project engineering in Phase F/G | Preserve algorithms and campaigns; improve docs, visualization, CI, packaging, and release readiness without speculative optimization or additional research. |
| 2026-12-05 | Repair release blockers and close in Phase H | Fix `make clean`, legacy validator CLI documentation, and process-control test timing. Do not add algorithms or rerun campaigns. |
| 2026-12-05 | Leave licensing and hosted CI to the owner | No license was selected and no hosted workflow execution was claimed. |
