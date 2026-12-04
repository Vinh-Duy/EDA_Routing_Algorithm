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
