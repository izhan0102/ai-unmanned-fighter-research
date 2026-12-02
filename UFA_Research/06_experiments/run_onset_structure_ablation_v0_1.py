"""Measure the specific incremental contribution of temporal label constraints."""
from pathlib import Path
from collections import defaultdict
from fractions import Fraction
import csv,gzip,hashlib,json
import unordered_paired_auc_bounds_v0_1 as method
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'06_experiments/results/onset_structure_ablation_v0_1'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    assert not OUT.exists();fixture=ROOT/'07_logs/part_74_unordered_baseline_checks.json';assert json.loads(fixture.read_text(encoding='utf-8'))['passed']
    source=ROOT/'06_experiments/results/paired_onset_auc_bounds_v0_1';ordered=json.loads((source/'session_bound_details.json').read_text(encoding='utf-8'));bandrecords=json.loads((source/'allowed_bands.json').read_text(encoding='utf-8'));original=json.loads((source/'result.json').read_text(encoding='utf-8'));OUT.mkdir()
    cfg={'protocol_sha256':sha(ROOT/'00_admin/onset_structure_ablation_protocol_v0_1.md'),'method_sha256':sha(Path(method.__file__)),'fixture_sha256':sha(fixture),'input_hashes':{str(p.relative_to(ROOT)):sha(p) for p in [source/'score_inputs.csv.gz',source/'session_bound_details.json',source/'allowed_bands.json',source/'result.json']},'new_model_fits':0}
    (OUT/'config_before_ablation.json').write_text(json.dumps(cfg,indent=2)+'\n',encoding='utf-8')
    with gzip.open(source/'score_inputs.csv.gz','rt',encoding='utf-8',newline='') as f:rows=list(csv.DictReader(f))
    sessions=defaultdict(list)
    for row in rows:sessions[row['session']].append(row)
    table=[];details=[];lowers=[];uppers=[]
    for entry in ordered:
        rr=sessions[entry['session']];uncertain=[i for g in next(r for r in bandrecords if r['session']==entry['session'])['groups'] for i in g['session_local_indices']];unknown=set(uncertain);fixed=[0 if i in unknown else int(r['source_label']) for i,r in enumerate(rr)];sa=[float(r['U_score']) for r in rr];sb=[float(r['W_score']) for r in rr];r=method.bounds(sa,sb,fixed,uncertain)
        ol=Fraction(entry['paired']['lower_exact']);ou=Fraction(entry['paired']['upper_exact']);ul=Fraction(r['lower_exact']);uu=Fraction(r['upper_exact']);assert ul<=ol<=ou<=uu
        lowers.append(ul);uppers.append(uu);details.append({'session':entry['session'],'unordered':r})
        table.append({'session':entry['session'],'ordered_lower':float(ol),'ordered_upper':float(ou),'unordered_paired_lower':float(ul),'unordered_paired_upper':float(uu),'ordered_width':float(ou-ol),'unordered_width':float(uu-ul),'width_reduction_from_temporal_order':float((uu-ul)-(ou-ol)),'ordered_sign':'U higher' if ol>0 else 'W higher' if ou<0 else 'not identified','unordered_sign':'U higher' if ul>0 else 'W higher' if uu<0 else 'not identified'})
    lo=sum(lowers,Fraction())/12;hi=sum(uppers,Fraction())/12;ordered_width=Fraction(original['primary_macro_paired_exact'][1])-Fraction(original['primary_macro_paired_exact'][0]);width=hi-lo
    result={'date':'2026-12-02','sessions':12,'new_model_fits':0,'same_prediction_rows':47111,'same_ambiguous_rows':144,'unordered_paired_macro_interval':[float(lo),float(hi)],'unordered_paired_macro_exact':[str(lo),str(hi)],'ordered_paired_macro_interval':original['primary_macro_paired_interval'],'unordered_macro_width':float(width),'ordered_macro_width':float(ordered_width),'unordered_to_ordered_width_ratio':float(width/ordered_width),'relative_width_reduction_from_temporal_constraint':float(1-ordered_width/width),'macro_sign_identified_without_temporal_order':hi<0 or lo>0,'sessions_where_temporal_order_resolves_otherwise_unidentified_sign':sum(r['ordered_sign']!='not identified' and r['unordered_sign']=='not identified' for r in table),'previous_marginal_to_ordered_ratio':original['independent_width']/original['paired_width'],'warning':'The previous 32.6-fold comparison does not isolate temporal order; this ablation isolates its incremental effect over common-label pairing.','scope':'Adaptive fixed-score mathematical-contract ablation; no independent ground truth, new detector or established novelty.'}
    with (OUT/'session_ablation.csv').open('w',encoding='utf-8',newline='') as f:w=csv.DictWriter(f,fieldnames=list(table[0]));w.writeheader();w.writerows(table)
    (OUT/'unordered_witnesses.json').write_text(json.dumps(details,indent=2)+'\n',encoding='utf-8');(OUT/'result.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8');print(json.dumps(result,indent=2))
if __name__=='__main__':main()
