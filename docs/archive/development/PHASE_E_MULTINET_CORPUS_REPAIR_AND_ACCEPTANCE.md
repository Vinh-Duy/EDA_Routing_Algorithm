# Phase E Multi-Net — Corpus Repair and Acceptance

## Repair outcome

A replacement frozen campaign was generated under `benchmarks/phase_e_multinet_replacement/` with a predetermined seed `2026121208`. It does not route held-out layouts and creates no authorization.

Canonical fingerprint: `674e2ef65791b274d9ea1fd94de8cd1485f5e6c95ed3f46ef13ad07c7ebf3866`.

## Root causes and source locations

The failed layout `infeasible_control_05.txt` had source IDs 1,2,3 but only target IDs 2,3. `place_layout()` constructed Net1 without a target and the independent verifier checked source/target sets incorrectly or only counted the layout's witness set. `readLayout()` later rejects the malformed instance because it requires each source to have a matching target. The verifier has now been replaced for the new corpus by an independent structural pass plus the actual C++ production parser.

The generator defect was in `benchmarks/generate_phase_e_multinet.py`: infeasible Net1 placement could emit only `S1` and still be certified structurally. The replacement generator is `benchmarks/generate_phase_e_multinet_replacement.py`. It always emits matching source/target pins and rejects incomplete construction.

The old runner classified a nonzero parser exit as `PROCESS_ERROR` but did not stop additional observations. `benchmarks/phase_e_runner.py` now sets a systemic failure and stops scheduling when a router process exits 1 or reports `ERROR:`.

## Failed-campaign preservation

The prior 909 attempted observations, 889 route outputs, original ledger classifications, schedule, manifest, authorization, corpus, and campaign evidence remain separately preserved under `docs/upgrade/evidence/phase-e-multinet-aborted/` and `benchmarks/phase_e_multinet/attempts/`. They were not rewritten or mixed into the replacement.

Original ledger reconciliation remains:

- 760 `COMPLETED_COMPLETE`
- 128 `COMPLETED_INCOMPLETE`
- 20 `PROCESS_ERROR`
- 1 `INTERRUPTED`
- 51 `PENDING`

All 20 process errors are attributable to `infeasible_control_05`. Its malformed layout reproduced under the production executable with exit 1:
`ERROR: Layout needs at least one complete source/target pair`.

## Replacement corpus validation

- 48/48 layouts independent structurally valid
- 48/48 layouts accepted by `build/multinet-layout-config-parser`, using `readLayoutFile()` and `readPhysicalConfig()` from the production C++ implementation
- 48/48 manifest net counts and terminal counts reconciled
- 36/36 feasible witnesses independently accepted by `validate_physical.py`
- Six complete-barrier infeasibility certificates preserved
- Six unknown-feasibility stress layouts preserved
- Net counts: 2 = 9, 3 = 14, 4 = 19, 5 = 5, 6 = 1
- 960 scheduled observations, all PENDING
- Zero replacement route outputs and zero attempts

Negative controls for missing source, missing target, mismatched identifiers, and duplicate identifiers all returned parser exit 1. A disposable two-observation campaign demonstrated that the first parser failure stopped the runner while the second observation remained PENDING.

## Development integration

Five development-only fixtures, separate from the replacement corpus, exercised D0-D3 through the actual layout/config parser, executable, runner, ledger, and independent validator: 20 observations, 12 complete and 8 incomplete, zero parser or infrastructure failures.

A valid infeasible control reached routing and returned incomplete outcomes rather than failing during layout parsing.

## Regression status

Actual final checks passed: 32 C++ test groups, 80 Python tests (2 optional Plotly skips), and 32 ASan/UBSan C++ groups. The targeted replacement, negative-control, production-parser, fail-fast, and process-control tests are included in the suite.

## Freeze and readiness

The replacement campaign is frozen at 48 layouts and 960 PENDING observations with no live authorization. The old authorization is not reusable.

**Technical readiness: GO for a later fresh owner authorization and execution, NO execution in this repair session.**

## Next authorized execution

The campaign was subsequently authorized and executed successfully for fingerprint `674e2ef65791b274d9ea1fd94de8cd1485f5e6c95ed3f46ef13ad07c7ebf3866`. The historical authorized execution command was:

```sh
python3 benchmarks/phase_e_runner.py --scored \
  --campaign docs/upgrade/evidence/phase-e-multinet-replacement/campaign.json \
  --authorization build/phase-e-multinet-replacement/owner-authorization.json \
  --manifest benchmarks/phase_e_multinet_replacement/observation-schedule.json \
  --ledger benchmarks/phase_e_multinet_replacement/scored-ledger.json \
  --timeout 30
```
