"""Exhaustive direct-pair comparison on deterministic small synthetic cases."""
from pathlib import Path
from fractions import Fraction
import sys,itertools,json,random,hashlib
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'06_experiments'))
import paired_onset_auc_bounds_v0_1 as method
def direct_auc(scores,labels):
    positives=[i for i,y in enumerate(labels) if y];negative=[i for i,y in enumerate(labels) if not y]
    return Fraction(sum(2*(scores[i]>scores[j])+(scores[i]==scores[j]) for i in positives for j in negative),2*len(positives)*len(negative))
def main():
    out=ROOT/'07_logs/part_71_exact_bound_fixtures.json';assert not out.exists();rng=random.Random(20261202);tested=0;assignments=0;example=None
    for case in range(120):
        sizes=[rng.randint(1,3) for _ in range(1+case%4)];n=2+sum(sizes);groups=[];index=2
        for size in sizes:groups.append(list(range(index,index+size)));index+=size
        fixed=[1,0]+[0]*(n-2);sa=[rng.randrange(7) for _ in range(n)];sb=[rng.randrange(7) for _ in range(n)]
        outcomes=[]
        for choices in itertools.product(*[range(k+1) for k in sizes]):
            y=method.witness(fixed,groups,choices);a=direct_auc(sa,y);b=direct_auc(sb,y);outcomes.append((a-b,a,b,choices));assignments+=1
        for mode,column in [('difference',0),('a',1),('b',2)]:
            result=method.bounds(sa,sb,fixed,groups,mode);assert Fraction(result['lower_exact'])==min(r[column] for r in outcomes) and Fraction(result['upper_exact'])==max(r[column] for r in outcomes)
            for endpoint in ['lower','upper']:
                y=method.witness(fixed,groups,result[endpoint+'_suffix_counts']);v=direct_auc(sa,y)-direct_auc(sb,y) if mode=='difference' else direct_auc(sa if mode=='a' else sb,y);assert v==Fraction(result[endpoint+'_exact'])
        paired=method.bounds(sa,sb,fixed,groups);corners=[outcomes[0][0],outcomes[-1][0]]
        if example is None and (Fraction(paired['lower_exact'])<min(corners) or Fraction(paired['upper_exact'])>max(corners)):
            example={'constructed_case_index':case,'scores_a':sa,'scores_b':sb,'fixed_labels':fixed,'groups':groups,'paired_result':paired,'two_global_corners_exact':[str(v) for v in corners],'selection':'First counterexample encountered in the declared deterministic development schedule; not untouched evidence.'}
        tested+=1
    try:method.bounds([0,1],[1,0],[0,0],[[0]])
    except ValueError:degeneracy=True
    else:raise AssertionError('Undefined feasible AUC not rejected')
    report={'passed':True,'synthetic_cases':tested,'enumerated_label_assignments':assignments,'bound_modes_per_case':3,'endpoint_witnesses_checked':tested*6,'ties_included':True,'single_class_contract_rejected':degeneracy,'model_fits':0,'method_sha256':hashlib.sha256(Path(method.__file__).read_bytes()).hexdigest(),'global_corner_counterexample':example}
    out.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8');print(json.dumps({k:v for k,v in report.items() if k!='global_corner_counterexample'},indent=2))
if __name__=='__main__':main()
