# Phase E — Resume and Locking Report

An exclusive `fcntl.flock` lock protects one-worker execution by ledger. Resume verifies the manifest SHA-256 and exact observation schedule. RUNNING observations are reconciled as INTERRUPTED before retry. Existing completed observations are protected from replacement. Attempts are append-only and unique.

Duplicate IDs fail before ledger creation. Concurrent invocations on the same lock are rejected when truly simultaneous. Parallel workers are not supported.
