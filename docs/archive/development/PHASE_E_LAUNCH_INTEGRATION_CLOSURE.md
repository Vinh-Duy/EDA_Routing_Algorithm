# Phase E — Launch Integration Closure

## Root cause

E1 legacy observations have `config: null`. The runner previously called `Path(obs['config'])` for every observation and crashed before command construction.

## Repair

A shared `prepare_observation()` function now:

- accepts E1 `config: null`;
- requires a valid E2 configuration;
- rejects unknown variants and malformed configurations;
- constructs legacy and physical commands through the production runner;
- keeps optional configuration out of hashing and opening for E1.

## Verification

- Exhaustive schedule preparation: 600 E1 and 1,200 E2 observations, 1,800 total, 0 exceptions.
- Six disposable E2E cases: E1 repeated, E1 multisource, D0, D1, D2, D3 passed.
- Full suite: 32 C++ groups and 70 Python tests, 2 optional skips.
- Sanitizer suite: 32 C++ groups passed.
- Router/validator process-control suites passed.
- Campaign verifier: 1,800 PENDING, zero attempts, zero route outputs.

## Fingerprint

Post-repair campaign fingerprint: `530ad38553d0988a9231e3d562f4d99068f45ca4703a23a7d8647eeeb15b4958`.

The previous campaign snapshot is preserved separately. No live authorization was created and no held-out route was executed.
