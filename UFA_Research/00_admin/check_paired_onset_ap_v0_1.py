"""Direct rational AP oracle, separate from quadratic solver implementation."""
from pathlib import Path
from fractions import Fraction
from itertools import product
import json, random, sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'06_experiments'))
import paired_onset_ap_bounds_v0_1 as solver

def direct_ap(scores, labels):
    total=sum(labels)
    if not total: raise ValueError('AP undefined without positives')
    thresholds=sorted(set(scores),reverse=True)
    numerator=Fraction()
    for t in thresholds:
        new=sum(y for y,s in zip(labels,scores) if s==t)
        cum=sum(y for y,s in zip(labels,scores) if s>=t)
        rank=sum(s>=t for s in scores)
        numerator += Fraction(new*cum,rank)
    return numerator/total

def labels_for(fixed,groups,counts):
    labels=list(fixed)
    for g,k in zip(groups,counts):
        for i in (g[len(g)-k:] if k else []): labels[i]=1
    return labels

def main():
    rng=random.Random(20261203);cases=100;assignments=0;witnesses=0
    for case in range(cases):
        sizes=[rng.randint(1,3) for _ in range(case%4)]
        n=3+sum(sizes);groups=[];start=3
        for b in sizes:groups.append(list(range(start,start+b)));start+=b
        fixed=[1,0,case%2]+[0]*(n-3)
        a=[rng.randrange(5) for _ in range(n)];b=[rng.randrange(5) for _ in range(n)]
        got=solver.bounds(a,b,fixed,groups);truth={k:[] for k in ('a','b','difference')}
        for counts in product(*(range(len(g)+1) for g in groups)):
            y=labels_for(fixed,groups,counts);x=direct_ap(a,y);z=direct_ap(b,y)
            for mode,value in zip(truth,(x,z,x-z)):truth[mode].append(value)
            assignments+=1
        for mode,values in truth.items():
            record=got['bounds'][mode]
            assert Fraction(record['lower_exact'])==min(values)
            assert Fraction(record['upper_exact'])==max(values)
            for edge in ('lower','upper'):
                y=labels_for(fixed,groups,record[edge+'_suffix_counts']);x=direct_ap(a,y);z=direct_ap(b,y)
                assert {'a':x,'b':z,'difference':x-z}[mode]==Fraction(record[edge+'_exact']);witnesses+=1
    rejects=0
    for args in [([1],[1],[0],[]),([1,2],[2,1],[1,0],[[1],[1]]),([1,2],[2,1],[1,0],[[1]])]:
        try:solver.bounds(*args,cap=1)
        except ValueError:rejects+=1
    assert rejects==3
    out={'passed':True,'seed':20261203,'cases':cases,'direct_assignments':assignments,'endpoint_checks':witnesses,'invalid_contract_rejections':rejects,'scope':'Independent implementation of definition; same automated research process, not independent personnel.'}
    (ROOT/'07_logs/part_77_ap_fixture_checks.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8');print(json.dumps(out))
if __name__=='__main__':main()
