# Decision Log

| Date | Decision | Rationale |
|---|---|---|
| 2026-12-04 | Preserve working tree and historical artifacts before changes | Explicit project rule; existing modifications may belong to the user. |
| 2026-12-04 | Treat baseline measurements as historical/current separately | Evidence hashes differ from current source for archived suites. |
| 2026-12-04 | Keep repeated nearest-terminal selector as explicit baseline | Allows isolated differential testing and exact behavior comparison. |
| 2026-12-04 | Keep legacy route exclusive-cell semantics unchanged | Backward compatibility and non-negotiable preservation rule. |
| 2026-12-04 | Defer capacity-mode implementation until baseline audit evidence is complete | Phase dependency; do not mix cost-model changes with legacy correctness. |
