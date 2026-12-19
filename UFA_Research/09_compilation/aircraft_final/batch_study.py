"""Supplementary centred fixed-budget tests and asymmetric counterexample. No adaptive decisions."""
from benchmark import *
from certificates import plan

def greedy(B,n,T,M,k):
    selected=[]
    for _ in range(k):
        options=[r for r in range(len(M)) if r not in selected]
        def value(r):return batch(n,B,*T,[M[i] for i in selected+[r]],k)[-1]
        selected.append(min(options,key=value))
    return batch(n,B,*T,[M[r] for r in selected],k)[-1]

def supplement():
    rng=random.Random(9319)
    rows=[]
    for n in [8,12,16]:
        for trial in range(60):
            B,T=synth(n,rng,True)
            Q=[q for q in allq(n) if q!=T]
            M=[(*q,0) for q in rng.sample(Q,10)]
            val,chosen=plan(n,B,T,M,2)
            alternatives=[batch(n,B,*T,sub,2)[-1] for sub in combinations(M,2)]
            assert val==min(alternatives)
            g=greedy(B,n,T,M,2)
            assert g>=val
            rows.append(dict(n=n,trial=trial,prior=batch(n,B,*T,[],0)[0],optimal=val,greedy=g,uniform=statistics.mean(alternatives)))
    table('batch.csv',rows)
    return dict(cases=len(rows),strict=sum(r['greedy']>r['optimal'] for r in rows),
                means={k:statistics.mean(r[k] for r in rows) for k in ['prior','optimal','greedy','uniform']})

def test_family():
    # Exhaust over block counts, independent of the graph calculation.
    rows=[]
    for m in range(1,33):
        cells={}
        for a in range(m+1):
            for b in range(m-a+1):
                for c in range(m-a-b+1):
                    cells.setdefault((a+b,b+c),[]).append(a)
        actual=max(max(v)-min(v) for v in cells.values())
        assert actual==m//2
        rows.append(dict(cap=m,worst=actual,undirected_shortcut=m))
    table('failure_family.csv',rows)
    # Greedy trap, target counts left and right halves. Long prefix wins round one.
    n=8;T=(0,8);M=[(0,4,0),(4,8,0),(0,6,0)]
    assert plan(n,[],T,M,2)[0]==0 and greedy([],n,T,M,2)==2
    H=[list(accumulate(x,initial=0)) for x in product(range(2),repeat=n)]
    assert [brute(H,T,[m[:2] for m in subset],0) for subset in combinations(M,2)]==[0,2,2]
if __name__=='__main__':
    if not __debug__:raise RuntimeError('Enable assertions')
    test_family()
    for m in range(2,129):
        M=[(0,2*m,0),(m,2*m,0),(0,1,0)]
        assert plan(2*m,[],(0,m),M,2)[0]==0 and greedy([],2*m,(0,m),M,2)==m-1
        if m<=5:
            H=[list(accumulate(x,initial=0)) for x in product(range(2),repeat=2*m)]
            assert [brute(H,(0,m),[q[:2] for q in subset],0) for subset in combinations(M,2)]==[0,m-1,m-1]
    out=supplement()
    write('batch.json',out);print(out)
