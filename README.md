# EDA Routing Algorithm

A C++17 layered-grid circuit routing engine and independent verification framework connecting classical graph search with Electronic Design Automation (EDA) global and multi-terminal routing models. The codebase implements unit-cost BFS, weighted Dijkstra, heuristic A*, incremental multi-terminal tree growth with multi-source terminal selection, capacity-aware physical routing, and D0–D3 negotiated-congestion variants—paired with independent Python route validators, bounded exact oracles, and reproducible experimental campaigns.

![3D multilayer grid routing visualization showing nets, terminals, and VIAs](benchmarks/figures/routing_example.png)

*3D multilayer routing output generated from `data/chip_layout_hell.txt` with A\* (`10/10` nets routed, `86` planar edges, `17` VIAs, `0` conflicts).*

## Key Verified Results

- **37.49% fewer expanded nodes** using multi-source nearest-terminal selection compared with repeated single-target search (`28,235` vs. `45,170` total nodes across 300 scheduled observations per selector).
- **25.64% fewer shortest-path searches** than repeated selection (`1,305` vs. `1,755` searches).
- **39.30% lower measured mean runtime** on the evaluated synthetic single-net corpus (`0.1986 ms` vs. `0.3272 ms` mean; `0.1160 ms` vs. `0.1440 ms` median on the tested machine).
- **Unchanged observed complete-route quality** across all 285 paired complete outcomes: identical wirelength, VIA count, and weighted physical cost.
- **2,760 independently validated observations across 108 layouts** spanning two statistically separate experimental campaigns (`1,800` single-net + `960` multi-net executions; incomplete outcomes are retained transparently and campaigns are never pooled).
- **100% complete zero-overflow routing across 36 certified feasible multi-net layouts** for all four physical congestion variants (`D0`–`D3`), paired with an explicit negative/no-benefit finding for negotiated congestion on this synthetic population.
- **Comprehensive verification**: 32 C++ test groups, 82 Python tests, 32 AddressSanitizer/UndefinedBehaviorSanitizer groups, independent route validators, bounded exact oracles, CLI smoke checks, and a reproducible local CI gate (`make ci`).

> **Scope note:** This is an educational layered-grid routing model and experimental engineering study, not an industrial sign-off router. All performance measurements apply strictly to the documented synthetic corpora and hardware environment; no claim is made of global routing optimality, algorithmic novelty, or industrial manufacturability.

## Capabilities

| Subsystem | Implemented Functionality |
|---|---|
| **Graph Search** | Unified 3D interface (`IRouter3D`) supporting BFS (unit-edge cost), Dijkstra (weighted planar + VIA + congestion costs), and A\* (consistent Manhattan + VIA lower bound) |
| **Multi-Terminal Routing** | Incremental deterministic tree growth over `S`, `T`, and `P` terminals with `input` or `nearest` ordering, `repeated` vs. `multisource` nearest-terminal selection, and opt-in bounded lookahead |
| **Physical Capacity Model** | Undirected planar and VIA resource capacities (`hard` / `soft` modes), layer preferred directions, non-preferred penalties, blocked edges, and independent overflow accounting |
| **Negotiated Congestion** | Four deterministic variants: `D0` (sequential baseline), `D1` (present congestion), `D2` (present + bounded historical congestion), and `D3` (selective rerouting of conflicting or incomplete nets) |
| **Verification & Oracles** | Independent Python geometry, connectivity, and capacity validators; 200-case Bellman–Ford oracle checks; bounded multi-net exhaustive and single-net Dreyfus–Wagner Steiner exact references |
| **Visualization** | Static multi-layer Matplotlib PNG figures (obstacles, terminals, nets, VIAs, capacity context) and optional interactive 3D Plotly HTML views |

## Architecture

Route computation is strictly decoupled from independent output verification so that routing heuristics never self-certify their own results:

```text
  layout (.txt) + optional physical config (.cfg)
                        │
                        ▼
        LayoutIO / PhysicalRouting parsers
                        │
                        ▼
     RoutingEngine (legacy) or NegotiatedRouting (D0–D3)
       └── IRouter3D: BFS3D / Dijkstra3D / AStar3D
                        │
                        ▼
         Deterministic route JSON + metrics
                        │
          ┌─────────────┴─────────────┐
          ▼                           ▼
  Independent Python          Static PNG / 3D HTML
  validator & oracles         route visualization
```

See [docs/architecture.md](docs/architecture.md) and [docs/algorithms.md](docs/algorithms.md) for component responsibilities, edge-cost formulations, resource ownership rules, and tie-breaking semantics.

## Quick Start

**Requirements:** a C++17 compiler (`g++` or `clang++`), `make`, and Python 3.10+. Routing and validation use only the Python standard library; plotting dependencies in `requirements.txt` are optional.

