# Phase E — Dataset Specification

## Final proposed taxonomy

- 12 certified tiny fixtures;
- 12 sparse low-contention layouts;
- 12 dense high-contention layouts;
- 12 mixed multilayer/scaling layouts;
- 12 infeasible or high-contention controls.

These are 60 unique confirmatory layouts. Historical archived layouts remain separate and are not included in the 60-layout confirmatory denominator. The taxonomy is frozen only as a proposal; actual layout generation and exact labels remain incomplete.

## Parameters

Independent factors include layers, rows, columns, net count, terminal count, obstacle density, capacity distributions, VIA cost, movement cost, and seed.

## Generation rules

Each layout and configuration receives a unique ID and SHA-256. Held-out data is generated from held-out seeds and hashed before execution. No held-out result is used to change a generator or coefficient.

## Labels

Feasible and infeasible labels require independent exact evidence within the documented supported scope. Generator intent is not an exact feasibility label.
