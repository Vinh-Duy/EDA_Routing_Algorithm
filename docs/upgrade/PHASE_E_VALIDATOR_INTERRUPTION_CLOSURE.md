# Phase E — Validator Interruption Closure

## Validator architecture

Independent validation is a separate subprocess started by `phase_e_runner.py`. It uses `start_new_session=True`, so it is its own process group. The runner records `validator_pid`, `validator_pgid`, and validator command in the attempt ledger before waiting.

## SIGINT test

Real SIGINT was delivered to the development runner while the fake validator process was active. The validator process was observed by PID, received process-group termination from the runner's `KeyboardInterrupt` cleanup, and the observation remained immutable with status `INTERRUPTED`. No `COMPLETED` status was published.

## SIGKILL test

Real SIGKILL was delivered to the development runner while the validator was active. On resume, `recover_running_attempt()` verified the recorded validator process group, terminated it, marked the attempt `INTERRUPTED`, and protected the attempt from duplicate execution.

## Resume and artifacts

The recovery procedure does not reuse route or validator evidence. Attempts are append-only and previous attempt artifacts remain unchanged. Resume first reconciles a `RUNNING` record and ends it as `INTERRUPTED` before any retry.

## Campaign impact

Runner lifecycle repair changes protected campaign sources. The old campaign fingerprint `d5738d9025997e2f7d031881ec480a2f6ea910ef29f382cab2ae10fb64ebec5d` is preserved. The post-repair campaign fingerprint is `530ad38553d0988a9231e3d562f4d99068f45ca4703a23a7d8647eeeb15b4958`. Live scored execution is not authorized for this new campaign.

## Reproduction

```sh
python3 -m unittest -v tests.test_phase_e_process_control
python3 benchmarks/verify_phase_e_campaign.py
```
