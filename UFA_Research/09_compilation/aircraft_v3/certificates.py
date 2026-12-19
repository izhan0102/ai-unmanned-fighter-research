"""Construct verifiable examples attaining the single-window width and centred batch plans."""
from windows import arcs,check,prepare,score,batch
from heapq import heappop,heappush
from math import inf

def feasible(n,B):
    edges=arcs(n,B)
    p=[0]*(n+1)
    for _ in range(n+1):
        changed=False
        for i,j,h in edges:
            if p[j]>p[i]+h:
                p[j]=p[i]+h
                changed=True
        if not changed:return [v-p[0] for v in p]
    raise ValueError("infeasible")

def witness(n,B,T,Q,e):
    """Extra passes are for one selected measurement, not part of the scoring time."""
    B=list(B)
    s,t=T;i,j=Q
    a,b=prepare(n,B,s,t)
    w=score(a,b,t,i,j,e)
    def lowest(C,u,v):
        # From v, distance to u is the upper bound on P_u-P_v.
        edges=arcs(n,C)
        p=[inf]*(n+1);p[v]=0
        for _ in range(n):
            for c,d,h in edges:p[d]=min(p[d],p[c]+h)
        return -p[u]
    low=lowest(B,s,t)
    aug=[B+[(s,t,z,z)] for z in (low,low+w)]
    report=max(lowest(C,i,j)-e for C in aug)
    paths=[feasible(n,C+[(i,j,report-e,report+e)]) for C in aug]
    return dict(target=T,query=Q,error=e,width=w,common_answer=report,
                low_prefix=paths[0],high_prefix=paths[1])

def plan(n,B,T,menu,k):
    """Recover one fixed query subset via a layered graph. All prices are measurement counts."""
    B=list(B);menu=list(menu)
    s,t=T
    # Check the centred assumptions and the value via the low-memory implementation.
    optimum=batch(n,B,s,t,menu,k)[-1]
    g=[[] for _ in range(n+1)]
    for i,j,l,h in [(i,i+1,0,1) for i in range(n)]+B:
        g[i].append((j,h-l,None));g[j].append((i,h-l,None))
    for r,(i,j,e) in enumerate(menu):
        g[i].append((j,2*e,r));g[j].append((i,2*e,r))
    dist={(s,0):0};prev={}
    heap=[(0,0,s)]
    while heap:
        w,b,i=heappop(heap)
        if dist[i,b]!=w:continue
        if i==t:
            if w!=optimum:raise ArithmeticError("batch mismatch")
            path=[]
            while (i,b)!=(s,0):
                i,b,r=prev[i,b]
                if r is not None:path.append(r)
            return w,sorted(set(path))
        for j,c,r in g[i]:
            z=b+(r is not None)
            if z<=k and w+c<dist.get((j,z),inf):
                dist[j,z]=w+c
                prev[j,z]=i,b,r
                heappush(heap,(w+c,z,j))
    raise ArithmeticError("no path")
