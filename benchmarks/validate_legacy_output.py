#!/usr/bin/env python3
import json, sys


def read_layout(path):
    with open(path) as f:
        lines=[line.strip() for line in f if line.strip()]
    dims=[int(v) for v in lines[0].split()] 
    if len(dims)==2:
        layers,rows,cols=1,dims[0],dims[1]
    else:
        layers,rows,cols=dims
    grid=[line.split() for line in lines[1:]]
    if len(grid)!=layers*rows or any(len(row)!=cols for row in grid): raise ValueError('invalid layout shape')
    cells=[cell for row in grid for cell in row]
    nets={}
    for z in range(layers):
        for x in range(rows):
            for y in range(cols):
                cell=cells[z*rows*cols+x*cols+y]
                if len(cell)>=2 and cell[0] in 'STP':
                    n=int(cell[1:]); nets.setdefault(n,{'src':None,'dst':None,'P':[]})
                    p=(z,x,y)
                    if cell[0]=='S': nets[n]['src']=p
                    elif cell[0]=='T': nets[n]['dst']=p
                    else: nets[n]['P'].append(p)
    for n,v in nets.items():
        if v['src'] is None or v['dst'] is None: raise ValueError('incomplete net')
    return layers,rows,cols,cells,nets


def validate(layout_path,output_path):
    layers,rows,cols,cells,nets=read_layout(layout_path)
    data=json.load(open(output_path))
    if data.get('routing_mode')=='physical_capacity': raise ValueError('physical output supplied to legacy validator')
    if data.get('algorithm') not in ('astar','dijkstra','bfs'): raise ValueError('malformed legacy algorithm')
    if data.get('terminal_order') not in ('input','nearest'): raise ValueError('malformed terminal order')
    if data.get('nearest_selector') not in ('repeated','multisource',''):
        if data.get('terminal_order')=='nearest': raise ValueError('malformed nearest selector')
    output_nets=data.get('nets')
    if not isinstance(output_nets,list) or len(output_nets)!=len(nets): raise ValueError('net count mismatch')
    owners= {}
    wire=via=0
    errors=[]
    for n,route in zip(sorted(nets),output_nets):
        expected=nets[n]; name='Net'+str(n)
        if route.get('name')!=name: errors.append(name+': name mismatch')
        terminals=[expected['src'],expected['dst']]+expected['P']
        seen=set(); adj={}
        if 'path' in route and isinstance(route['path'],list) and route['path']:
            path=[]
            for p in route['path']:
                if not isinstance(p,dict) or set(p)!={'z','x','y'} or any(isinstance(p[k],bool) or not isinstance(p[k],int) for k in ('z','x','y')):
                    errors.append(name+': malformed point'); continue
                path.append((p['z'],p['x'],p['y']))
            if not path:
                if route.get('valid',False): errors.append(name+': empty route')
                continue
            if path[0]!=expected['src'] or path[-1]!=expected['dst']: errors.append(name+': wrong endpoints')
            for i,p in enumerate(path):
                z,x,y=p
                if not (0<=z<layers and 0<=x<rows and 0<=y<cols): errors.append(name+': out of bounds'); continue
                if cells[z*rows*cols+x*cols+y]=='#': errors.append(name+': obstacle')
                seen.add(p); owners.setdefault(p,[]).append(n)
                if i:
                    prev=path[i-1]
                    if sum(abs(p[k]-prev[k]) for k in range(3))!=1:
                        errors.append(name+': illegal edge jump')
                    elif p[0]==prev[0]: wire+=1
                    else: via+=1
            if seen:
                adj.setdefault(path[0],set())
                for i in range(1,len(path)):
                    adj.setdefault(path[i-1],set()).add(path[i]); adj.setdefault(path[i],set()).add(path[i-1])
        elif 'tree_edges' in route and isinstance(route['tree_edges'],list):
            for pair in route['tree_edges']:
                if not isinstance(pair,list) or len(pair)!=2: errors.append(name+': malformed tree edge'); continue
                edge=[]
                for p in pair:
                    if not isinstance(p,dict) or set(p)!={'z','x','y'} or any(isinstance(p[k],bool) or not isinstance(p[k],int) for k in ('z','x','y')):
                        errors.append(name+': malformed tree point'); edge=[]; break
                    edge.append((p['z'],p['x'],p['y']))
                if len(edge)!=2: continue
                a,b=edge
                if sum(abs(a[k]-b[k]) for k in range(3))!=1: errors.append(name+': illegal tree edge'); continue
                if not (0<=a[0]<layers and 0<=a[1]<rows and 0<=a[2]<cols and 0<=b[0]<layers and 0<=b[1]<rows and 0<=b[2]<cols): errors.append(name+': tree edge out of bounds'); continue
                seen.update((a,b)); owners.setdefault(a,[]).append(n); owners.setdefault(b,[]).append(n)
                adj.setdefault(a,set()).add(b); adj.setdefault(b,set()).add(a)
                if a[0]==b[0]: wire+=1
                else: via+=1
        elif route.get('valid',False):
            errors.append(name+': missing path or tree_edges'); continue
        reached=set(); stack=[terminals[0]] if terminals and terminals[0] in seen else []
        while stack:
            p=stack.pop()
            if p in reached: continue
            reached.add(p)
            stack.extend(adj.get(p,set()))
        if route.get('valid',False):
            for terminal in terminals:
                if terminal not in reached: errors.append(name+': terminal disconnected')
    for p,owner_nets in owners.items():
        if len(set(owner_nets))>1: errors.append('cross-net conflict: '+str(p))
    metrics=data.get('metrics',{})
    expected_metrics={'wirelength':wire,'via_count':via,'weighted_cost':wire+6*via,
                      'unrouted_nets':sum(not route.get('valid',False) for route in output_nets)}
    for k,v in expected_metrics.items():
        if metrics.get(k)!=v: errors.append('metric mismatch '+k)
    success=not errors and data.get('success') is True
    return {'success':success,'errors':errors,'metrics':expected_metrics}


if __name__=='__main__':
    if len(sys.argv)!=3:
        print('usage: validate_legacy_output.py layout output'); raise SystemExit(2)
    try:
        result=validate(*sys.argv[1:])
    except Exception as e:
        print('INVALID: '+str(e)); raise SystemExit(1)
    print(json.dumps(result,sort_keys=True))
    raise SystemExit(0 if result['success'] else 2)