### Build and run a legacy multilayer route

```sh
make
./router --input benchmarks/layouts/simple_2d.txt --algorithm astar --output build/simple-route.json
python3 benchmarks/validate_output.py --input benchmarks/layouts/simple_2d.txt --output build/simple-route.json
```

Exit codes: `0` = complete validated route, `2` = legitimate incomplete/conflicted route, `1` = invalid input, configuration, or I/O error.

### Run capacity-aware physical routing

```sh
./router --physical-routing \
  --physical-config benchmarks/phase_e/heldout/configs/sparse_01.cfg \
  --algorithm dijkstra --congestion d1 \
  --input benchmarks/phase_e/heldout/layouts/sparse_01.txt \
  --output build/physical-route.json

python3 benchmarks/validate_physical.py \
  benchmarks/phase_e/heldout/layouts/sparse_01.txt \
  benchmarks/phase_e/heldout/configs/sparse_01.cfg \
  build/physical-route.json
```

### Generate a route visualization

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt

./router --input benchmarks/layouts/multilayer.txt --algorithm astar --output build/multilayer-route.json
.venv/bin/python visualization/visualize.py \
  --input build/multilayer-route.json \
  --layout benchmarks/layouts/multilayer.txt \
  --png build/multilayer-route.png --no-show
```

Pass `--layer Z` to render a single layer, or `--html build/routing.html` for an interactive 3D Plotly view. Additional runnable walkthroughs are documented in [examples/README.md](examples/README.md) and [visualization/README.md](visualization/README.md).

## Experimental Results

Two statistically separate campaigns were executed under frozen protocols, immutable per-observation output logs, and independent validation. Repeated runs are aggregated within each layout so that **layout**—never repetition count—is the independent sampling unit (10,000-replicate layout bootstrap intervals, descriptive and unadjusted for multiplicity).

### 1. Single-Net Selector Comparison (60 layouts, 1,800 observations)

In the completed single-net campaign (`1,710` complete, `90` valid incomplete), the selector comparison paired `repeated` vs. `multisource` nearest-terminal selection across 60 layouts (300 observations per selector, 285 complete each):

| Selector | Completed | Total Nodes | Mean Nodes | Total Searches | Mean Runtime (ms) | Complete-Route Quality |
|---|---:|---:|---:|---:|---:|---|
| `repeated` | 285 / 300 | 45,170 | 150.57 | 1,755 | 0.3272 | Baseline (mean cost `13.842`) |
| `multisource` | 285 / 300 | **28,235 (-37.49%)** | **94.12** | **1,305 (-25.64%)** | **0.1986 (-39.30%)** | **Identical on all 285 pairs** |

Layout-paired differences (`multisource - repeated`): `-56.45` nodes/obs (95% CI `[-68.10, -45.65]`), `-1.50` searches/obs (`[-1.72, -1.30]`), and `-0.1287 ms` (`[-0.2662, -0.0052]`).

![Repeated versus multi-source nearest-terminal selector comparison](benchmarks/phase_e/candidate_20261205/analysis/e1-selector-summary.png)

*Measured node expansion and local router runtime in the synthetic single-net corpus; timing is hardware- and workload-specific.*

### 2. Multi-Net Physical Congestion Study (48 layouts, 960 observations)

A separate multi-net campaign evaluated `D0`–`D3` across 48 layouts (`2`–`6` nets each; `780` complete, `180` valid incomplete), stratified into three separately analyzed populations: **36 certified feasible** (each with an independently validated zero-overflow witness), **6 certified infeasible** barrier controls, and **6 unknown-feasibility** stress layouts.

| Variant | Certified Feasible (`n=36`) | Mean Nodes | Mean Reroutes | Mean Runtime (ms) | Mean Objective | All Layouts (`n=48`) |
|---|---:|---:|---:|---:|---:|---:|
| `D0` | 100% zero-overflow | 304.67 | 0.00 | 4.303 | 71.333 | 81.25% |
| `D1` | 100% zero-overflow | 609.33 | 3.50 | 7.114 | 71.333 | 81.25% |
| `D2` | 100% zero-overflow | 609.33 | 3.50 | 8.192 | 71.333 | 81.25% |
| `D3` | 100% zero-overflow | 304.67 | 0.00 | 3.850 | 71.333 | 81.25% |

- **Negative / no-benefit finding:** On the 36 certified feasible layouts, all paired feasibility and route-quality effects (`D1-D0`, `D2-D1`, `D3-D2`) were `0.000` (95% bootstrap CI `[0.000, 0.000]`) due to a ceiling effect where `D0` already solved every feasible instance cleanly. `D1` and `D2` roughly doubled node expansions and rerouted without improving route quality, while `D3` matched `D0` work.
- **Control populations:** Certified infeasible controls yielded `0%` complete routing across all variants; unknown-feasibility layouts yielded `50%` complete zero-overflow routing across all variants.

![D0-D3 complete zero-overflow rates across all four multi-net populations](benchmarks/phase_e_multinet_replacement/analysis/complete-zero-overflow-by-population.png)

*Complete zero-overflow rates reported separately by feasibility population—the 36 certified feasible layouts hit a 100% ceiling across all four variants.*

![Validated multi-net route visualization on a certified feasible layout](benchmarks/figures/multinet-low-feasible-d0.png)

*Static layer visualization of a validated four-net physical route (`D0`, zero overflow).*

For full tables, bootstrap intervals, earlier baseline/robustness suites, and exact-oracle studies, see [results/README.md](results/README.md) and [docs/technical-report.md](docs/technical-report.md).

## Verification & Reproducibility

Run the full local regression, memory-safety, smoke, and historical-evidence verification gates from the repository root:

```sh
make clean
make test
make sanitize
make ci
python3 benchmarks/verify_evidence.py
python3 benchmarks/verify_single_net_campaign.py docs/upgrade/evidence/phase-e-candidate-20261205/campaign.json
python3 benchmarks/verify_multinet_campaign.py
```

- **Local verification:** `make ci` runs the 32 C++ test groups, 82 Python tests (plotting tests execute when Matplotlib/Plotly are installed), and the CLI smoke gate (24 routing cases + 30 benchmark observations). `make sanitize` executes all 32 C++ test groups under ASan + UBSan.
- **Preserved historical campaigns:** Completed and aborted historical campaigns are never rerun or pooled. Their manifests, ledgers, immutable route outputs, and hashes remain verifiable read-only in place. Full commands are in [docs/reproduction.md](docs/reproduction.md).
- **CI workflow:** [.github/workflows/eda-validation.yml](.github/workflows/eda-validation.yml) configures Ubuntu 24.04 `g++` / `clang++` correctness, sanitizer, and headless visualization jobs.

## Documented Limitations

- **Educational model:** The discrete layered grid omits manufacturing design rules (wire width, spacing, via enclosures), timing, parasitics, crosstalk, antenna constraints, and industrial LEF/DEF parsing.
- **Heuristic routing:** Multi-terminal tree growth and negotiated rerouting are greedy heuristics, not global Steiner or multi-net exact optimizers. Bounded exact references certify only small instances within explicit state budgets.
- **Synthetic & environment-bound timing:** Layouts are small and synthetic; measured runtime reductions (e.g., `39.30%` mean reduction in the single-net corpus) depend on the tested machine and workload and must not be extrapolated to industrial netlists.
- **Multi-net ceiling effect:** Equal `100%` completion across `D0`–`D3` on the 36 certified feasible multi-net layouts represents a bounded negative result on this corpus rather than proof of universal equivalence among congestion algorithms.

## Repository Structure

```text
src/              C++17 routing engine, graph searches, physical model, and JSON output
tests/            C++ regression suite, Python integration/oracle tests, and CLI smoke gate
examples/         Curated runnable examples and validated sample route output
data/             Original multilayer benchmark layouts (hash-preserved)
visualization/    Static Matplotlib PNG and interactive 3D Plotly plotting tools
benchmarks/       Experiment runners, independent validators, exact oracles, and preserved evidence
results/          High-level index of experimental summaries, metrics, and figures
docs/             Technical documentation (architecture, algorithms, report, reproduction, portfolio)
docs/archive/     Archived historical audits, development reports, and acceptance matrices
.github/          GitHub Actions CI workflow definition
```

## Documentation

- [Architecture](docs/architecture.md) — execution pipeline, component boundaries, and resource ownership
- [Algorithms](docs/algorithms.md) — BFS, Dijkstra, A\*, multi-terminal growth, physical capacity, and D0–D3 variants
- [Technical Report](docs/technical-report.md) — consolidated methodology, experimental findings, and statistical interpretation
- [Experimental Results Index](results/README.md) — summary tables, figures, and links to raw campaign artifacts
- [Reproduction Guide](docs/reproduction.md) — build, test, visualization, and historical campaign verification commands
- [Exact Routing Reference](docs/exact-routing.md) — bounded exhaustive multi-net reference and order-sensitivity analysis
- [Multi-Terminal Design](docs/multi-terminal-design.md) — `S`/`T`/`P` tree growth, validation, and compatibility model
- [Steiner Evaluation](docs/steiner-evaluation.md) — Dreyfus–Wagner single-net exact oracle and terminal-order studies
- [Project Portfolio & Interview Guide](docs/project-portfolio.md) — concise descriptions, technical talking points, and Q&A
- [Release Notes](docs/release-notes.md) & [Changelog](CHANGELOG.md)
- [Historical Archive](docs/archive/README.md) — preserved engineering audits and development records
