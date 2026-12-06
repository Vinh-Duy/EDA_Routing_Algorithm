# Phase E — Frozen Campaign Report

> **Status update:** this report records the original freeze of campaign `530ad38553d0988a9231e3d562f4d99068f45ca4703a23a7d8647eeeb15b4958`. That campaign later aborted and must not be resumed. A separate fresh campaign, fingerprint `7c5709055610849860d4c70f22ba2275b7b503163af6a0d3d711453767e94eb6`, was owner-authorized and completed; see [PHASE_E_CONFIRMATORY_RESULTS.md](./PHASE_E_CONFIRMATORY_RESULTS.md).

## Status at original freeze (historical)

At this report's original freeze, the synthetic campaign was verified with 1,800 PENDING observations and no attempts or route outputs. This is the authorization-time snapshot, not the final ledger state.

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

The original campaign fingerprint is `530ad38553d0988a9231e3d562f4d99068f45ca4703a23a7d8647eeeb15b4958`. Its initial all-PENDING state is preserved in the original freeze evidence. Its live execution later failed on validator/config integration and it is not resumable.

## Pilot estimate

- E1 pilot: 6 runs, median 15.625 ms.
- E2 development screening: 12 runs, median 10.920 ms.
- Approximate router-only projection: 600 E1 observations × 15.625 ms plus 1,200 E2 observations × 10.920 ms = approximately 22.7 seconds before validation and host overhead.

This is a bounded pilot, not a performance guarantee.
