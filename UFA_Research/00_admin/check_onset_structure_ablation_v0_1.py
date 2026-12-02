"""Independent sorting-bound calculation, endpoint ranks and nesting checks."""
from pathlib import Path
from collections import defaultdict
from fractions import Fraction
import csv,gzip,hashlib,json,itertools
from check_alfa_paired_ridge_policy_v0_1 import independent_metrics
ROOT=Path(__file__).resolve().parents[1]
def ranks(values):
    result=[0]*len(values);seen=0
    for score,group in itertools.groupby(sorted(zip(values,range(len(values)))),key=lambda r:r[0]):
        items=list(group);rank2=2*seen+len(items)+1
        for _,i in items:result[i]=rank2
        seen+=len(items)
    return result
def main():
    output=ROOT/'06_experiments/results/onset_structure_ablation_v0_1';source=ROOT/'06_experiments/results/paired_onset_auc_bounds_v0_1';cfg=json.loads((output/'config_before_ablation.json').read_text(encoding='utf-8'))
    for name,h in cfg['input_hashes'].items():assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==h
    with gzip.open(source/'score_inputs.csv.gz','rt',encoding='utf-8',newline='') as f:rr=list(csv.DictReader(f))
    sessions=defaultdict(list)
    for row in rr:sessions[row['session']].append(row)
    witnesses=json.loads((output/'unordered_witnesses.json').read_text(encoding='utf-8'));ordered=json.loads((source/'session_bound_details.json').read_text(encoding='utf-8'));lo=[];hi=[];countstates=0;endpointchecks=0
    for item in witnesses:
        rows=sessions[item['session']];unknown=[i for i,r in enumerate(rows) if r['ambiguous_boundary']=='True'];unknown_set=set(unknown);y=[0 if i in unknown_set else int(r['source_label']) for i,r in enumerate(rows)];a=[float(r['U_score']) for r in rows];b=[float(r['W_score']) for r in rows];delta=[ra-rb for ra,rb in zip(ranks(a),ranks(b),strict=True)];base=sum(v*d for v,d in zip(y,delta,strict=True));coeff=sorted(delta[i] for i in unknown);p0=sum(y);n=len(y);lower=[];upper=[]
        for k in range(len(unknown)+1):
            p=p0+k;den=2*p*(n-p);lower.append(Fraction(base+sum(coeff[:k]),den));upper.append(Fraction(base+sum(coeff[len(coeff)-k:]),den));countstates+=1
        result=item['unordered'];assert min(lower)==Fraction(result['lower_exact']) and max(upper)==Fraction(result['upper_exact']);lo.append(min(lower));hi.append(max(upper))
        old=next(r for r in ordered if r['session']==item['session']);assert min(lower)<=Fraction(old['paired']['lower_exact'])<=Fraction(old['paired']['upper_exact'])<=max(upper)
        for endpoint in ['lower','upper']:
            labels=list(y)
            for i in result[endpoint+'_positive_uncertain_indices']:assert i in unknown_set;labels[i]=1
            value=independent_metrics(labels,a)[1]-independent_metrics(labels,b)[1];assert abs(value-result[endpoint])<1e-12;endpointchecks+=1
    result=json.loads((output/'result.json').read_text(encoding='utf-8'));assert [str(sum(lo,Fraction())/12),str(sum(hi,Fraction())/12)]==result['unordered_paired_macro_exact']
    record={'passed':True,'sessions':12,'positive_count_states_checked':countstates,'endpoint_witnesses_independently_checked':endpointchecks,'ordered_interval_inside_unordered_interval_all_sessions':True,'source_hashes_checked':True,'new_model_fits':0,'scope':'Arithmetic and finite-set comparison only; not independent scholarly novelty review.'}
    (ROOT/'07_logs/part_74_ablation_checks.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8');print(json.dumps(record,indent=2))
if __name__=='__main__':main()
