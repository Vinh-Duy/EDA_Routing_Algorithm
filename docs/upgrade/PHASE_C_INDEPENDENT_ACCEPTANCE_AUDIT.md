# Independent Phase C Acceptance Audit

## Scope

This audit independently inspected the Phase C implementation, specification, validator, exact oracle, and tests at HEAD `94adcb68bc37d1271cc3c9a7b68b0b1944ab8992` plus the audited repairs.

## Phase B spot-check

The existing `build/phase-b/raw_runs.csv` contains 30 repeated rows, 30 multisource rows, and 6 equivalence rows. The raw observations cover six unique layouts and five repetitions per strategy per layout. Recomputed means:

- repeated nodes: 36.833333
- multisource nodes: 30.166667
- reduction: 18.099%

This result is a fixed 6-layout regression sample, not an industrial or general runtime claim. All 30 raw wall-clock and internal rows are paired by layout and selector. Existing evidence has no timeout or process-error rows.

## Independent implementation findings

The following defects were found and repaired:

1. **Critical:** partial net resources were committed before net completion. Resource commitment is now transactional and occurs only after every terminal in the net is connected.
2. **High:** planar canonicalization used a potentially colliding hash expression. It now uses lexicographic vertex comparison.
3. **High:** cross-net terminal ownership was unspecified and not enforced. The specification and implementation now reserve foreign terminal cells.
4. **High:** config parsing accepted duplicates, trailing tokens, missing required keys, and unbounded values. These are now rejected.
5. **Medium:** the validator was strengthened for malformed output, foreign terminals, disconnected route components, and metric types.

## Oracle verification

The existing path-enumeration oracle is complete for simple two-terminal paths in bounded one-net layouts. A genuinely separate resource-subset oracle enumerates simple-path combinations and canonical edge resources, and agrees with it on the horizontal, VIA, and blocked-edge fixtures.

Supported scope remains bounded:

- one to three nets in the subset oracle,
- one/two-terminal layouts in its current implementation,
- 100,000 enumeration limit,
- no solver timeout interpreted as infeasibility.

## Validator negative controls

Independent mutations covered disconnected components, diagonal movement, out-of-bounds movement, invalid layer transitions, duplicate resources, incorrect overflow, incorrect objective, malformed edges, malformed success flags, duplicate config keys, trailing config tokens, duplicate edge resources, and excessive costs. The suite observed semantic rejection rather than parser crashes for the intended cases.

## Final verdict

**GO WITH EXPLICIT LIMITATIONS** for the bounded Dijkstra-only Phase C abstraction. A critical defect remains closed. The implementation is not a general physical-router and has no multi-net exact optimum oracle or randomized high-scale capacity campaign.
