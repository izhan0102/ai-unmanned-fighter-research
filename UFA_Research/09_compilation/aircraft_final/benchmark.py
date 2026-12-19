from pathlib import Path
import csv, json, random, math, statistics, platform, sys, time, tracemalloc
from itertools import combinations,product,accumulate
import numpy as np
import scipy
from scipy.optimize import milp,LinearConstraint,Bounds
from windows import prepare,score,batch,arcs

D=Path(__file__).resolve().parent
def read(f):return json.loads((D/f).read_text(encoding='utf-8-sig'))
def write(f,o):(D/f).write_text(json.dumps(o,indent=2)+'\n')
def table(f,rows):
    with (D/f).open('w',newline='') as stream:
        w=csv.DictWriter(stream,fieldnames=rows[0],lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
def count(p,q):return p[q[1]]-p[q[0]]
def allq(n):return list(combinations(range(n+1),2))
def synth(n,rng,centre=False):
    p=list(accumulate([rng.randrange(2) for _ in range(n)],initial=0))
    B=[]
    for _ in range(n):
        i,j=sorted(rng.sample(range(n+1),2))
        if centre:
            l=rng.randint(0,(j-i)//2)
            h=j-i-l
        else:
            v=p[j]-p[i]
            l,h=rng.randint(0,v),rng.randint(v,j-i)
        B.append((i,j,l,h))
    return B,tuple(sorted(rng.sample(range(n+1),2)))
def menu(n,target):
    return sorted((i,i+length) for length in [n//6,n//3,2*n//3] for i in range(n-length+1) if (i,i+length)!=target)
def dense(n,B):
    d=np.full((n+1,n+1),10**8,dtype=np.int64)
    np.fill_diagonal(d,0)
    for i,j,h in arcs(n,B):d[i,j]=min(d[i,j],h)
    for k in range(n+1):np.minimum(d,d[:,k,None]+d[None,k,:],out=d)
    if np.min(np.diag(d))<0:raise ValueError('inconsistent')
    return d.tolist()
def after(d,T,q,x,e):
    s,t=T
    i,j=q
    def up(a,b):
        return min(d[a][b],d[a][i]+x+e+d[j][b],d[a][j]-x+e+d[i][b])
    return up(s,t)+up(t,s)
def sweep(d,T,q,e):
    i,j=q
    return max(after(d,T,q,x,e) for x in range(-d[j][i]-e,d[i][j]+e+1))
def brute(H,T,Q,e):
    cells={}
    for h in H:
        v=count(h,T)
        for ans in product(*(range(count(h,q)-e,count(h,q)+e+1) for q in Q)):
            l,u=cells.get(ans,(v,v))
            cells[ans]=min(l,v),max(u,v)
    return max(u-l for l,u in cells.values())
def mip(n,B,T,q,e):
    # Two binary histories, separate from graph and prefix calculations.
    def row(i,j):
        a=np.zeros(n)
        a[i:j]=1
        return a
    null=np.zeros(n)
    rows=[]; lo=[]; hi=[]
    for i,j,l,h in B:
        x=row(i,j)
        rows.extend([np.r_[x,null],np.r_[null,x]])
        lo.extend([l,l]);hi.extend([h,h])
    x=row(*q)
    rows.append(np.r_[x,-x]);lo.append(-2*e);hi.append(2*e)
    y=row(*T)
    r=milp(np.r_[-y,y],integrality=np.ones(2*n),bounds=Bounds(0,1),constraints=LinearConstraint(rows,lo,hi),options={'mip_rel_gap':0})
    if not r.success or abs(r.fun-round(r.fun))>1e-7:raise RuntimeError(str(r))
    return int(round(-r.fun))
def small():
    rng=random.Random(9317)
    logs=[]
    for n,centre,rep in product(range(3,10),[False,True],range(40)):
        B,T=synth(n,rng,centre)
        Q=[q for q in allq(n) if q!=T]
        H=[p for p in (list(accumulate(x,initial=0)) for x in product(range(2),repeat=n)) if all(l<=p[j]-p[i]<=u for i,j,l,u in B)]
        assert H
        s,t=T
        ws,wt=prepare(n,B,s,t)
        d=dense(n,B)
        for e in [0,1]:
            vals=[score(ws,wt,t,*q,e) for q in Q]
            direct=[brute(H,T,[q],e) for q in Q]
            assert vals==direct==[sweep(d,T,q,e) for q in Q],(B,T,vals,direct)
            ip=mip(n,B,T,Q[0],e)
            assert vals[0]==ip
            budgets=[]
            if centre:
                M=Q[:6]
                budgets=batch(n,B,s,t,[(i,j,e) for i,j in M],2)
                for k in range(3):
                    assert budgets[k]==min(brute(H,T,c,e) for c in combinations(M,k)),(n,B,T,k)
            logs.append(dict(n=n,centred=centre,rep=rep,target=str(T),error=e,histories=len(H),queries=len(Q),positive_gains=sum(x<ws[t] for x in vals),prior=ws[t],best=min(vals),first_ip=ip,subset_optima=str(budgets)))
    table('small.csv',logs)
    return dict(instances=len(logs)//2,one_query_scores=sum(x['queries'] for x in logs),positive_gain_scores=sum(x['positive_gains'] for x in logs),milp_scores=len(logs),centred_budget_checks=sum(x['centred']*3 for x in logs))
def archive():
    logs=[];candidates=[]
    for ix,f in enumerate(read('gap_records.json')['records']):
        x=[int(v>200000000) for v in f['post_onset_gap_ns']]
        n=len(x);p=list(accumulate(x,initial=0));T=(n//4,3*n//4)
        B=[]
        for i in range(0,n,4):
            j=min(i+8,n)
            v=p[j]-p[i]
            B.append((i,j,max(0,v-1),min(j-i,v+1)))
        d=dense(n,B);s,t=T
        ws,wt=prepare(n,B,s,t)
        Q=menu(n,T)
        def overlap(q):return max(0,min(q[1],t)-max(q[0],s))
        for e in [0,1]:
            vals={q:score(ws,wt,t,*q,e) for q in Q}
            actual={q:after(d,T,q,count(p,q),e) for q in Q}
            for i,j in Q:
                q=i,j
                assert vals[q]==sweep(d,T,q,e)
                assert 0<=actual[q]<=vals[q]<=ws[t]
                candidates.append(dict(file=ix,error=e,i=i,j=j,worst=vals[q],observed=actual[q],truth=count(p,q)))
            policies=dict(opt=min(Q,key=vals.get),overlap=min(Q,key=lambda q:(-overlap(q),q[1]-q[0]-overlap(q))),widest=max(Q,key=lambda q:d[q[0]][q[1]]+d[q[1]][q[0]]))
            row=dict(file=ix,n=n,s=s,t=t,error=e,truth=count(p,T),prior=ws[t],choices=len(Q))
            for k,q in policies.items():
                row[k+'_window']=str(q);row[k]=vals[q];row[k+'_obs']=actual[q]
            row.update(uniform=statistics.mean(vals.values()),uniform_obs=statistics.mean(actual.values()))
            logs.append(row)
    table('files.csv',logs);table('candidates.csv',candidates)
    out={}
    for e in [0,1]:
        z=[x for x in logs if x['error']==e]
        keys=['prior','opt','uniform','overlap','widest','opt_obs','uniform_obs','overlap_obs','widest_obs']
        out[e]=dict(mean={k:statistics.mean(x[k] for x in z) for k in keys},strict_wins={k:sum(x['opt']<x[k] for x in z) for k in ['prior','uniform','overlap','widest']},observed_losses={k:sum(x['opt_obs']>x[k+'_obs'] for x in z) for k in ['uniform','overlap','widest']},choices=sum(x['choices'] for x in z))
    return out
def timing():
    rng=random.Random(9318)
    rows=[]
    for n in [32,64,128,256,512]:
        B,T=synth(n,rng);s,t=T;Q=menu(n,T)
        def run(mode):
            if mode=='sparse':ws,wt=prepare(n,B,s,t)
            else:
                d=dense(n,B)
                if mode=='sweep':return [sweep(d,T,q,0) for q in Q]
                ws,wt=([d[i][j]+d[j][i] for j in range(n+1)] for i in T)
            return [score(ws,wt,t,*q) for q in Q]
        expected=run('sparse')
        for mode in ['sparse','dense','sweep']:
            assert run(mode)==expected
            times=[]
            for _ in range(3):
                start=time.perf_counter_ns()
                result=run(mode)
                times.append((time.perf_counter_ns()-start)/1e6)
                assert result==expected
            tracemalloc.start()
            run(mode)
            peak=tracemalloc.get_traced_memory()[1];tracemalloc.stop()
            rows.append(dict(n=n,method=mode,queries=len(Q),ms1=times[0],ms2=times[1],ms3=times[2],median_ms=statistics.median(times),peak_bytes=peak))
    table('timing.csv',rows)
def boundaries():
    B=[(0,3,0,1)]
    H=[[0,0,0,0],[0,1,1,1],[0,0,1,1],[0,0,0,1]]
    T=(0,1);Q=[(0,2),(1,3)]
    assert [brute(H,T,q,0) for q in [[],Q[:1],Q[1:],Q]]==[1,1,1,0]
    for f in [lambda:batch(3,B,0,1,[(0,2,0),(1,3,0)],2),lambda:prepare(3,B+[(0,2,2,2)],0,1),lambda:prepare(2,[(0,3,0,1)],0,2)]:
        try:f()
        except ValueError:continue
        raise RuntimeError('expected rejection')
if __name__=='__main__':
    if not __debug__:raise RuntimeError('Run without -O')
    boundaries()
    result=dict(environment=[sys.version,platform.system(),platform.machine(),np.__version__,scipy.__version__],small=small(),archive=archive())
    print(result,flush=True)
    timing()
    write('benchmark.json',result)
