#!/usr/bin/env python3
"""Independent exhaustive-path oracle for tiny one-net physical-routing fixtures."""
import sys


def parse_layout(path):
    lines=[l.strip() for l in open(path) if l.strip()]
    dims=[int(v) for v in lines[0].split()] 
    if len(dims)==2:
        layers,rows,cols=1,dims[0],dims[1]
    else:
        layers,rows,cols=dims
    grid=[l.split() for l in lines[1:]]
    cells=[c for row in grid for c in row]
    src=dst=None
    for z in range(layers):
        for x in range(rows):
            for y in range(cols):
                c=cells[z*rows*cols+x*cols+y]
                if c.startswith('S'): src=(z,x,y)
                if c.startswith('T'): dst=(z,x,y)
    if src is None or dst is None: raise ValueError('missing terminals')
    return layers,rows,cols,cells,src,dst


def parse_config(path):
    c={'directions':{},'edge':{},'blocked':set(),'default':1,'mode':'hard','horizontal':1,'vertical':1,'nonpreferred':0,'via':6}
    for raw in open(path):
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
    return c


def resource(a,b):
    if a[0]==b[0]: return ('P',)+tuple(sorted((a,b)))
    return ('V',)+tuple(sorted((a,b)))


def edge_cost(c,a,b):
    if a[0]!=b[0]: return c['via']
    horizontal=a[2]!=b[2]
    cost=c['horizontal'] if horizontal else c['vertical']
    d=c['directions'][a[0]]
    if d=='horizontal' and not horizontal: cost+=c['nonpreferred']
    if d=='vertical' and horizontal: cost+=c['nonpreferred']
    return cost


def enumerate_paths(layers,rows,cols,cells,c,src,dst):
    def neighbors(p):
        z,x,y=p
        for q in ((z,x-1,y),(z,x+1,y),(z,x,y-1),(z,x,y+1),(z-1,x,y),(z+1,x,y)):
            if 0<=q[0]<layers and 0<=q[1]<rows and 0<=q[2]<cols:
                if cells[q[0]*rows*cols+q[1]*cols+q[2]]!='#' and q not in c['blocked']:
                    yield q
    best=None; best_path=None; feasible=0
    def dfs(p,path,seen,cost):
        nonlocal best,best_path,feasible
        if p==dst:
            feasible+=1
            if best is None or cost<best:
                best=cost; best_path=path[:]
            return
        for q in neighbors(p):
            if q in seen: continue
            r=resource(p,q)
            capacity=c['edge'].get(r,c['default'])
            if c['mode']=='hard' and capacity<1: continue
            dfs(q,path+[q],seen|{q},cost+edge_cost(c,p,q))
    dfs(src,[src],{src},0)
    return {'feasible':feasible,'optimal_cost':best,'optimal_path':best_path}


if __name__=='__main__':
    if len(sys.argv)!=3:
        print('usage: physical_oracle.py layout config'); raise SystemExit(2)
    layers,rows,cols,cells,src,dst=parse_layout(sys.argv[1])
    c=parse_config(sys.argv[2])
    import json
    print(json.dumps(enumerate_paths(layers,rows,cols,cells,c,src,dst),sort_keys=True))
