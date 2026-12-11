# Phase D Required Repairs

All reproduced localized defects in this audit are repaired:

- initial routing excluded from reroute counters;
- D2 history existing-value arithmetic overflow guarded;
- oscillation signatures include route structure and D2 history;
- D3 diagnostic trace records selected nets and usage size;
- initial routing is bounded by the runtime budget.

The remaining open items are scope/evidence limitations, not demonstrated correctness defects:

- demand greater than one;
- general multi-net exact optimization;
- randomized capacity corpus;
- public benchmark adaptation;
- hosted CI.
