"""Plot ordered JSON routes, pins, obstacles, conflicts, and explicit VIA segments."""
import argparse
import json
from collections import Counter
from pathlib import Path

try:
    import plotly.graph_objects as go
    from plotly.colors import qualitative
except ImportError:
    go = None
    qualitative = None


def read_layout(layout_path):
    lines = [line.strip() for line in layout_path.read_text().splitlines() if line.strip()]
    if not lines:
        raise ValueError('empty layout')
    dims = [int(value) for value in lines[0].split()]
    if len(dims) == 2:
        layers, rows, cols = 1, dims[0], dims[1]
    elif len(dims) == 3:
        layers, rows, cols = dims
    else:
        raise ValueError('layout header must contain rows cols or layers rows cols')
    grid = [line.split() for line in lines[1:]]
    if len(grid) != layers * rows or any(len(row) != cols for row in grid):
        raise ValueError('layout dimensions do not match grid')
    return layers, rows, cols, grid


def build_static_figure(data, layout_path=None, layer=None, config_path=None, output_path=None):
    import matplotlib.pyplot as plt

    if layout_path:
        layers, rows, cols, grid = read_layout(layout_path)
    else:
        dims = data.get('dimensions', [1, 1, 1])
        layers, rows, cols = (dims if len(dims) == 3 else (1, dims[0], dims[1]))
        grid = None

    selected_layers = [layer] if layer is not None else list(range(layers))
    fig, axes = plt.subplots(1, len(selected_layers), figsize=(5.5 * len(selected_layers), 5.5), squeeze=False)
    palette = plt.colormaps['tab20']

    usage = Counter()
    capacity = Counter()
    if config_path:
        default = 1
        edge_capacity = {}
        for raw in config_path.read_text().splitlines():
            fields = raw.split()
            if not fields:
                continue
            if fields[0] == 'DEFAULT_CAPACITY' and len(fields) == 2:
                default = int(fields[1])
            elif fields[0] == 'EDGE' and len(fields) == 8:
                a = tuple(map(int, fields[1:4]))
                b = tuple(map(int, fields[4:7]))
                key = ('V',) + tuple(sorted((a, b))) if a[0] != b[0] else ('P',) + tuple(sorted((a, b)))
                edge_capacity[key] = int(fields[7])

    for net_index, net in enumerate(data.get('nets', [])):
        color = palette(net_index % 20)
        for pair in net.get('edges', []):
            if isinstance(pair, dict):
                continue
            if not isinstance(pair, list) or len(pair) != 2:
                continue
            a, b = pair
            pa = (a['z'], a['x'], a['y']); pb = (b['z'], b['x'], b['y'])
            key = ('V',) + tuple(sorted((pa, pb))) if pa[0] != pb[0] else ('P',) + tuple(sorted((pa, pb)))
            usage[key] += 1

    if config_path:
        for key, count in usage.items():
            capacity[key] = edge_capacity.get(key, default)

    for ax, z in zip(axes[0], selected_layers):
        ax.set_xlim(-0.5, cols - 0.5); ax.set_ylim(rows - 0.5, -0.5)
        ax.set_xticks(range(cols)); ax.set_yticks(range(rows)); ax.grid(True, color='#d8d8d8', linewidth=0.5)
        ax.set_title(f'Layer {z}')

        if grid:
            for x in range(rows):
                for y in range(cols):
                    cell = grid[z * rows + x][y]
                    if cell == '#':
                        ax.add_patch(plt.Rectangle((y - 0.5, x - 0.5), 1, 1, facecolor='#555555'))
                    elif cell.startswith(('S', 'T', 'P')):
                        role = cell[0]; net_id = cell[1:]
                        ax.text(y, x, role + net_id, ha='center', va='center', fontsize=7,
                                bbox=dict(boxstyle='round,pad=.15', fc='white', ec='#777777', alpha=.9))

        for net_index, net in enumerate(data.get('nets', [])):
            color = palette(net_index % 20)
            for pair in net.get('edges', []):
                if not isinstance(pair, list) or len(pair) != 2:
                    continue
                a, b = pair
                if a['z'] != z and b['z'] != z:
                    continue
                ax.plot([a['y'], b['y']], [a['x'], b['x']], color=color, linewidth=2.5,
                        label=net['name'] if pair == net['edges'][0] else None)
                if a['z'] != b['z']:
                    if a['z'] == z:
                        ax.scatter([a['y']], [a['x']], marker='D', s=55, facecolor='none', edgecolor=color, linewidth=2)
                    elif b['z'] == z:
                        ax.scatter([b['y']], [b['x']], marker='D', s=55, facecolor='none', edgecolor=color, linewidth=2)

        for key, count in usage.items():
            kind, a, b = key[0], key[1], key[2]
            if b[0] != z:
                continue
            if kind == 'P' and a[0] == z:
                overflow = count > capacity[key] if config_path else False
                ax.plot([a[2], b[2]], [a[1], b[1]], color='red' if overflow else '#d62728',
                        linewidth=5 if overflow else 1, alpha=.25)

        metrics = data.get('metrics', {})
        caption = ' | '.join(f'{key}={metrics[key]}' for key in ('wirelength', 'via_count', 'objective', 'total_overflow', 'unrouted_nets') if key in metrics)
        if caption:
            ax.text(0.99, -0.08, caption, transform=ax.transAxes, ha='right', va='top', fontsize=8)

    handles, labels = axes[0, 0].get_legend_handles_labels()
    if handles:
        fig.legend(handles, labels, loc='lower center', ncol=min(6, len(handles)), frameon=False)
    fig.suptitle(f"Validated route: {data.get('variant', data.get('algorithm', 'router'))} — {'success' if data.get('success') else 'incomplete'}")
    fig.tight_layout(rect=(0, 0.08, 1, 0.95))
    if output_path:
        fig.savefig(output_path, dpi=180, bbox_inches='tight')
    return fig


