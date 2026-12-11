# Experimental Results Index

This directory summarizes all completed experimental campaigns and benchmark studies in the repository. Raw CSV tables, JSON analyses, ledgers, immutable attempt outputs, and manifests remain at their original paths under `benchmarks/` and `docs/upgrade/evidence/` so all recorded SHA-256 fingerprints and verification scripts remain valid.

## Completed Experimental Campaigns (2,760 Observations Across 108 Layouts)

The two completed campaigns have distinct corpora, fingerprints, ledgers, and analyses; they are **never statistically pooled**.

### 1. Single-Net Campaign (60 Layouts, 1,800 Observations)

- **Campaign fingerprint:** `7c5709055610849860d4c70f22ba2275b7b503163af6a0d3d711453767e94eb6`
- **Outcome breakdown:** `1,710` complete, `90` valid incomplete, `0` execution or validator errors.
- **Primary positive finding (`E1`, 300 observations per selector):**
  - Expanded nodes: `28,235` (`multisource`) vs. `45,170` (`repeated`) — **37.49% fewer expanded nodes**.
  - Shortest-path searches: `1,305` vs. `1,755` — **25.64% fewer searches**.
  - Measured mean runtime (tested machine): `0.1986 ms` vs. `0.3272 ms` — **39.30% lower mean runtime**.
  - Paired complete-route quality (`285/300` complete pairs): identical wirelength (`8.579`), VIA count (`0.877`), and weighted objective (`13.842`).
- **Scope note (`E2`, 1,200 single-net observations):** All 60 layouts contain one net, so `E2` does not measure inter-net congestion negotiation.
- **Preserved artifacts:**
  - Machine-readable analysis: [primary-analysis.json](../benchmarks/phase_e/candidate_20261205/analysis/primary-analysis.json)
  - Per-observation CSV: [observations.csv](../benchmarks/phase_e/candidate_20261205/analysis/observations.csv)
  - Layout-paired CSV: [layout-paired-comparisons.csv](../benchmarks/phase_e/candidate_20261205/analysis/layout-paired-comparisons.csv)
  - Campaign manifest: [campaign.json](../docs/upgrade/evidence/phase-e-candidate-20261205/campaign.json)
  - Full archived report: [PHASE_E_CONFIRMATORY_RESULTS.md](../docs/archive/development/PHASE_E_CONFIRMATORY_RESULTS.md)
  - Verify read-only: `python3 benchmarks/verify_single_net_campaign.py docs/upgrade/evidence/phase-e-candidate-20261205/campaign.json`

![Single-net selector work and runtime summary](../benchmarks/phase_e/candidate_20261205/analysis/e1-selector-summary.png)

### 2. Multi-Net Physical Congestion Campaign (48 Layouts, 960 Observations)

- **Campaign fingerprint:** `674e2ef65791b274d9ea1fd94de8cd1485f5e6c95ed3f46ef13ad07c7ebf3866`
- **Outcome breakdown:** `780` complete, `180` valid incomplete, `0` execution or validator errors.
- **Populations (analyzed separately):** `36` certified feasible (with validated zero-overflow witnesses), `6` certified infeasible barrier controls, and `6` unknown-feasibility stress layouts (`2`–`6` nets per layout).
- **Primary finding (certified feasible, `n=36`):**
  - All four variants (`D0`, `D1`, `D2`, `D3`) achieved **100% complete zero-overflow routing** (paired layout effects `0.000`, 95% bootstrap CI `[0.000, 0.000]`).
  - `D1` and `D2` increased node expansion (`609.33` vs. `304.67` mean nodes) and performed reroutes (`3.50` mean attempts) without improving feasibility or route quality (`71.333` mean objective across all four variants).
  - `D3` matched `D0` search work (`304.67` mean nodes, `0` reroutes) and quality on the feasible population.
  - This is a bounded negative/no-benefit finding caused by a feasibility ceiling effect on the evaluated synthetic corpus.
- **Preserved artifacts:**
  - Machine-readable analysis: [primary-analysis.json](../benchmarks/phase_e_multinet_replacement/analysis/primary-analysis.json)
  - Per-observation CSV: [observations.csv](../benchmarks/phase_e_multinet_replacement/analysis/observations.csv)
  - Layout-paired CSV: [layout-paired-comparisons.csv](../benchmarks/phase_e_multinet_replacement/analysis/layout-paired-comparisons.csv)
  - Campaign manifest: [campaign.json](../docs/upgrade/evidence/phase-e-multinet-replacement/campaign.json)
  - Full archived report: [PHASE_E_MULTINET_FINAL_RESULTS.md](../docs/archive/development/PHASE_E_MULTINET_FINAL_RESULTS.md)
  - Verify read-only: `python3 benchmarks/verify_multinet_campaign.py`

![Multi-net complete zero-overflow rate by feasibility population](../benchmarks/phase_e_multinet_replacement/analysis/complete-zero-overflow-by-population.png)

## Supporting Benchmark & Exact-Reference Studies

| Study | Scope | Artifacts |
|---|---|---|
| Legacy 2D/3D baseline suites | 3 × 840 observations (`default`, `single_pass`, `early_stop`) across 14 layouts | [benchmarks/REPORT.md](../benchmarks/REPORT.md), [benchmarks/RESULTS.md](../benchmarks/RESULTS.md) |
| Net-order robustness study | 150 observations across 5 seeded layouts (`numeric` vs. `reverse`) | [benchmarks/ROBUSTNESS.md](../benchmarks/ROBUSTNESS.md) |
| Tiny exact multi-net reference | 36 exact-quality comparisons across 6 tiny layouts | [docs/exact-routing.md](../docs/exact-routing.md), [benchmarks/exact/results.json](../benchmarks/exact/results.json) |
| Multi-terminal tree routing | 120 observations + 42-case two-pin compatibility check | [docs/multi-terminal-design.md](../docs/multi-terminal-design.md), [benchmarks/multiterminal/README.md](../benchmarks/multiterminal/README.md) |
| Single-net Steiner evaluation | Held-out 60-case + 12-control Dreyfus–Wagner evaluation & bounded lookahead | [docs/steiner-evaluation.md](../docs/steiner-evaluation.md) |

## Forensic Preservation

Earlier aborted and partial campaigns (`benchmarks/phase_e/heldout/` and `benchmarks/phase_e_multinet/`) are preserved transparently as forensic evidence and are excluded from all completed-campaign summaries.
