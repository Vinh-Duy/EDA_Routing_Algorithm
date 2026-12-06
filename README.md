# EDA Routing Algorithm

A C++17 educational routing project that connects graph-search algorithms with layered-grid circuit routing. It includes legacy BFS, Dijkstra, and A* routing; multi-terminal tree growth; multi-source terminal attachment; capacity-aware physical routing; and D0–D3 negotiated-congestion variants, with independent Python output validators.

![Layered-grid route showing terminals, obstacles, routed segments, and vias](benchmarks/figures/routing_example.png)

*Representative multilayer routing visualization generated from a project layout and route output.*

## Key Technical Achievements

- **37.49% fewer expanded nodes** with multi-source terminal selection than repeated search.
- **25.64% fewer shortest-path searches** than repeated search.
- **39.30% lower measured mean runtime** in the evaluated synthetic single-net corpus (0.1986 ms versus 0.3272 ms on the tested machine).
- **Unchanged observed complete-route quality** for paired complete outcomes: wirelength, VIA count, and weighted objective were identical.
- **2,760 independently validated experimental observations across 108 layouts**, in two separate completed campaigns. These are execution counts, not 2,760 successful complete routes, and the campaigns are not pooled statistically.
- **100% complete zero-overflow routing** for all four D0–D3 variants on the 36 independently certified feasible multi-net layouts.
- **32 C++ test groups, 82 passing Python tests, and 32 ASan/UBSan test groups** in the latest local verification; two optional Python plotting tests were skipped.
- **Independent release audit and clean-source reproducibility checks passed**, including legacy and physical-routing examples, output validation, and visualization generation.

> **Scope:** This is an educational grid-routing model, not an industrial router or a complete physical-design flow. Performance measurements below apply only to the evaluated synthetic workloads.

The positive search and runtime findings are limited to this synthetic corpus and implementation; they are not general algorithm guarantees. For the complete methodology, intervals, and limitations, see the [technical report](docs/TECHNICAL_REPORT.md).

## Routing capabilities

| Area | Implemented capabilities |
|---|---|
| Search | BFS, Dijkstra, A*, repeated and multi-source nearest-terminal selection |
| Routing | 2D/3D layered grids, obstacles, source/target pins, multi-terminal tree growth |
| Physical model | Capacity-based routing, hard/soft capacities, VIA and movement costs, blocked edges, preferred directions, overflow metrics |
| Congestion variants | D0, D1, D2, and D3 negotiated-congestion modes |
| Verification | Independent route validators, mutation tests, bounded exact references, and process-safe benchmark runners |

## Architecture

The implementation keeps route generation and independent output checking separate:

```text
layout/config
     │
     ▼
parser → routing/search engine → route JSON + metrics
                                      │
                                      ▼
                         independent Python validator
```

Core components include the C++ layout and physical-config parsers, graph-search implementations, routing engine, physical resource model, negotiated-congestion engine, and deterministic JSON output. See [Architecture](docs/ARCHITECTURE.md) for component responsibilities and resource-ownership details.

## Experimental results

### Single-net search comparison

In the completed synthetic single-net campaign (60 layouts; 1,800 observations), both selectors completed 285 of 300 E1 observations. Across all scheduled E1 observations, repeated selection used 45,170 expanded nodes and 1,755 searches; multi-source selection used 28,235 nodes and 1,305 searches. Mean measured runtime was 0.3272 ms and 0.1986 ms, respectively. Among paired complete routes, wirelength, VIA count, and weighted objective were identical.

![Repeated versus multi-source selector results](benchmarks/phase_e/candidate_20261205/analysis/e1-selector-summary.png)

*Measured selector work and outcomes in the synthetic single-net campaign; runtime is specific to the tested environment.*

### Multi-net variants

In the separate replacement campaign (48 layouts; 960 observations), the ledger contains 780 complete and 180 valid incomplete outcomes. On the 36 certified feasible layouts, D0–D3 each achieved complete zero-overflow routing for all observations. Paired primary effects were zero. D1 and D2 increased search work without observed feasibility or route-quality improvement; D3 matched D0 search work on this feasible population.

![D0-D3 complete zero-overflow results on certified feasible layouts](benchmarks/phase_e_multinet_replacement/analysis/certified-feasible-primary.png)

*The certified-feasible result has a ceiling effect: every variant routed every tested feasible layout. The study does not demonstrate a benefit from negotiated congestion.*

![Example validated multi-net route on a feasible layout](benchmarks/figures/multinet-low-feasible-d0.png)

The 36 feasible layouts are only one of three separately reported populations. The campaign also contains six certified infeasible controls and six layouts with unknown feasibility; results for these groups are not combined with the feasible-population finding.

