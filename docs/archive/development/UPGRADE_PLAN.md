# Upgrade Plan

## Objective
Transform the existing educational routing project into a stronger engineering case study while preserving the repository's starting work and historical evidence.

## Dependency order

1. **Phase A — baseline audit**: preserve state, verify build/tests/sanitizers/evidence, inspect implementation, document defects.
2. **Phase B — nearest-terminal optimization**: preserve repeated Dijkstra; add and test a multi-source selector; compare behavior and work.
3. **Phase C — capacity model**: add an opt-in, independently validated physical abstraction; leave legacy mode unchanged.
4. **Phase D — congestion strategies**: add or compare negotiation strategies only after the capacity model passes.
5. **Phase E — experiments**: freeze protocol and execute confirmatory evidence.
6. **Phase F — quality/visualization/CI**: bounded architecture and visualization changes.
7. **Phase G — documentation**: portfolio and handoff reports.
8. **Independent final audit**: adversarial classification and acceptance verdict.

## Current status

- Repository baseline preserved in `build/upgrade-baseline/`.
- Initial local build/tests/sanitizers/CLI smoke/evidence verification completed.
- Multi-source nearest-terminal code and lookahead code are already present in the starting working tree; they must be validated as part of the upgrade, not replaced or attributed without evidence.
- Capacity/negotiated-congestion implementation was not yet found in the production headers.
