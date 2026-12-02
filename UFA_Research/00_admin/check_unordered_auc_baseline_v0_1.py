"""Direct pair-counting checks of the sorting baseline before real ablation."""
from pathlib import Path
from fractions import Fraction
import sys,itertools,random,json,hashlib
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'06_experiments'))
import unordered_paired_auc_bounds_v0_1 as method
def direct(scores,y):
    p=[i for i,v in enumerate(y) if v];n=[i for i,v in enumerate(y) if not v]
    return Fraction(sum(2*(scores[i]>scores[j])+(scores[i]==scores[j]) for i in p for j in n),2*len(p)*len(n))
def main():
    out=ROOT/'07_logs/part_74_unordered_baseline_checks.json';assert not out.exists();rng=random.Random(7402);assignments=0
    for case in range(80):
        b=1+case%7;sa=[rng.randrange(5) for _ in range(b+2)];sb=[rng.randrange(5) for _ in range(b+2)];fixed=[1,0]+[0]*b;uncertain=list(range(2,b+2));values=[]
        for bits in itertools.product([0,1],repeat=b):
            y=[1,0]+list(bits);values.append(direct(sa,y)-direct(sb,y));assignments+=1
        r=method.bounds(sa,sb,fixed,uncertain);assert Fraction(r['lower_exact'])==min(values) and Fraction(r['upper_exact'])==max(values)
        for endpoint in ['lower','upper']:
            y=list(fixed)
            for i in r[endpoint+'_positive_uncertain_indices']:y[i]=1
            assert direct(sa,y)-direct(sb,y)==Fraction(r[endpoint+'_exact'])
    report={'passed':True,'synthetic_cases':80,'binary_label_assignments_enumerated':assignments,'endpoint_witness_checks':160,'method_sha256':hashlib.sha256(Path(method.__file__).read_bytes()).hexdigest(),'shared_rank_helper':'Existing doubled-rank helper reused; direct pair-counting checks do not use it.','new_model_fits':0}
    out.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
