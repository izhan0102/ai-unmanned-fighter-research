"""Check all saved decision views directly from source endpoints."""
from pathlib import Path
from fractions import Fraction
import hashlib,json
ROOT=Path(__file__).resolve().parents[1]
def read(p):return json.loads((ROOT/p).read_text(encoding='utf-8'))
def main():
    base='06_experiments/results/decision_usefulness_v0_1/'
    records=read(base+'records.json');assert len(records)==125
    cfg=read(base+'config_before_replay.json')
    assert all(hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==h for p,h in cfg['input_hashes'].items())
    auc=read('06_experiments/results/paired_onset_auc_bounds_v0_1/session_bound_details.json');ap=read('06_experiments/results/paired_onset_ap_v0_1/details.json');un=read('06_experiments/results/onset_structure_ablation_v0_1/unordered_witnesses.json')
    raw={};states={}
    for r in records:
        lows=[];highs=[]
        for s in r['included_sessions']:
            if r['metric']=='AUC':
                d=next(x for x in auc if x['session']==s)
                if r['method']=='marginal_outer':
                    lo=Fraction(d['marginal_U']['lower_exact'])-Fraction(d['marginal_W']['upper_exact']);hi=Fraction(d['marginal_U']['upper_exact'])-Fraction(d['marginal_W']['lower_exact'])
                else:
                    z=d['paired'] if r['method']=='ordered_paired' else next(x['unordered'] for x in un if x['session']==s)
                    lo=Fraction(z['lower_exact']);hi=Fraction(z['upper_exact'])
            else:
                d=next(x['bounds'] for x in ap if x['session']==s)
                if r['method']=='marginal_outer':lo=Fraction(d['a']['lower_exact'])-Fraction(d['b']['upper_exact']);hi=Fraction(d['a']['upper_exact'])-Fraction(d['b']['lower_exact'])
                else:lo=Fraction(d['difference']['lower_exact']);hi=Fraction(d['difference']['upper_exact'])
            lows.append(lo);highs.append(hi)
        lo=sum(lows)/len(lows);hi=sum(highs)/len(highs)
        assert lo==Fraction(r['lower_exact']) and hi==Fraction(r['upper_exact'])
        if r['view']=='session':assert r['included_sessions']==[r['unit']]
        if r['view']=='deletion':assert len(lows)==11 and r['unit'] not in r['included_sessions']
        if r['view']=='macro':assert len(lows)==12
        f=Fraction(r['strict_margin_frontier_exact']);status='U' if lo>0 else 'W' if hi<0 else 'tie' if lo==hi==0 else 'unidentified'
        assert status==r['zero_margin_status']
        assert f==max(Fraction(),lo,-hi)
        if f>0:
            assert lo>f/2 or -hi>f/2
            assert not (lo>f or -hi>f) # strict decision fails at its frontier.
        key=r['metric'],r['view'],r['unit'],r['method'];assert key not in raw;raw[key]=(lo,hi);states[key]=status
    comparisons=read(base+'comparisons.json');assert len(comparisons)==75
    for c in comparisons:
        key=c['metric'],c['view'],c['unit'];bl,bh=raw[key+(c['broad'],)];tl,th=raw[key+(c['tight'],)]
        assert bl<=tl<=th<=bh
        bf=max(Fraction(),bl,-bh);tf=max(Fraction(),tl,-th)
        assert c['added_margin_interval_exact']==([str(bf),str(tf)] if tf>bf else None)
        assert c['new_zero_margin_decision']==((tl>0 or th<0) and not(bl>0 or bh<0))
    out={'passed':True,'exact_aggregate_records':len(records),'nested_interval_comparisons':len(comparisons),'frontier_strictness_checks':True,'source_hashes_verified':True,'scope':'Separate aggregation and decision implementation in the same automated process; original solver checks reused, not repeated.'}
    (ROOT/'07_logs/part_83_usefulness_checks.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8');print(json.dumps(out))
if __name__=='__main__':main()
