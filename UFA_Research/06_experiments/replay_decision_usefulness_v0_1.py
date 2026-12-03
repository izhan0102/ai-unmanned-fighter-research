"""Exact decision frontiers from saved bounds, with no model/data changes."""
from pathlib import Path
from fractions import Fraction
from datetime import datetime,timezone
import hashlib,json
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'06_experiments/results/decision_usefulness_v0_1'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def interval(r):return Fraction(r['lower_exact']),Fraction(r['upper_exact'])
def outer(a,b):return Fraction(a['lower_exact'])-Fraction(b['upper_exact']),Fraction(a['upper_exact'])-Fraction(b['lower_exact'])
def main():
    assert not OUT.exists();OUT.mkdir()
    paths=['06_experiments/results/paired_onset_auc_bounds_v0_1/session_bound_details.json','06_experiments/results/paired_onset_ap_v0_1/details.json','06_experiments/results/onset_structure_ablation_v0_1/unordered_witnesses.json','00_admin/decision_usefulness_protocol_v0_1.md']
    cfg={'recorded_utc':datetime.now(timezone.utc).isoformat(),'input_hashes':{p:sha(ROOT/p) for p in paths},'script_sha256':sha(Path(__file__)),'new_model_fits':0,'outcomes_previously_inspected':True}
    (OUT/'config_before_replay.json').write_text(json.dumps(cfg,indent=2)+'\n',encoding='utf-8')
    auc,ap,unordered=[json.loads((ROOT/p).read_text(encoding='utf-8')) for p in paths[:3]]
    per={};sessions=[r['session'] for r in auc]
    for r in auc:per['AUC',r['session']]={'marginal_outer':outer(r['marginal_U'],r['marginal_W']),'unordered_paired':interval(next(u['unordered'] for u in unordered if u['session']==r['session'])),'ordered_paired':interval(r['paired'])}
    for r in ap:per['AP',r['session']]={'marginal_outer':outer(r['bounds']['a'],r['bounds']['b']),'ordered_paired':interval(r['bounds']['difference'])}
    views=[('session',s,[s]) for s in sessions]+[('macro','all',sessions)]+[('deletion',s,[t for t in sessions if t!=s]) for s in sessions]
    records=[];comparisons=[]
    for metric in ('AUC','AP'):
        for kind,name,included in views:
            aggregates={m:tuple(sum((per[metric,s][m][edge] for s in included),Fraction())/len(included) for edge in (0,1)) for m in per[metric,sessions[0]]}
            for method,(lo,hi) in aggregates.items():
                assert lo<=hi
                winner='U' if lo>0 else 'W' if hi<0 else 'tie' if lo==hi==0 else 'unidentified'
                frontier=lo if winner=='U' else -hi if winner=='W' else Fraction()
                records.append({'metric':metric,'view':kind,'unit':name,'included_sessions':included,'method':method,'lower_exact':str(lo),'upper_exact':str(hi),'lower':float(lo),'upper':float(hi),'zero_margin_status':winner,'strict_margin_frontier_exact':str(frontier),'strict_margin_frontier_pp':100*float(frontier),'frontier_endpoint_excluded':True})
            pairs=[('marginal_outer','ordered_paired')]+([('unordered_paired','ordered_paired')] if metric=='AUC' else [])
            for broad,tight in pairs:
                bl,bh=aggregates[broad];tl,th=aggregates[tight];assert bl<=tl<=th<=bh
                b=next(r for r in records if r['metric']==metric and r['view']==kind and r['unit']==name and r['method']==broad)
                t=next(r for r in records if r['metric']==metric and r['view']==kind and r['unit']==name and r['method']==tight)
                if b['zero_margin_status'] in ('U','W'):assert b['zero_margin_status']==t['zero_margin_status']
                bf=Fraction(b['strict_margin_frontier_exact']);tf=Fraction(t['strict_margin_frontier_exact']);assert tf>=bf
                comparisons.append({'metric':metric,'view':kind,'unit':name,'broad':broad,'tight':tight,'new_zero_margin_decision':t['zero_margin_status'] in ('U','W') and b['zero_margin_status'] not in ('U','W'),'added_margin_interval_exact':[str(bf),str(tf)] if tf>bf else None,'added_margin_lower_included':True,'added_margin_upper_excluded':True,'winner':t['zero_margin_status']})
    summaries=[]
    for metric in ('AUC','AP'):
        for method in per[metric,sessions[0]]:
            rr=[r for r in records if r['metric']==metric and r['method']==method and r['view']=='session']
            summaries.append({'metric':metric,'method':method,'sessions':len(rr),'U':sum(r['zero_margin_status']=='U' for r in rr),'W':sum(r['zero_margin_status']=='W' for r in rr),'tie':sum(r['zero_margin_status']=='tie' for r in rr),'unidentified':sum(r['zero_margin_status']=='unidentified' for r in rr)})
    result={'date':'2026-12-03','records':len(records),'dependent_views_per_metric':25,'session_summary':summaries,'new_session_sign_decisions':[{'metric':m,'broad':b,'count':sum(r['new_zero_margin_decision'] for r in comparisons if r['metric']==m and r['view']=='session' and r['broad']==b)} for m,b in [('AUC','marginal_outer'),('AUC','unordered_paired'),('AP','marginal_outer')]],'macro_frontiers':[r for r in records if r['view']=='macro'],'operational_value_established':False,'scope':'Exact mathematical decision frontiers under the existing hypothetical label contract; no selected operational margin or deployment recommendation.'}
    for name,value in [('records.json',records),('comparisons.json',comparisons),('result.json',result)]: (OUT/name).write_text(json.dumps(value,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'session_summary':summaries,'new_session_sign_decisions':result['new_session_sign_decisions'],'macro_frontiers':[{k:r[k] for k in ('metric','method','zero_margin_status','strict_margin_frontier_pp')} for r in result['macro_frontiers']]},indent=2))
if __name__=='__main__':main()
