#!/usr/bin/env python3
"""Independent exact reference: enumerate simple path combinations per net, then canonical resource sets."""
import itertools, json, sys


def parse(layout_path, config_path):
    with open(layout_path) as f:
        lines=[l.strip() for l in f if l.strip()]
    d=[int(v) for v in lines[0].split()]
    if len(d)==2:
        layers,rows,cols=1,d[0],d[1]
    else:
        layers,rows,cols=d
    grid=[l.split() for l in lines[1:]]
    flat=[c for row in grid for c in row]
    nets={}
    for z in range(layers):
        for x in range(rows):
            for y in range(cols):
                c=flat[z*rows*cols+x*cols+y]
                if c and c[0] in 'STP' and len(c)>1:
                    n=int(c[1:]); nets.setdefault(n,{'src':None,'dst':None,'P':[]})
                    p=(z,x,y)
                    if c[0]=='S': nets[n]['src']=p
                    elif c[0]=='T': nets[n]['dst']=p
                    else: nets[n]['P'].append(p)
    c={'layers':layers,'directions':{},'edge':{},'blocked':set(),'default':1,'mode':'hard','horizontal':1,'vertical':1,'nonpreferred':0,'via':6}
    with open(config_path) as f:
        for raw in f:
            p=raw.strip().split()
            if not p: continue
            k=p[0]
            if k=='LAYERS': c['layers']=int(p[1])
            elif k=='DIRECTION': c['directions'][int(p[1])]=p[2]
            elif k=='PLANAR_HORIZONTAL_COST': c['horizontal']=int(p[1])
            elif k=='PLANAR_VERTICAL_COST': c['vertical']=int(p[1])
            elif k=='NONPREFERRED_PENALTY': c['nonpreferred']=int(p[1])
            elif k=='VIA_COST': c['via']=int(p[1])
            elif k=='DEFAULT_CAPACITY': c['default']=int(p[1])
            elif k=='MODE': c['mode']=p[1]
            elif k=='EDGE': c['edge'][resource((int(p[1]),int(p[2]),int(p[3])),(int(p[4]),int(p[5]),int(p[6])))]=int(p[7])
            elif k=='BLOCKED': c['blocked'].add((int(p[1]),int(p[2]),int(p[3])))
    return layers,rows,cols,flat,nets,c


def resource(a,b):
    if a[0]==b[0]: return ('P',)+tuple(sorted((a,b)))
    return ('V',)+tuple(sorted((a,b)))


def neighbors(p,layers,rows,cols,flat,c):
    z,x,y=p
    for q in ((z,x-1,y),(z,x+1,y),(z,x,y-1),(z,x,y+1),(z-1,x,y),(z+1,x,y)):
        if 0<=q[0]<layers and 0<=q[1]<rows and 0<=q[2]<cols:
            if flat[q[0]*rows*cols+q[1]*cols+q[2]]!='#' and q not in c['blocked']:
                yield q


def cost(c,a,b):
    if a[0]!=b[0]: return c['via']
    horizontal=a[2]!=b[2]
    value=c['horizontal'] if horizontal else c['vertical']
    d=c['directions'][a[0]]
    if d=='horizontal' and not horizontal: value+=c['nonpreferred']
    if d=='vertical' and horizontal: value+=c['nonpreferred']
    return value


def simple_paths(src,dst,limit,layers,rows,cols,flat,c):
    answer=[]
    def dfs(p,path,seen,cost_value):
        if len(answer)>=limit: return
        if p==dst:
            answer.append((tuple(path),cost_value)); return
        for q in neighbors(p,layers,rows,cols,flat,c):
            if q not in seen:
                dfs(q,path+[q],seen|{q},cost_value+cost(c,p,q))
    dfs(src,[src],{src},0)
    return answer


def edge_set(path):
    return frozenset(resource(a,b) for a,b in zip(path,path[1:]))


def run(layout_path,config_path,limit=100000):
    layers,rows,cols,flat,nets,c=parse(layout_path,config_path)
    net_paths=[]
    for n,data in sorted(nets.items()):
        if data['src'] is None or data['dst'] is None:
            return {'status':'unsupported','reason':'net without source or target'}
        paths=simple_paths(data['src'],data['dst'],limit,layers,rows,cols,flat,c)
        if not paths:
            return {'status':'infeasible','optimal_cost':None}
        net_paths.append((n,paths))
    if len(net_paths)>3:
        return {'status':'unsupported','reason':'supported limit: at most 3 nets'}
    best=None; feasible=0; counter=0
    for choices in itertools.product(*(paths for n,paths in net_paths)):
        counter+=1
        if counter>limit:
            return {'status':'unsupported','reason':'exact enumeration limit reached','limit':limit}
        usage={}
        objective=sum(choice[1] for choice in choices)
        for choice in choices:
            for r in edge_set(choice[0]): usage[r]=usage.get(r,0)+1
        if c['mode']=='hard' and any(used>c['edge'].get(r,c['default']) for r,used in usage.items()): continue
        feasible+=1
        if best is None or objective<best:
            best=objective
    if feasible==0:
        return {'status':'infeasible','optimal_cost':None,'enumerated_combinations':counter}
    return {'status':'feasible','feasible_combinations':feasible,'optimal_cost':best,'enumerated_combinations':counter}


if __name__=='__main__':
    if len(sys.argv)!=3:
        print('usage: physical_subset_oracle.py layout config'); raise SystemExit(2)
    print(json.dumps(run(*sys.argv[1:]),sort_keys=True))
