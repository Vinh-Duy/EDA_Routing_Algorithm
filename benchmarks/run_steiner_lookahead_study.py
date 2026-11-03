"""Run a frozen paired study of bounded Steiner lookahead strategies."""
import argparse
import csv
import hashlib
import json
import platform
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

from steiner_oracle import solve
from validate_output import read_layout_with_extras, validate

ROOT = Path(__file__).resolve().parents[1]
STRATEGIES = ('input', 'nearest', 'steiner_path_lookahead', 'steiner_attachment_lookahead')
CONFIG = {
    'max_candidate_count': 16,
    'max_attachment_candidates': 8,
    'max_alternative_paths_per_attachment': 4,
    'max_immediate_cost_excess': 0,
    'max_candidate_generation_work': 2048,
    'max_rollout_work': 128,
}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def metadata(path):
    dimensions, cells, sources, targets, extras = read_layout_with_extras(path)
    name = next(iter(sources))
    terminals = [sources[name], targets[name], *extras.get(name, [])]
    obstacles = sum(value == '#' for value in cells.values())
    density = obstacles / len(cells)
    return {
        'dimensions': dimensions,
        'layers': dimensions[0],
        'terminal_count': len(set(terminals)),
        'obstacle_density': density,
        'obstacle_density_band': (
            'none' if density == 0 else
            'low_lt_10pct' if density < 0.10 else
            'moderate_10_to_20pct' if density <= 0.20 else 'high_gt_20pct'
        ),
        'terminals': terminals,
    }


def command_for(executable, layout, output, strategy):
    command = [str(executable), '--input', str(layout), '--algorithm', 'astar',
               '--output', str(output), '--max-iterations', '1',
               '--net-order', 'numeric']
    if strategy == 'input':
        return command + ['--terminal-order', 'input']
    if strategy == 'nearest':
        return command + ['--terminal-order', 'nearest', '--nearest-selector', 'multisource']
    mode = 'path' if strategy == 'steiner_path_lookahead' else 'attachment'
    return command + ['--terminal-order', 'nearest', '--nearest-selector', 'multisource',
                      '--steiner-lookahead', mode]


