#!/usr/bin/env python3
import json, sys
from collections import defaultdict


def read_layout(path):
    with open(path) as stream:
        lines=[line.strip() for line in stream if line.strip()]
    dims=[int(v) for v in lines[0].split()]
    if len(dims)==2:
        rows,cols=dims; layers=1
    else:
        layers,rows,cols=dims
    tokens=[line.split() for line in lines[1:]]
    if len(tokens)!=layers*rows or any(len(row)!=cols for row in tokens):
        raise ValueError('invalid layout shape')
    cells=[cell for row in tokens for cell in row]
    nets={}
    for z in range(layers):
        for x in range(rows):
            for y in range(cols):
                cell=cells[z*rows*cols+x*cols+y]
                if cell.startswith('S') or cell.startswith('T') or cell.startswith('P'):
                    if len(cell)<2: raise ValueError('malformed pin')
                    net=int(cell[1:]); role=cell[0]
                    nets.setdefault(net,{'src':None,'dst':None,'terminals':[]})
                    p=(z,x,y)
                    if role=='S': nets[net]['src']=p
                    if role=='T': nets[net]['dst']=p
                    if role=='P': nets[net]['terminals'].append(p)
    for net,data in nets.items():
        if data['src'] is None or data['dst'] is None: raise ValueError('incomplete net')
        data['terminals']=[data['src'],data['dst']]+data['terminals']
    return layers,rows,cols,cells,nets


def read_config(path):
    c={'mode':'','directions':{},'edge':{},'blocked':set(),'default':1,
       'horizontal':1,'vertical':1,'nonpreferred':0,'via':6,'penalty':100,
       'congestion_variant':'d0','congestion_alpha':100,'congestion_beta':50,
       'congestion_max_iterations':10,'congestion_runtime_ms':1000.0,
       'net_order':'numeric','selective_limit':64}
    seen=set(); seen_edges=set(); seen_blocked=set(); seen_directions=set()

    def scalar(p,key,minimum,maximum,kind=int):
        if len(p)!=2: raise ValueError('trailing/missing '+key)
        try:
            value=kind(p[1])
        except (TypeError,ValueError):
            raise ValueError('invalid '+key)
        if isinstance(value,bool) or value<minimum or value>maximum:
            raise ValueError('invalid '+key)
        return value

    with open(path) as stream:
        raw_lines=stream.readlines()
    for raw in raw_lines:
        line=raw.strip()
        if not line: continue
        p=line.split(); k=p[0]
        if k not in ('EDGE','BLOCKED','DIRECTION'):
            if k in seen: raise ValueError('duplicate config key '+k)
            seen.add(k)
        if k=='LAYERS':
            c['layers']=scalar(p,k,1,1000000,int)
        elif k=='DIRECTION':
            if len(p)!=3: raise ValueError('malformed DIRECTION')
            z=int(p[1])
            if z in seen_directions: raise ValueError('duplicate DIRECTION for layer')
            if z<0 or p[2] not in ('horizontal','vertical','both'): raise ValueError('invalid DIRECTION')
            seen_directions.add(z); c['directions'][z]=p[2]
        elif k=='PLANAR_HORIZONTAL_COST': c['horizontal']=scalar(p,k,0,1000000000000)
        elif k=='PLANAR_VERTICAL_COST': c['vertical']=scalar(p,k,0,1000000000000)
        elif k=='NONPREFERRED_PENALTY': c['nonpreferred']=scalar(p,k,0,1000000000000)
        elif k=='VIA_COST': c['via']=scalar(p,k,0,1000000000000)
        elif k=='SOFT_OVERFLOW_PENALTY': c['penalty']=scalar(p,k,0,1000000000000)
        elif k=='DEFAULT_CAPACITY': c['default']=scalar(p,k,0,1000000000)
        elif k=='MODE':
            if len(p)!=2 or p[1] not in ('hard','soft'): raise ValueError('invalid mode')
            c['mode']=p[1]
        elif k=='CONGESTION_VARIANT':
            if len(p)!=2 or p[1] not in ('d0','d1','d2','d3'): raise ValueError('invalid CONGESTION_VARIANT')
            c['congestion_variant']=p[1]
        elif k=='CONGESTION_ALPHA': c['congestion_alpha']=scalar(p,k,0,1000000000000)
        elif k=='CONGESTION_BETA': c['congestion_beta']=scalar(p,k,0,1000000000000)
        elif k=='CONGESTION_MAX_ITERATIONS': c['congestion_max_iterations']=scalar(p,k,0,1000000)
        elif k=='CONGESTION_RUNTIME_MS':
            c['congestion_runtime_ms']=float(scalar(p,k,0,1000000000000))
        elif k=='CONGESTION_NET_ORDER':
            if len(p)!=2 or p[1] not in ('numeric','reverse'): raise ValueError('invalid CONGESTION_NET_ORDER')
            c['net_order']=p[1]
        elif k=='CONGESTION_SELECTIVE_LIMIT': c['selective_limit']=scalar(p,k,0,1000000)
        elif k=='EDGE':
            if len(p)!=8: raise ValueError('malformed EDGE')
            try:
                a=(int(p[1]),int(p[2]),int(p[3])); b=(int(p[4]),int(p[5]),int(p[6]))
                capacity=int(p[7])
            except (TypeError,ValueError):
                raise ValueError('invalid EDGE')
            if capacity<0 or capacity>1000000000:
                raise ValueError('invalid EDGE')
            r=resource(a,b)
            if r in seen_edges: raise ValueError('duplicate EDGE resource')
            seen_edges.add(r)
            c['edge'][r]=capacity
        elif k=='BLOCKED':
            if len(p)!=4: raise ValueError('malformed BLOCKED')
            try: pnt=(int(p[1]),int(p[2]),int(p[3]))
            except (TypeError,ValueError): raise ValueError('malformed BLOCKED')
            if pnt in seen_blocked: raise ValueError('duplicate BLOCKED vertex')
            seen_blocked.add(pnt); c['blocked'].add(pnt)
        else: raise ValueError('unknown config key '+k)
    if c['mode'] not in ('hard','soft'): raise ValueError('invalid mode')
    if 'LAYERS' not in seen: raise ValueError('missing LAYERS')
    if 'MODE' not in seen: raise ValueError('missing MODE')
    return c