Full results and reproducible analysis are available in the [single-net Phase E report](docs/upgrade/PHASE_E_CONFIRMATORY_RESULTS.md), [multi-net final report](docs/upgrade/PHASE_E_MULTINET_FINAL_RESULTS.md), and [technical report](docs/TECHNICAL_REPORT.md).

## Correctness and verification

```sh
make clean
make test
make sanitize
make ci
python3 tests/smoke_cli.py
python3 benchmarks/verify_evidence.py
```

The latest local verification recorded 32 C++ test groups, 82 passing Python tests with two optional plotting skips, and 32 ASan/UBSan groups. CLI smoke covered 24 routing cases and 30 benchmark observations. `make ci` is the local CI gate; **hosted GitHub Actions success is not claimed**, as no hosted workflow run was executed for this audit.

## Quick start

Requirements: a C++17 compiler, Make, and Python 3.10 or later.

Build the router, generate a legacy route, and independently validate the output:

```sh
make
./router --input benchmarks/layouts/simple_2d.txt --algorithm astar --output build/simple-route.json
python3 benchmarks/validate_output.py --input benchmarks/layouts/simple_2d.txt --output build/simple-route.json
./router --help
```

Example physical-routing run and independent validation:

```sh
./router --physical-routing --physical-config benchmarks/phase_e/heldout/configs/sparse_01.cfg --algorithm dijkstra --congestion d1 --input benchmarks/phase_e/heldout/layouts/sparse_01.txt --output build/physical-route.json
python3 benchmarks/validate_physical.py benchmarks/phase_e/heldout/layouts/sparse_01.txt benchmarks/phase_e/heldout/configs/sparse_01.cfg build/physical-route.json
```

Python dependencies are optional for routing and validation. Install the documented dependencies if using optional Plotly/Matplotlib features:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

## Visualization

Generate a static PNG from a route and its original layout:

```sh
make
./router --input benchmarks/layouts/multilayer.txt --algorithm astar --output build/multilayer-route.json
.venv/bin/python visualize.py --input build/multilayer-route.json --layout benchmarks/layouts/multilayer.txt --png build/multilayer-route.png --no-show
```

The static view shows layer coordinates, obstacles, terminals, route segments, VIA markers, and route metrics. Select a layer with `--layer Z`; interactive Plotly HTML is available with `--html build/routing.html`.

## Reproducibility and evidence

The two completed confirmatory campaigns have separate fingerprints, ledgers, outputs, and analyses; they must not be statistically pooled. Historical aborted and partial campaigns are preserved as forensic evidence and are not included in the completed-campaign results.

- **Single-net:** 60 layouts and 1,800 observations; 1,710 complete and 90 valid incomplete.
- **Replacement multi-net:** 48 layouts and 960 observations; 780 complete and 180 valid incomplete.

The reported observations are completed experimental executions; an incomplete route is not recast as a successful complete route. Layout is the independent unit in paired analysis, with repeated runs aggregated within each layout. Follow the [reproduction guide](docs/REPRODUCTION.md) for supported commands and evidence verification.

## Limitations

The grid model does not represent timing, parasitics, wire spacing, manufacturing design rules, or the full constraints of industrial routing. Performance results are synthetic and environment-specific. The routing and Steiner-like tree methods are heuristics, not general exact optimizers; bounded exact references establish properties only for their documented bounded cases. No claim is made of industrial-grade routing, global optimality, algorithmic novelty, or peer-reviewed publication.

The multi-net feasible population has a ceiling effect: D0–D3 all completed the 36 certified feasible layouts with zero overflow, leaving no observed feasibility difference. D1/D2 added computational work without observed quality improvement, and D3 matched D0 search work on that population. These are negative results for the tested corpus, not evidence that the variants are universally equivalent.

## Technical documentation

- [Architecture](docs/ARCHITECTURE.md)
- [Algorithms](docs/ALGORITHMS.md)
- [Reproduction guide](docs/REPRODUCTION.md)
- [Technical report](docs/TECHNICAL_REPORT.md)
- [Project portfolio](docs/portfolio/PROJECT_PORTFOLIO.md)
- [Changelog](CHANGELOG.md)
- [Release checklist](docs/RELEASE_CHECKLIST.md)

## Repository layout

```text
src/                 C++ routing implementation
benchmarks/          runners, validators, exact references, and preserved evidence
benchmarks/figures/  validated routing and analysis images
docs/                technical, experimental, and release documentation
docs/portfolio/      interview and application material
tests/               C++ and Python verification
visualize.py         route visualization CLI
```
