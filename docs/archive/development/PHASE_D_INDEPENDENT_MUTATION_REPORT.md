# Independent Phase D Mutation Report

## Executed semantic checks

1. D0 baseline differential: detects route or objective changes versus accepted Phase C routing.
2. Reroute-counter check: detects initial routing being counted as rerouting in D1/D2.
3. D3 conflict check: detects rerouting with no overflow conflict.
4. Independent output mutations: detect duplicate resources, incorrect overflow, incorrect objective, malformed edges, and malformed success flags.

Actual denominator: 5 focused mutation/control families plus existing broader negative controls. No perfect mutation score is claimed.

Hostile compile failures, tool crashes, or malformed evidence are recorded as infrastructure failures and not mutation kills.