def run_case(executable, layout, output_dir, strategy):
    output = output_dir / f'{layout.stem}_{strategy}.json'
    started = time.perf_counter()
    process = subprocess.run(command_for(executable, layout, output, strategy),
                             cwd=ROOT, capture_output=True, text=True, timeout=60)
    wall_ms = (time.perf_counter() - started) * 1000
    row = {
        'strategy': strategy, 'returncode': process.returncode,
        'stdout': process.stdout.strip(), 'stderr': process.stderr.strip(),
        'process_wall_ms': wall_ms, 'output': str(Path('raw') / output.name),
    }
    if process.returncode not in (0, 2):
        row['status'] = 'execution_error'
        return row
    data = json.loads(output.read_text())
    row.update({
        'status': 'success' if validate(layout, data) else 'failure',
        'router_success': bool(data['success']),
        'weighted_cost': data['metrics']['weighted_cost'] if data['success'] else None,
        'wirelength': data['metrics']['wirelength'],
        'via_count': data['metrics']['via_count'],
        'branch_count': data['metrics']['branch_count'],
        'nodes_expanded': data['metrics']['nodes_expanded'],
        'search_count': data['metrics']['search_count'],
        'runtime_ms': data['metrics']['runtime_ms'],
        'lookahead_candidates': data['metrics'].get('lookahead_candidates', 0),
        'lookahead_rollouts': data['metrics'].get('lookahead_rollouts', 0),
        'lookahead_rollout_searches': data['metrics'].get('lookahead_rollout_searches', 0),
        'lookahead_work': data['metrics'].get('lookahead_work', 0),
        'termination_reason': data['termination_reason'],
        'output_sha256': digest(output),
    })
    return row


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--corpus-dir', required=True, type=Path)
    parser.add_argument('--results-dir', required=True, type=Path)
    parser.add_argument('--executable', type=Path, default=ROOT / 'router')
    args = parser.parse_args()
    results = args.results_dir.resolve()
    if results.exists():
        parser.error(f'results directory already exists: {results}')
    executable = args.executable.resolve()
    if not executable.is_file():
        parser.error(f'missing executable: {executable}')
    corpus_dir = args.corpus_dir.resolve()
    layouts = sorted((corpus_dir / 'heldout' / 'layouts').glob('*.txt'))
    if not layouts:
        parser.error('held-out corpus is empty')
    results.mkdir(parents=True)
    raw = results / 'raw'
    raw.mkdir()
    source_files = sorted((ROOT / 'src').glob('*')) + [
        ROOT / 'Makefile', ROOT / 'benchmarks/generate_steiner_corpus.py',
        ROOT / 'benchmarks/run_steiner_lookahead_study.py',
        ROOT / 'benchmarks/steiner_oracle.py', ROOT / 'benchmarks/validate_output.py',
        ROOT / 'tests/test_router.cpp',
    ]
    source_hashes = {str(path.relative_to(ROOT)): digest(path) for path in source_files}
    rows = []
    paired = []
    for layout in layouts:
        exact = solve(layout)
        info = metadata(layout)
        case_rows = {}
        for strategy in STRATEGIES:
            row = run_case(executable, layout, raw, strategy)
            row.update({'case': layout.stem, 'input': str(layout.relative_to(ROOT)),
                        'input_sha256': digest(layout), 'oracle_status': exact['status'],
                        'oracle_optimal_cost': exact['optimal_cost'], **info})
            case_rows[strategy] = row
            rows.append(row)
        summary = {'case': layout.stem, 'oracle_status': exact['status'],
                   'oracle_optimal_cost': exact['optimal_cost'], **info}
        for strategy, row in case_rows.items():
            success = row.get('router_success', False) and row['status'] == 'success'
            gap = (row.get('weighted_cost') - exact['optimal_cost']
                   if success and exact['status'] == 'optimal' else None)
            summary[f'{strategy}_success'] = success
            summary[f'{strategy}_cost'] = row.get('weighted_cost') if success else None
            summary[f'{strategy}_gap'] = gap
            summary[f'{strategy}_relative_gap'] = (
                gap / exact['optimal_cost'] if gap is not None and exact['optimal_cost'] else None)
            for key in ('runtime_ms', 'process_wall_ms', 'nodes_expanded', 'search_count',
                        'lookahead_candidates', 'lookahead_rollouts',
                        'lookahead_rollout_searches', 'lookahead_work'):
                summary[f'{strategy}_{key}'] = row.get(key)
        paired.append(summary)
    fields = sorted({key for row in rows for key in row})
    with (results / 'raw_results.csv').open('w', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, extrasaction='ignore')
        writer.writeheader()
        writer.writerows(rows)
    fields = sorted({key for row in paired for key in row})
    with (results / 'paired_results.csv').open('w', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, extrasaction='ignore')
        writer.writeheader()
        writer.writerows(paired)
    feasible = [row for row in paired if row['oracle_status'] == 'optimal']
    report = {
        'created_at_utc': datetime.now(timezone.utc).isoformat(),
        'platform': platform.platform(), 'machine': platform.machine(), 'python': sys.version,
        'strategies': STRATEGIES, 'lookahead_config': CONFIG,
        'case_count': len(paired),
        'oracle_feasible_count': len(feasible),
        'oracle_infeasible_count': len(paired) - len(feasible),
        'results': {},
    }
    for strategy in STRATEGIES:
        successes = [row for row in feasible if row[f'{strategy}_success']]
        gaps = [row[f'{strategy}_relative_gap'] for row in successes
                if row[f'{strategy}_relative_gap'] is not None]
        report['results'][strategy] = {
            'success_count': len(successes), 'success_rate': len(successes) / len(feasible),
            'mean_relative_gap': sum(gaps) / len(gaps) if gaps else None,
            'max_relative_gap': max(gaps) if gaps else None,
            'mean_runtime_ms': (
                sum(row[f'{strategy}_runtime_ms'] for row in successes) / len(successes)
                if successes else None),
        }
    report['pairwise'] = {}
    for strategy in STRATEGIES[1:]:
        compared = [row for row in feasible
                    if row[f'{strategy}_success'] and row['nearest_success']]
        deltas = [row[f'{strategy}_gap'] - row['nearest_gap'] for row in compared]
        report['pairwise'][f'{strategy}_minus_nearest_gap'] = {
            'count': len(deltas), 'wins': sum(delta < 0 for delta in deltas),
            'ties': sum(delta == 0 for delta in deltas),
            'losses': sum(delta > 0 for delta in deltas),
            'mean_delta': sum(deltas) / len(deltas) if deltas else None,
        }
    report['stratified'] = {}
    for field in ('terminal_count', 'layers', 'obstacle_density_band'):
        report['stratified'][field] = {}
        for value in sorted({row[field] for row in paired}, key=str):
            subset = [row for row in feasible if row[field] == value]
            report['stratified'][field][str(value)] = {
                strategy: {
                    'count': sum(row[f'{strategy}_success'] for row in subset),
                    'mean_gap': (
                        sum(row[f'{strategy}_relative_gap'] for row in subset
                            if row[f'{strategy}_relative_gap'] is not None) /
                        sum(row[f'{strategy}_relative_gap'] is not None for row in subset)
                        if any(row[f'{strategy}_relative_gap'] is not None for row in subset)
                        else None
                    )
                } for strategy in STRATEGIES
            }
    (results / 'metadata.json').write_text(json.dumps({
        'schema_version': 1, 'experiment': 'phase5_bounded_steiner_lookahead',
        'git_commit': subprocess.check_output(['git', 'rev-parse', 'HEAD'],
                                               cwd=ROOT, text=True).strip(),
        'working_tree_status': subprocess.check_output(
            ['git', 'status', '--short'], cwd=ROOT, text=True),
        'executable_sha256': digest(executable), 'source_sha256': source_hashes,
        'input_count': len(layouts), 'input_sha256': {str(p.relative_to(ROOT)): digest(p)
                                                       for p in layouts},
        'configuration': CONFIG, 'strategies': STRATEGIES,
    }, indent=2, sort_keys=True))
    (results / 'report.json').write_text(json.dumps(report, indent=2, sort_keys=True))
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