def resource(a,b):
    if a[0]==b[0]:
        return ('P',)+tuple(sorted((a,b)))
    a,b=sorted((a,b))
    return ('V',a,b)


def index(layers,rows,cols,p):
    z,x,y=p
    return z*rows*cols+x*cols+y


def validate(layout_path,config_path,output_path):
    layers,rows,cols,cells,nets=read_layout(layout_path)
    c=read_config(config_path)
    if c.get('layers')!=layers or set(c['directions'])!=set(range(layers)):
        raise ValueError('configuration/dimension mismatch')
    with open(output_path) as stream:
        data=json.load(stream)
    if not isinstance(data,dict): raise ValueError('output must be a JSON object')
    if data.get('routing_mode')!='physical_capacity': raise ValueError('wrong routing mode')
    if data.get('mode')!=c['mode']: raise ValueError('mode mismatch')
    if not isinstance(data.get('success'),bool): raise ValueError('malformed success flag')
    usage=defaultdict(int); usage_by_net={}; wirelength=via_count=objective=0
    errors=[]
    output_nets=data.get('nets')
    if not isinstance(output_nets,list): raise ValueError('nets must be a JSON array')
    if any(not isinstance(net,dict) or not isinstance(net.get('name'),str) or not isinstance(net.get('routed'),bool) or not isinstance(net.get('edges'),list) for net in output_nets):
        raise ValueError('malformed net output')
    results={net['name']:net for net in output_nets}
    if set(results)!=set('Net'+str(n) for n in nets): raise ValueError('net set mismatch')
    for net_id,data_net in nets.items():
        name='Net'+str(net_id); route=results[name]
        if not route.get('routed'):
            continue
        edges=[]
        seen_resources=set()
        for pair in route['edges']:
            if not isinstance(pair,list) or len(pair)!=2 or any(not isinstance(v,dict) or set(('z','x','y'))-set(v) for v in pair):
                errors.append(name+': malformed edge object'); continue
            if any(isinstance(v[k],bool) or not isinstance(v[k],int) for v in pair for k in ('z','x','y')):
                errors.append(name+': malformed edge coordinate'); continue
            a=tuple(pair[0][k] for k in ('z','x','y'))
            b=tuple(pair[1][k] for k in ('z','x','y'))
            if sum(abs(a[i]-b[i]) for i in range(3))!=1:
                errors.append(name+': illegal edge jump'); continue
            if not (0<=a[0]<layers and 0<=b[0]<layers and 0<=a[1]<rows and 0<=b[1]<rows and 0<=a[2]<cols and 0<=b[2]<cols):
                errors.append(name+': edge outside grid'); continue
            if cells[index(layers,rows,cols,a)]=='#' or cells[index(layers,rows,cols,b)]=='#':
                errors.append(name+': obstacle edge'); continue
            if a in c['blocked'] or b in c['blocked']:
                errors.append(name+': blocked edge endpoint'); continue
            for foreign_id,foreign in nets.items():
                foreign_terminals=foreign['terminals']
                if foreign_id!=net_id and (a in foreign_terminals or b in foreign_terminals):
                    errors.append(name+': foreign terminal cell used');
            r=resource(a,b)
            if r in seen_resources: errors.append(name+': duplicate resource')
            seen_resources.add(r)
            edges.append((a,b,r))
        # Independent connectivity: build a small graph and require all terminals in one component.
        adj=defaultdict(set)
        vertices=set()
        for a,b,r in edges:
            adj[a].add(b); adj[b].add(a); vertices.update((a,b))
        terminals=data_net['terminals']
        if not terminals: terminals=[data_net['src'],data_net['dst']]
        for terminal in terminals:
            if terminal not in vertices and terminal not in (vertices):
                if sum(1 for pair in route['edges'] if terminal==tuple(pair[0][k] for k in ('z','x','y')))==0:
                    if terminal!=data_net['src'] or len(edges)>0:
                        pass
        root=data_net['src']
        vertices.add(root)
        for terminal in terminals:
            vertices.add(terminal)
        stack=[root]; reached=set()
        while stack:
            p=stack.pop()
            if p in reached: continue
            reached.add(p); stack.extend(adj[p])
        for terminal in terminals:
            if terminal not in reached: errors.append(name+': terminal disconnected '+str(terminal))
        for a,b,r in edges:
            if a not in reached or b not in reached:
                errors.append(name+': disconnected route component')
        for a,b,r in edges:
            if r not in c['edge']:
                capacity=c['default']
            else:
                capacity=c['edge'][r]
            if capacity==0:
                errors.append(name+': zero-capacity resource')
        for r in seen_resources:
            usage[r]+=1
        usage_by_net[name]=seen_resources
        accounted=set()
        for a,b,r in edges:
            if r in accounted: continue
            accounted.add(r)
            if a[0]==b[0]:
                wirelength+=1
                horizontal=a[2]!=b[2]
                cost=c['horizontal'] if horizontal else c['vertical']
                direction=c['directions'][a[0]]
                if (direction=='horizontal' and not horizontal) or (direction=='vertical' and horizontal): cost+=c['nonpreferred']
            else:
                via_count+=1; cost=c['via']
            objective+=cost
    overflow=0; maximum=0
    for r,used in usage.items():
        capacity=c['edge'].get(r,c['default'])
        ov=max(0,used-capacity); overflow+=ov; maximum=max(maximum,ov)
    if c['mode']=='hard':
        for r,used in usage.items():
            if used>c['edge'].get(r,c['default']): errors.append('hard capacity: '+str(r))
    metrics=data.get('metrics',{})
    if not isinstance(metrics,dict): raise ValueError('metrics must be a JSON object')
    for key in ('wirelength','via_count','objective','total_overflow','max_overflow','unrouted_nets'):
        value=metrics.get(key)
        if isinstance(value,bool) or not isinstance(value,(int,float)): raise ValueError('malformed metric type: '+key)
    expected={'wirelength':wirelength,'via_count':via_count,'objective':objective,
              'total_overflow':overflow,'max_overflow':maximum,
              'unrouted_nets':sum(not n.get('routed') for n in data['nets'])}
    for k,v in expected.items():
        if metrics.get(k)!=v: errors.append('metric mismatch '+k+': '+str(metrics.get(k))+' != '+str(v))
    success=not errors and all(n.get('routed') for n in data['nets'])
    if success!=data.get('success'): errors.append('success flag mismatch')
    success=success and success==data.get('success')
    serial_usage={str(resource):used for resource,used in usage.items()}
    return {'success':success,'errors':errors,'metrics':expected,'usage':serial_usage}


if __name__=='__main__':
    if len(sys.argv)!=4:
        print('usage: validate_physical.py layout config output'); raise SystemExit(2)
    try:
        result=validate(*sys.argv[1:])
    except Exception as exc:
        print('INVALID: '+str(exc)); raise SystemExit(1)
    print(json.dumps(result,sort_keys=True))
    raise SystemExit(0 if result['success'] else 2)
