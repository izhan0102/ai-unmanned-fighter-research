"""Independent actual-session exhaustive optimisation and endpoint checks."""
from pathlib import Path
from fractions import Fraction
from collections import defaultdict
import csv,gzip,hashlib,itertools,json,math
from check_alfa_paired_ridge_policy_v0_1 import independent_metrics
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'06_experiments/results/paired_onset_auc_bounds_v0_1'
def separate_ranks(scores):
    ordered=sorted(zip(scores,range(len(scores))));ranks=[0]*len(scores);used=0
    for value,items in itertools.groupby(ordered,key=lambda z:z[0]):
        block=list(items);size=len(block);doubled_average=2*used+size+1
        for _,i in block:ranks[i]=doubled_average
        used+=size
    return ranks
def labels_for(fixed,bands,counts):
    y=list(fixed)
    for band,count in zip(bands,counts,strict=True):
        for j,index in enumerate(band):y[index]=int(j>=len(band)-count)
    return y
def main():
    cfg=json.loads((OUT/'config_before_predictions.json').read_text(encoding='utf-8'))
    for name,path in [('protocol_sha256','00_admin/paired_onset_auc_protocol_v0_1.md'),('solver_sha256','06_experiments/paired_onset_auc_bounds_v0_1.py'),('runner_sha256','06_experiments/run_paired_onset_auc_bounds_v0_1.py')]:assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==cfg[name]
    for path,h in cfg['models'].items():assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==h
    with gzip.open(OUT/'score_inputs.csv.gz','rt',encoding='utf-8',newline='') as stream:rows=list(csv.DictReader(stream))
    assert len(rows)==47111 and sum(r['ambiguous_boundary']=='True' for r in rows)==144 and len({(r['flight'],r['timestamp_ns']) for r in rows})==47111
    by_session=defaultdict(list)
    for row in rows:by_session[row['session']].append(row)
    details=json.loads((OUT/'session_bound_details.json').read_text(encoding='utf-8'));bands=json.loads((OUT/'allowed_bands.json').read_text(encoding='utf-8'));assert len(details)==len(bands)==12
    exhaustive_assignments=0;witness_checks=0;los=[];his=[]
    for detail in details:
        rr=by_session[detail['session']];sourcey=[int(r['source_label']) for r in rr];sa=[float(r['U_score']) for r in rr];sb=[float(r['W_score']) for r in rr];assert all(math.isfinite(v) for v in sa+sb)
        grouprecords=next(r for r in bands if r['session']==detail['session'])['groups'];groups=[r['session_local_indices'] for r in grouprecords];uncertain={i for g in groups for i in g};assert len(uncertain)==sum(map(len,groups))
        assert uncertain=={i for i,r in enumerate(rr) if r['ambiguous_boundary']=='True'}
        for g in grouprecords:
            assert all(rr[i]['flight']==g['flight'] for i in g['session_local_indices'])
            assert [int(rr[i]['cache_index']) for i in g['session_local_indices']]==g['cache_indices'] and [int(rr[i]['timestamp_ns']) for i in g['session_local_indices']]==g['timestamps_ns'] and g['timestamps_ns']==sorted(g['timestamps_ns'])
            assert [sourcey[i] for i in g['session_local_indices']]==sorted(sourcey[i] for i in g['session_local_indices'])
        fixed=[0 if i in uncertain else v for i,v in enumerate(sourcey)];ra=separate_ranks(sa);rb=separate_ranks(sb);p0=sum(fixed);n=len(rr)
        bases=[sum(y*r for y,r in zip(fixed,rank)) for rank in [ra,rb]];options=[]
        for group in groups:
            options.append([(k,sum(ra[i] for i in group[len(group)-k:]),sum(rb[i] for i in group[len(group)-k:])) for k in range(len(group)+1)])
        lower=[None]*3;upper=[None]*3
        for selection in itertools.product(*options):
            p=p0+sum(v[0] for v in selection);den=2*p*(n-p);va=Fraction(bases[0]+sum(v[1] for v in selection)-p*(p+1),den);vb=Fraction(bases[1]+sum(v[2] for v in selection)-p*(p+1),den);vals=[va-vb,va,vb]
            for j,value in enumerate(vals):lower[j]=value if lower[j] is None else min(lower[j],value);upper[j]=value if upper[j] is None else max(upper[j],value)
            exhaustive_assignments+=1
        for j,name in enumerate(['paired','marginal_U','marginal_W']):
            result=detail[name];assert lower[j]==Fraction(result['lower_exact']) and upper[j]==Fraction(result['upper_exact'])
            for endpoint in ['lower','upper']:
                y=labels_for(fixed,groups,result[endpoint+'_suffix_counts']);auc_a=independent_metrics(y,sa)[1];auc_b=independent_metrics(y,sb)[1];value=auc_a-auc_b if j==0 else auc_a if j==1 else auc_b
                assert abs(value-float(result[endpoint]))<1e-12;witness_checks+=1
        assert lower[1]-upper[2]<=lower[0]<=upper[0]<=upper[1]-lower[2]
        reference=independent_metrics(sourcey,sa)[1]-independent_metrics(sourcey,sb)[1];assert abs(reference-detail['reference_difference'])<1e-12 and float(lower[0])-1e-12<=reference<=float(upper[0])+1e-12
        los.append(lower[0]);his.append(upper[0])
    result=json.loads((OUT/'result.json').read_text(encoding='utf-8'));assert [str(sum(los,Fraction())/12),str(sum(his,Fraction())/12)]==result['primary_macro_paired_exact']
    report={'passed':True,'actual_sessions_exhaustively_checked':12,'actual_label_assignments_enumerated':exhaustive_assignments,'three_bound_modes_checked_per_session':True,'independent_endpoint_auc_checks':witness_checks,'reference_labels_feasible':True,'shared_label_marginal_containment_checked':True,'all_frozen_model_hashes_unchanged':True,'prediction_rows':47111,'uncertain_rows':144,'scope':'Exact optimisation/endpoint verification under the declared hypothetical contract; not physical truth, novelty or external personnel validation.'}
    (ROOT/'07_logs/part_72_real_exact_bound_checks.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
