# Examples

This directory contains a curated validated sample route output (`sample-route.json`) and step-by-step runnable commands demonstrating legacy 2D/3D routing, multi-terminal tree growth, capacity-aware physical routing, independent validation, and visualization.

> Original input datasets remain in `data/` and `benchmarks/layouts/` to preserve SHA-256 hashes recorded in historical evidence manifests.

## Sample output

- `examples/sample-route.json` — validated A\* route for `data/chip_layout_hell.txt` (`10 × 10 × 10` grid, `10/10` nets routed, `86` planar edges, `17` VIAs, weighted cost `188`, `0` conflicts).

Validate the sample output directly:

```sh
python3 benchmarks/validate_output.py \
  --input data/chip_layout_hell.txt \
  --output examples/sample-route.json
```

## 1. Legacy 2D and 3D routing

```sh
make

# Simple 2D layout
./router --input benchmarks/layouts/simple_2d.txt --algorithm astar --output build/simple-route.json
python3 benchmarks/validate_output.py --input benchmarks/layouts/simple_2d.txt --output build/simple-route.json

# Multilayer layout with VIA transitions
./router --input benchmarks/layouts/multilayer.txt --algorithm astar --output build/multilayer-route.json
python3 benchmarks/validate_output.py --input benchmarks/layouts/multilayer.txt --output build/multilayer-route.json
```

## 2. Multi-terminal tree routing with multi-source selection

```sh
./router \
  --input benchmarks/steiner/layouts/branch_sharing_saves_cost.txt \
  --algorithm astar \
  --terminal-order nearest \
  --nearest-selector multisource \
  --max-iterations 1 \
  --output build/multiterminal-route.json

python3 benchmarks/validate_output.py \
  --input benchmarks/steiner/layouts/branch_sharing_saves_cost.txt \
  --output build/multiterminal-route.json
```

## 3. Capacity-aware physical routing (D0–D3)

```sh
./router \
  --physical-routing \
  --physical-config benchmarks/phase_e/heldout/configs/sparse_01.cfg \
  --algorithm dijkstra \
  --congestion d1 \
  --input benchmarks/phase_e/heldout/layouts/sparse_01.txt \
  --output build/physical-route.json

python3 benchmarks/validate_physical.py \
  benchmarks/phase_e/heldout/layouts/sparse_01.txt \
  benchmarks/phase_e/heldout/configs/sparse_01.cfg \
  build/physical-route.json
```

## 4. Exact reference comparison on a tiny layout

```sh
./router --input benchmarks/exact/layouts/order_sensitive.txt --algorithm astar --output build/exact-route.json
python3 benchmarks/exact_oracle.py \
  --input benchmarks/exact/layouts/order_sensitive.txt \
  --candidate build/exact-route.json
```

## 5. Visualization

```sh
make visualize
```

Or render any layout/route pair with `visualization/visualize.py` (see [visualization/README.md](../visualization/README.md)).
