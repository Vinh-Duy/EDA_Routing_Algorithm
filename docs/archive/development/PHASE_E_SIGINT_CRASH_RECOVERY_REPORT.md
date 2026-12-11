# Phase E — SIGINT and Crash-Recovery Report

## Tested cases

- SIGINT while a fake router is running: PASS.
- SIGKILL of the runner while a fake router is running: PASS verified session recovery on resume.
- Process-group cleanup: PASS for the tested session leader and descendant.
- Interruption ledger transition: PASS to INTERRUPTED.
- Previous attempt immutability: PASS.

## Not tested

- SIGINT specifically during independent validator execution.
- Abrupt runner death during validator execution.
- Real SIGINT/crash during artifact fsync or ledger os.replace.
- Parallel worker crash recovery.

These are documented scope limits, not claimed guarantees.