def build_figure(data):
    if go is None:
        raise RuntimeError('Plotly is not installed; use --png for a Matplotlib static figure')
    fig = go.Figure()
    for idx, net in enumerate(data.get('nets', [])):
        path = net.get('path', [])  # Source-to-target order; never mutate input.
        color = qualitative.Dark24[idx % len(qualitative.Dark24)]
        name = net['name']
        tree_edges = net.get('tree_edges', [])
        status = 'valid' if net.get('valid', bool(path or tree_edges)) else ('unrouted' if not path and not tree_edges else 'conflicted/invalid')
        coords = {axis: [p[axis] for p in path] for axis in ('x','y','z')}
        fig.add_trace(go.Scatter3d(**coords, mode='lines', name=f'{name} ({status})',
                                  line=dict(color=color, width=5, dash='solid' if status=='valid' else 'dash')))
        if tree_edges:
            # One trace with None separators renders each shared tree edge once.
            x, y, z = [], [], []
            for a, b in tree_edges:
                x.extend([a['x'], b['x'], None]); y.extend([a['y'], b['y'], None]); z.extend([a['z'], b['z'], None])
                if a['z'] != b['z']:
                    fig.add_trace(go.Scatter3d(**{k:[a[k],b[k]] for k in ('x','y','z')},
                        mode='lines+markers', name=f'{name} VIA', legendgroup=name, showlegend=False,
                        line=dict(color=color,width=10), marker=dict(size=5,symbol='diamond',color=color),
                        hovertemplate=f'{name} VIA<br>row=%{{x}}, col=%{{y}}, layer=%{{z}}<extra></extra>'))
            fig.add_trace(go.Scatter3d(x=x, y=y, z=z, mode='lines', name=f'{name} shared tree',
                                      legendgroup=name, line=dict(color=color,width=5,dash='solid' if status=='valid' else 'dash')))
        for a,b in zip(path,path[1:]):
            if a['z'] != b['z']:
                fig.add_trace(go.Scatter3d(**{k:[a[k],b[k]] for k in ('x','y','z')},
                    mode='lines+markers', name=f'{name} VIA', legendgroup=name, showlegend=False,
                    line=dict(color=color,width=10), marker=dict(size=5,symbol='diamond',color=color),
                    hovertemplate=f'{name} VIA<br>row=%{{x}}, col=%{{y}}, layer=%{{z}}<extra></extra>'))
        terminals = net.get('terminals', [])
        if terminals:
            labels = ['S', 'T'] + ['P'] * max(0, len(terminals)-2)
            pins = list(zip(terminals, labels))
        else:
            source = net.get('source', path[0] if path else None)
            target = net.get('target', path[-1] if path else None)
            pins = [(p,label) for p,label in [(source,'S'),(target,'T')] if p is not None]
        if pins:
            fig.add_trace(go.Scatter3d(**{k:[p[k] for p,_ in pins] for k in ('x','y','z')},
                mode='markers+text', text=[label+name.removeprefix('Net') for _,label in pins],
                textposition='top center', marker=dict(size=6,color=color), showlegend=False, name=name+' pins'))
    for key,color,symbol,size in [('obstacles','#777777','square',3),('conflicts','#ff0000','x',9)]:
        points = [c['cell'] for c in data.get(key,[])] if key=='conflicts' else data.get(key,[])
        if points:
            fig.add_trace(go.Scatter3d(**{k:[p[k] for p in points] for k in ('x','y','z')},
                mode='markers', name=key.title(), marker=dict(size=size,color=color,symbol=symbol,opacity=0.5)))
    status = 'validated success' if data.get('success') else 'incomplete / legacy output'
    fig.update_layout(title=f'Grid routing — {status}',
        scene=dict(xaxis=dict(title='Row (x)',dtick=1), yaxis=dict(title='Column (y)',dtick=1),
                   zaxis=dict(title='Layer (z)',dtick=1)), margin=dict(l=0,r=0,b=0,t=45))
    return fig


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', default='output.json', help='Route JSON to visualize')
    parser.add_argument('--layout', help='Optional layout file for obstacles and terminal labels')
    parser.add_argument('--config', help='Optional physical configuration for capacity/overflow indicators')
    parser.add_argument('--layer', type=int, help='Show only this layer for static PNG output')
    parser.add_argument('--png', help='Write a publication-ready static PNG figure')
    parser.add_argument('--html', help='Write a self-contained interactive HTML figure')
    parser.add_argument('--no-show', action='store_true', help='Do not open a browser')
    args = parser.parse_args()
    data = json.loads(Path(args.input).read_text())
    if args.png:
        build_static_figure(data, Path(args.layout) if args.layout else None, args.layer,
                            Path(args.config) if args.config else None, Path(args.png))
    if args.html:
        fig = build_figure(data)
        fig.write_html(args.html, include_plotlyjs=True)
    if not args.no_show and not args.png:
        fig = build_figure(data)
        fig.show()


if __name__ == '__main__':
    main()
