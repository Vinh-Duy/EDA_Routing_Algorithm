# Phase D — Adversarial Test Report

## Negative controls

Existing independent controls cover malformed configuration, duplicate resources, foreign terminal use, disconnected components, diagonal and out-of-bounds moves, illegal VIA/layer transitions, incorrect overflow, incorrect objective, malformed output, and blocked resources.

Phase D adds replay tests for D0-D3, blocked-route rollback classification, dynamic Bellman-Ford comparison, and bounded two-net oracle status.

## Mutation status

At this phase, meaningful mutants are executable as route/output mutations through the Python independent validator. A mutated metric or resource result is rejected semantically. A parser crash is not counted as a kill.

## Remaining adversarial gaps

- No large randomized Phase D congestion corpus.
- No production fault injection for stale history or lost incumbents.
- No large general exact oracle.
- Repeated oscillation is covered for blocked infeasible routes, but broader adversarial oscillation remains for future screening.
