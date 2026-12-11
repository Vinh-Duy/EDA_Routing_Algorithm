# Phase D — Implementation Acceptance Criteria

Phase D production implementation is not authorized by this session.

Implementation may proceed only after a separate review and must demonstrate:

- transaction rollback for failed reroutes;
- no stale, negative, or double-counted usage;
- consistent per-net and per-resource ownership;
- invalid-solution exclusion from incumbents;
- deterministic replay;
- bounded iterations and runtime;
- independent overflow and static-objective recomputation;
- best-so-far evidence on timeout/error;
- explicit oscillation and stagnation handling;
- matched D0/D1/D2/D3 development tests;
- full legacy and Phase C regression passes;
- sanitizer and CLI success.

No convergence or global-optimality claim is accepted without proof or exact reference support.
