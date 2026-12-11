# Phase D — State Invariants

The implementation must maintain these invariants after every committed reroute:

1. Every resource key is canonical and appears once per net resource set.
2. Aggregate usage equals the number of distinct routed nets using each resource.
3. Failed nets have no committed resources.
4. A net that uses the same resource on multiple branches contributes only once to aggregate usage.
5. Opposite traversal directions canonicalize to the same resource.
6. No aggregate usage is negative.
7. A failed reroute restores the exact snapshot route set and usage map.
8. The incumbent route set is copied and never shares mutable edge vectors with subsequent routes.
9. Static objective, wirelength, VIA count, and overflow are recomputed from final net edges rather than search counters.
10. Invalid route states are excluded from incumbents.

Independent tests and validators recompute usage and metrics rather than trusting production counters.
