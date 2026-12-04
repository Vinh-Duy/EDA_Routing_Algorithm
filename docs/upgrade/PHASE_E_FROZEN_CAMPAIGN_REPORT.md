# Phase E — Frozen Campaign Report

## Status

The synthetic campaign is frozen and verified. Live scored execution remains NO-GO and no held-out observation has been executed.

## Exact campaign

- 60 unique synthetic held-out layouts:
  - 12 certified-tiny layouts;
  - 12 sparse layouts;
  - 12 dense layouts;
  - 12 multilayer/scaling layouts;
  - 12 control layouts.
- E1: 60 × 2 × 5 = 600 observations.
- E2: 60 × 4 × 5 = 1,200 observations.
- E3 derives strata measures from E1/E2.
- E4 uses 12 exact fixture areas for certification only.
- Combined schedule: 1,800 observations.

## Provenance

The campaign fingerprint is `d40a8fabe903c10110a2765d7eb779664695a83b8ee5e5d23485b594a1fe80a2`. It is verifiable with `python3 benchmarks/verify_phase_e_campaign.py`. The ledger contains exactly 1,800 PENDING observations, no attempts, and no route outputs.

## Pilot estimate

- E1 pilot: 6 runs, median 15.625 ms.
- E2 development screening: 12 runs, median 10.920 ms.
- Approximate router-only projection: 600 E1 observations × 15.625 ms plus 1,200 E2 observations × 10.920 ms = approximately 22.7 seconds before validation and host overhead.

This is a bounded pilot, not a performance guarantee.
