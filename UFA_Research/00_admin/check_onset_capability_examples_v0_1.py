"""Direct pairwise enumeration of the three claimed development sign gains."""
from pathlib import Path
from fractions import Fraction
import csv,itertools,json,random
ROOT=Path(__file__).resolve().parents[1]
def auc(scores,y):
    p=[i for i,v in enumerate(y) if v];n=[i for i,v in enumerate(y) if not v]
    return Fraction(sum(2*(scores[i]>scores[j])+(scores[i]==scores[j]) for i in p for j in n),2*len(p)*len(n))
def main():
    source=ROOT/'06_experiments/results/onset_ablation_capability_v0_1'
    with (source/'all_cases.csv').open(encoding='utf-8',newline='') as f:rows=list(csv.DictReader(f))
    chosen={int(r['case']):r for r in rows if r['additional_sign_identification']=='True'};assert len(chosen)==3;rng=random.Random(20261202);enumerated=0
    for case in range(120):
        sizes=[rng.randint(1,3) for _ in range(1+case%4)];n=2+sum(sizes);groups=[];index=2
        for size in sizes:groups.append(list(range(index,index+size)));index+=size
        a=[rng.randrange(7) for _ in range(n)];b=[rng.randrange(7) for _ in range(n)]
        if case not in chosen:continue
        un=[];ordered=[]
        for bits in itertools.product([0,1],repeat=n-2):
            y=[1,0]+list(bits);v=auc(a,y)-auc(b,y);un.append(v);enumerated+=1
            if all([y[i] for i in g]==sorted(y[i] for i in g) for g in groups):ordered.append(v)
        row=chosen[case]
        for value,key in [(min(un),'unordered_lower'),(max(un),'unordered_upper'),(min(ordered),'ordered_lower'),(max(ordered),'ordered_upper')]:assert abs(float(value)-float(row[key]))<1e-12
        assert min(un)<=0<=max(un) and (max(ordered)<0 or min(ordered)>0)
    report={'passed':True,'selected_development_sign_gain_cases_checked':3,'all_unordered_binary_assignments_for_these_cases':enumerated,'method':'Direct positive-negative pair counting and explicit monotone-label filtering; no rank helper or DP imported','scope':'Validates the selected mathematical examples, not their prevalence in new data or any aircraft result.'}
    (ROOT/'07_logs/part_76_constructed_capability_checks.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
