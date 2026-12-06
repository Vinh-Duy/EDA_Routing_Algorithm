# Reproduction Guide

## Clean build

```sh
make clean
make
./router --help
```

## Small complete example

```sh
make
./router --input benchmarks/layouts/simple_2d.txt --algorithm astar --output build/simple-route.json
python3 benchmarks/validate_output.py --input benchmarks/layouts/simple_2d.txt --output build/simple-route.json
```

An exit status of `0` means a complete validated route. Exit status `2` means a legitimate incomplete/conflicted route; exit status `1` means invalid input, configuration, or I/O.

## Tests

```sh
make test
make sanitize
python3 tests/smoke_cli.py
python3 benchmarks/verify_evidence.py
```

Optional plotting dependencies:

```sh
python3 -m pip install -r requirements.txt
python3 -m unittest discover -s tests -p test_visualize.py -v
```

## Static routing visualization

```sh
./router --input benchmarks/layouts/multilayer.txt --algorithm astar --output build/multilayer-route.json
python3 visualize.py --input build/multilayer-route.json --layout benchmarks/layouts/multilayer.txt --png build/multilayer-route.png --no-show
```

Interactive HTML is optional:

```sh
python3 visualize.py --input build/multilayer-route.json --layout benchmarks/layouts/multilayer.txt --html build/multilayer-route.html --no-show
```

## Physical routing

```sh
./router --physical-routing --physical-config benchmarks/phase_e/heldout/configs/sparse_01.cfg --algorithm dijkstra --congestion d0 --input benchmarks/phase_e/heldout/layouts/sparse_01.txt --output build/physical-route.json
python3 benchmarks/validate_physical.py benchmarks/phase_e/heldout/layouts/sparse_01.txt benchmarks/phase_e/heldout/configs/sparse_01.cfg build/physical-route.json
```

## Historical evidence

Do not rerun completed or aborted Phase E campaigns. Verify preserved evidence with the existing campaign and evidence verifiers:

```sh
python3 benchmarks/verify_phase_e_campaign.py docs/upgrade/evidence/phase-e-candidate-20261205/campaign.json
python3 benchmarks/verify_phase_e_multinet_replacement_final.py
python3 benchmarks/verify_evidence.py
```

Historical campaign ledgers, attempts, authorization objects, source hashes, and outputs remain under `docs/upgrade/evidence/` and `benchmarks/phase_e*/`.

## Developer changes

A legitimate source change should pass `make test`, `make sanitize`, representative CLI smoke cases, and any independently relevant validator tests. A change to historical campaign source snapshots must be documented separately and must not be used to rewrite completed measurements.
