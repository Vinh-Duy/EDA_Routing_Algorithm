# Phase E — Scored Authorization Report

Authorization is fail closed and unavailable for the actual held-out campaign in this session.

`benchmarks/scored_authorization.py create-disposable` creates a disposable synthetic authorization. `verify` binds approval to the campaign protocol and canonical campaign fingerprint.

The runner rejects `mode: scored` unless both `--scored` and matching `--authorization` are supplied. No live authorization file is stored with the 60-layout campaign.
