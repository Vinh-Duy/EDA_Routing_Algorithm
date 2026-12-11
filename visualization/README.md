# Visualization Tools

This directory provides static and interactive visualization scripts for routing outputs and benchmark summaries.

## Dependencies

Install the optional plotting packages into a virtual environment:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

## Route Visualization (`visualize.py`)

Renders validated route JSON files either as publication-ready per-layer static PNGs (Matplotlib) or interactive 3D HTML scenes (Plotly).

### Static per-layer PNG

```sh
.venv/bin/python visualization/visualize.py \
  --input build/multilayer-route.json \
  --layout benchmarks/layouts/multilayer.txt \
  --png build/multilayer-route.png \
  --no-show
```

Optional flags:
- `--layout FILE`: overlay obstacles (`#`) and terminal labels (`S`, `T`, `P`) from the input layout.
- `--config FILE`: overlay physical resource capacity and overflow indicators.
- `--layer Z`: render only layer `Z`.
- `--html FILE`: export a self-contained interactive 3D Plotly HTML visualization.

### Make shortcut

```sh
make visualize
```

Renders `examples/sample-route.json` to `build/routing.png`.

## Benchmark Summary Plots (`plot_results.py`)

Generates PNG and/or SVG bar charts (runtime median + IQR, wirelength, VIAs, valid net rate, expanded nodes) directly from benchmark `results.csv` files, marking failed routing cases explicitly:

```sh
.venv/bin/python visualization/plot_results.py \
  --csv build/benchmarks/results.csv \
  --output-dir build/benchmarks/figures \
  --format png
```

Or run `make figures` after `make benchmark`.
