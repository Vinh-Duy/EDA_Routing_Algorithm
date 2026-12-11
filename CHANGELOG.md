# Changelog

## Release 1.0 (Repository Organization and Documentation)

### Repository and engineering

- Organized visualization tools (`visualization/`), runnable examples (`examples/`), experimental result index (`results/`), technical documentation (`docs/`), and historical development/audit archive (`docs/archive/`).
- Replaced internal phase-based filenames for non-hash-bound scripts, tests, and public documents with descriptive technical names while preserving all fingerprint-bound campaign manifests and artifacts at their original paths.
- Made campaign infrastructure and multi-net validation tests self-contained for clean-checkout portability across local and CI environments.
- Added static PNG routing visualization with layout obstacles, terminal labels, net segments, VIA markers, metrics, and optional capacity/configuration context.
- Added the `ci` Make target, systemic parser/configuration fail-fast handling in the campaign runner, and comprehensive architecture, algorithm, technical-report, portfolio, and reproduction guides.

### Experimental evidence

- Preserved the completed 60-layout, 1,800-observation single-net campaign (`37.49%` fewer expanded nodes, `25.64%` fewer searches, `39.30%` lower measured mean runtime with unchanged paired complete-route quality).
- Preserved the completed 48-layout, 960-observation multi-net campaign (`100%` complete zero-overflow routing across 36 certified feasible layouts for D0–D3, documenting the bounded negative/no-benefit finding).
- Preserved aborted and partial campaigns separately as forensic evidence.

## Earlier history

Earlier routing, benchmark, exact-reference, negotiated-congestion, and audit records are preserved in `docs/archive/` and the Git history.
