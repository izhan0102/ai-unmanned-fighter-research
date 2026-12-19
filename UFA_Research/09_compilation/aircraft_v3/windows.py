"""Offline interval measurement selection. Python integers, prefix nodes 0..n."""
from heapq import heappush, heappop
from math import inf

def check(n,i,j):
    if not (type(i) is type(j) is int and 0<=i<j<=n):
        raise ValueError("invalid interval")

def arcs(n,bounds):
    if type(n)!=int or n<1: raise ValueError("invalid length")
    edges=[]
    for i,j,l,h in [(i,i+1,0,1) for i in range(n)]+list(bounds):
        check(n,i,j)
        if not (type(l) is type(h) is int and l<=h):raise ValueError("invalid bounds")
        edges.extend([(i,j,h),(j,i,-l)])
    return edges

def sssp(graph,initial):
    dist=list(initial)
    heap=[]
    for i,x in enumerate(dist):
        if x<inf:heappush(heap,(x,i))
    while heap:
        x,i=heappop(heap)
        if x!=dist[i]:continue
        for j,c in graph[i]:
            if x+c<dist[j]:
                dist[j]=x+c
                heappush(heap,(x+c,j))
    return dist

def prepare(n,bounds,s,t):
    check(n,s,t)
    edges=arcs(n,bounds)
    N=n+1
    p=[0]*N
    for _ in range(N):
        changed=False
        for i,j,h in edges:
            if p[i]+h<p[j]:
                p[j]=p[i]+h
                changed=True
        if not changed:break
    else:raise ValueError("inconsistent evidence")
    g=[[] for _ in p]
    r=[[] for _ in p]
    for i,j,h in edges:
        cost=h+p[i]-p[j]
        g[i].append((j,cost))
        r[j].append((i,cost))
    def widths(source):
        initial=[inf]*N
        initial[source]=0
        return [a+b for a,b in zip(sssp(g,initial),sssp(r,initial))]
    return widths(s),widths(t)

def score(ws,wt,t,i,j,error=0):
    check(len(ws)-1,i,j)
    if type(error)!=int or error<0:raise ValueError('invalid error')
    return min(ws[t],ws[i]+wt[j]+2*error,ws[j]+wt[i]+2*error)

def batch(n,bounds,s,t,menu,budget):
    """Centred binary-bin model only. Returns optima for 0..budget measurements."""
    check(n,s,t)
    if type(budget)!=int or budget<0:raise ValueError('invalid budget')
    bounds=list(bounds)
    arcs(n,bounds)
    g=[[] for _ in range(n+1)]
    for i,j,l,h in [(i,i+1,0,1) for i in range(n)]+bounds:
        if l+h!=j-i:raise ValueError("not centred")
        g[i].append((j,h-l))
        g[j].append((i,h-l))
    menu=list(menu)
    for i,j,e in menu:
        check(n,i,j)
        if type(e)!=int or e<0:raise ValueError('invalid error')
    arr=[inf]*(n+1)
    arr[s]=0
    prev=sssp(g,arr)
    result=[prev[t]]
    for _ in range(budget):
        start=prev.copy()
        for i,j,e in menu:
            start[i]=min(start[i],prev[j]+2*e)
            start[j]=min(start[j],prev[i]+2*e)
        prev=sssp(g,start)
        result.append(prev[t])
    return result
