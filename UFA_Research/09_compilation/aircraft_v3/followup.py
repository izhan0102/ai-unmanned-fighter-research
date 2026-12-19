from benchmark import *
from certificates import witness,plan
from heapq import heappop,heappush

def check_witness(n,B,T,Q,e,expected):
    c=witness(n,B,T,Q,e)
    lo,hi=c['low_prefix'],c['high_prefix']
    for p in [lo,hi]:
        assert len(p)==n+1 and p[0]==0 and all(p[j+1]-p[j] in [0,1] for j in range(n))
        assert all(l<=p[j]-p[i]<=h for i,j,l,h in B)
        assert abs(p[Q[1]]-p[Q[0]]-c['common_answer'])<=e
    assert count(hi,T)-count(lo,T)==expected==c['width']
    return c

def checks():
    rng=random.Random(9317);certs=plans=0
    for n,centre,rep in product(range(3,10),[False,True],range(40)):
        B,T=synth(n,rng,centre)
        Q=[q for q in allq(n) if q!=T]
        H=[p for p in (list(accumulate(x,initial=0)) for x in product(range(2),repeat=n)) if all(l<=p[j]-p[i]<=u for i,j,l,u in B)]
        for e in [0,1]:
            for q in Q:
                check_witness(n,B,T,q,e,brute(H,T,[q],e));certs+=1
            if centre:
                M=Q[:6]
                for k in [0,1,2]:
                    value,indices=plan(n,B,T,[(i,j,e) for i,j in M],k)
                    assert len(indices)<=k
                    assert value==brute(H,T,[M[i] for i in indices],e)
                    plans+=1
    return dict(certificates=certs,plans=plans)

def revised():
    rows=[];certs=[]
    with (D/'files.csv').open() as f:prior=list(csv.DictReader(f))
    for k,obj in enumerate(read('gap_records.json')['records']):
        x=[int(v>200000000) for v in obj['post_onset_gap_ns']]
        n=len(x);p=list(accumulate(x,initial=0));T=(n//4,3*n//4)
        B=[]
        for i in range(0,n,4):
            j=min(i+8,n);v=p[j]-p[i]
            B.append((i,j,max(0,v-1),min(j-i,v+1)))
        d=dense(n,B);Q=menu(n,T)
        exact={q:sweep(d,T,q,0) for q in Q}
        best=min(Q,key=exact.get)
        before=prior[2*k+1]
        worst=sweep(d,T,best,1)
        assert worst==int(before['opt']) and str(best)==prior[2*k]['opt_window']
        z=after(d,T,best,count(p,best),1)
        rows.append(dict(file=k,chosen=str(best),worst=worst,old_obs=int(before['opt_obs']),new_obs=z,
                         overlap_obs=int(before['overlap_obs']),changed=str(best)!=before['opt_window']))
        certs.append(dict(file=k,bounds=B,certificates=[check_witness(n,B,T,best,e,sweep(d,T,best,e)) for e in (0,1)]))
    table('secondary.csv',rows);write('attainment.json',certs)
    return dict(changes=sum(x['changed'] for x in rows),mean=statistics.mean(x['new_obs'] for x in rows),
        improved=sum(x['new_obs']<x['old_obs'] for x in rows),worse=sum(x['new_obs']>x['old_obs'] for x in rows),
        losses_to_overlap=sum(x['new_obs']>x['overlap_obs'] for x in rows))
def four_bf(n,B,s,t):
    edges=arcs(n,B)
    def run(src,rev):
        p=[math.inf]*(n+1);p[src]=0
        for _ in range(n+1):
            changed=False
            for u,v,c in edges:
                if rev:u,v=v,u
                if p[v]>p[u]+c:p[v]=p[u]+c;changed=True
            if not changed:return p
        raise ValueError('inconsistent')
    return [[x+y for x,y in zip(run(u,False),run(u,True))] for u in (s,t)]
def compare():
    rng=random.Random(9318);rows=[]
    for n in (32,64,128,256,512):
        B,T=synth(n,rng);Q=menu(n,T)
        def run(fn):
            a,b=fn(n,B,*T)
            return [score(a,b,T[1],i,j) for i,j in Q]
        expected=run(prepare)
        assert run(four_bf)==expected
        for rep in range(6):
            methods=[prepare,four_bf]
            if rep%2:methods.reverse()
            for fn in methods:
                start=time.perf_counter_ns()
                ans=run(fn)
                rows.append(dict(n=n,rep=rep,method=fn.__name__,ms=(time.perf_counter_ns()-start)/1e6))
                assert ans==expected
    table('direct_timing.csv',rows)
    return {n:{f:statistics.median(x['ms'] for x in rows if x['n']==n and x['method']==f) for f in ('prepare','four_bf')} for n in (32,64,128,256,512)}
if __name__=='__main__':
    if not __debug__:raise RuntimeError('Run without -O')
    r=dict(checks=checks(),secondary=revised(),ms=compare())
    print(r);write('followup.json',r)
