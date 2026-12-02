"""Apply exact AP enumeration to frozen scores; no model fits."""
from pathlib import Path
from collections import defaultdict
from fractions import Fraction
from time import perf_counter
import csv,gzip,hashlib,json,sys
import paired_onset_ap_bounds_v0_1 as method
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'00_admin'))
from check_paired_onset_ap_v0_1 import labels_for
OUT=ROOT/'06_experiments/results/paired_onset_ap_v0_1'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    assert not OUT.exists()
    fixture=ROOT/'07_logs/part_77_ap_fixture_checks.json';assert json.loads(fixture.read_text())['passed']
    source=ROOT/'06_experiments/results/paired_onset_auc_bounds_v0_1'
    paths=[source/'score_inputs.csv.gz',source/'allowed_bands.json',ROOT/'00_admin/paired_onset_ap_protocol_v0_1.md',Path(method.__file__),fixture]
    OUT.mkdir();(OUT/'config_before_results.json').write_text(json.dumps({'input_hashes':{str(p.relative_to(ROOT)):sha(p) for p in paths},'model_fits':0,'cap_per_session':1000000},indent=2)+'\n',encoding='utf-8')
    with gzip.open(paths[0],'rt',encoding='utf-8',newline='') as f:rows=list(csv.DictReader(f))
    sessions=defaultdict(list)
    for r in rows:sessions[r['session']].append(r)
    details=[];table=[];start=perf_counter()
    for entry in json.loads(paths[1].read_text(encoding='utf-8')):
        rr=sessions[entry['session']];groups=[g['session_local_indices'] for g in entry['groups']];unknown={i for g in groups for i in g};fixed=[0 if i in unknown else int(r['source_label']) for i,r in enumerate(rr)]
        a=[float(r['U_score']) for r in rr];b=[float(r['W_score']) for r in rr]
        t=perf_counter();out=method.bounds(a,b,fixed,groups);out['seconds']=perf_counter()-t;out['session']=entry['session'];details.append(out)
        paired=out['bounds']['difference'];aa=out['bounds']['a'];bb=out['bounds']['b']
        outerlo=Fraction(aa['lower_exact'])-Fraction(bb['upper_exact']);outerhi=Fraction(aa['upper_exact'])-Fraction(bb['lower_exact'])
        assert outerlo<=Fraction(paired['lower_exact'])<=Fraction(paired['upper_exact'])<=outerhi
        table.append({'session':entry['session'],'paired_lower':paired['lower'],'paired_upper':paired['upper'],'marginal_outer_lower':float(outerlo),'marginal_outer_upper':float(outerhi),'assignments':out['assignments'],'seconds':out['seconds']})
    lo=sum((Fraction(d['bounds']['difference']['lower_exact']) for d in details),Fraction())/len(details);hi=sum((Fraction(d['bounds']['difference']['upper_exact']) for d in details),Fraction())/len(details)
    outerlo=sum((Fraction(d['bounds']['a']['lower_exact'])-Fraction(d['bounds']['b']['upper_exact']) for d in details),Fraction())/len(details);outerhi=sum((Fraction(d['bounds']['a']['upper_exact'])-Fraction(d['bounds']['b']['lower_exact']) for d in details),Fraction())/len(details)
    result={'sessions':len(details),'rows':len(rows),'model_fits':0,'total_assignments':sum(d['assignments'] for d in details),'seconds':perf_counter()-start,'paired_macro_interval':[float(lo),float(hi)],'paired_macro_exact':[str(lo),str(hi)],'marginal_macro_outer_interval':[float(outerlo),float(outerhi)],'width_ratio':float((outerhi-outerlo)/(hi-lo)) if hi!=lo else None,'scope':'Adaptive same-corpus deterministic sensitivity contract. No calibrated truth coverage or novelty established.'}
    (OUT/'details.json').write_text(json.dumps(details,indent=2)+'\n',encoding='utf-8');(OUT/'result.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    with (OUT/'sessions.csv').open('w',encoding='utf-8',newline='') as f:w=csv.DictWriter(f,fieldnames=list(table[0]));w.writeheader();w.writerows(table)
    print(json.dumps(result,indent=2))
if __name__=='__main__':main()
