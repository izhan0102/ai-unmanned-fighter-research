"""Final review. Run without -O. Uses only the published derived inputs."""
from benchmark import read, write, table, prepare, score, menu, dense, after, sweep, count, accumulate
from statistics import mean

def mask(v,L,k):
    if k==0:
        return max(v-1,0), min(L,v+1)
    lo=v//k*k
    return lo,min(L,lo+k-1)

def inverse(v,L,k):
    label=mask(v,L,k)
    matches=[u for u in range(L+1) if mask(u,L,k)==label]
    assert matches==list(range(matches[0],matches[-1]+1))
    if k:
        assert label==(matches[0],matches[-1])
    else:
        assert len(matches)==(2 if L==1 else 1)
    return matches[0],matches[-1]

def assess(x,T,k):
    n=len(x)
    p=list(accumulate(x,initial=0))
    B=[]
    for i in range(0,n,4):
        j=min(n,i+8)
        B.append((i,j,*inverse(p[j]-p[i],j-i,k)))
    s,t=T
    ws,wt=prepare(n,B,s,t)
    d=dense(n,B)
    assert ws[t]==d[s][t]+d[t][s]
    if k==0:
        return dict(prior=ws[t],revealed=sum(l==h for i,j,l,h in B),released=len(B))
    Q=menu(n,T)
    def delta(q):
        i,j=q
        return j-i+t-s-2*max(0,min(j,t)-max(i,s))
    V={q:score(ws,wt,t,*q) for q in Q}
    for q in Q:
        assert V[q]==sweep(d,T,q,0)
    first=min(Q,key=delta)
    tied=[q for q in Q if delta(q)==delta(first)]
    opt=min(Q,key=V.get)
    row=dict(prior=ws[t],truth=count(p,T),choices=len(Q),ties=len(tied),uniform=mean(V.values()))
    for name,q in [('geometry',first),('besttie',min(tied,key=V.get)),('opt',opt)]:
        row[name]=V[q]
        row[name+'_window']=str(q)
        row[name+'_actual']=after(d,T,q,count(p,q),0)
        assert 0<=row[name+'_actual']<=V[q]<=row['prior']
    assert row['opt']<=row['besttie']<=row['geometry']
    return row

def run():
    reports=read('reports.json')
    assert len(set(r['id'] for r in reports))==len(reports)==23
    out={'reports':{k:[r['id'] for r in reports if r[k]] for k in ['ai','uncrewed','test_minutes','active_minutes']}}
    out['reports']['qualified']=[r['id'] for r in reports if r['authority_time']!='not quantified']
    n=180
    T=(45,135)
    ws,wt=prepare(n,[],*T)
    Q=menu(n,T)
    opt=min(Q,key=lambda q:score(ws,wt,T[1],*q))
    out['illustration']=dict(prior=ws[T[1]],window=opt,width=score(ws,wt,T[1],*opt),choices=len(Q))
    cases={'ALFA':[[int(g>200000000) for g in f['post_onset_gap_ns']] for f in read('gap_records.json')['records']],
           'SEAD':[list(map(int,f['bits'])) for f in read('transfer_inputs.json')]}
    rows=[]; leak=[]
    for tag,X in cases.items():
        out[tag]={}
        for i,x in enumerate(X):
            n=len(x)
            leak.append(dict(dataset=tag,file=i,**assess(x,(n//4,3*n//4),0)))
        old=[r for r in leak if r['dataset']==tag]
        out[tag]['inverse']=dict(mean=mean(r['prior'] for r in old),zero=sum(r['prior']==0 for r in old),
            revealed=sum(r['revealed'] for r in old),released=sum(r['released'] for r in old))
        for k,where in [(3,'middle'),(2,'middle'),(4,'middle'),(3,'first'),(3,'last')]:
            group=[]
            for i,x in enumerate(X):
                n=len(x)
                L=3*n//4-n//4
                s={'middle':n//4,'first':0,'last':n-L}[where]
                T=s,s+L
                group.append(dict(dataset=tag,file=i,bucket=k,target=where,s=s,t=s+L,**assess(x,T,k)))
            rows.extend(group)
            vals={key:mean(r[key] for r in group) for key in ['prior','geometry','besttie','opt','uniform','geometry_actual','opt_actual']}
            vals.update(strict=sum(r['geometry']>r['opt'] for r in group),beyond=sum(r['besttie']>r['opt'] for r in group),
                losses=sum(r['geometry_actual']<r['opt_actual'] for r in group),wins=sum(r['geometry_actual']>r['opt_actual'] for r in group),
                scores=sum(r['choices'] for r in group),zero=sum(r['prior']==0 for r in group))
            out[tag][where+str(k)]=vals
    table('audit.csv',rows)
    table('inverse.csv',leak)
    write('audit.json',out)

if __name__=='__main__':
    if not __debug__:raise RuntimeError('Use assertions')
    run()
