"""Calculate existing-arm class-mass changes only; no fitting or predictions."""
from pathlib import Path
from fractions import Fraction
import csv,hashlib,json
ROOT=Path(__file__).resolve().parents[1]
def main():
    source=ROOT/'06_experiments/results/alfa_paired_ridge_policy_v0_1/fit_log.json';logs=json.loads(source.read_text(encoding='utf-8'));rows=[]
    for key in sorted({r['heldout_session'] for r in logs}):
        q=next(r for r in logs if r['heldout_session']==key and r['arm']=='quarantine');u=next(r for r in logs if r['heldout_session']==key and r['arm']=='include_assumed_zero')
        n=q['training_rows'];p=q['training_positive_rows'];z=n-p;m=u['training_unknown_rows']
        assert m==2054 and u['training_rows']==n+m and u['training_positive_rows']==p and z>0
        w0=Fraction(z+m,z);weighted_total=z*w0+p;assert weighted_total==n+m and Fraction(p,weighted_total)==Fraction(p,u['training_rows'])
        rows.append({'heldout_session':key,'quarantine_training_rows':n,'source_positive_training_rows':p,'source_zero_training_rows':z,'added_unknown_assumed_zero_rows':m,'quarantine_positive_fraction':p/n,'include_positive_fraction':p/(n+m),'positive_fraction_change_percentage_points':100*(p/(n+m)-p/n),'negative_weight_for_class_mass_control':float(w0),'exact_negative_weight_fraction':str(w0),'weighted_control_total_mass':str(weighted_total)})
    out=ROOT/'06_experiments/results/alfa_class_mass_confound_v0_1';assert not out.exists();out.mkdir(parents=True)
    with (out/'per_session_calculations.csv').open('w',encoding='utf-8',newline='') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    result={'date':'2026-12-02','source':str(source.relative_to(ROOT)),'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'calculation_script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'session_comparisons':len(rows),'new_model_fits':0,'quarantine_positive_fraction_range':[min(r['quarantine_positive_fraction'] for r in rows),max(r['quarantine_positive_fraction'] for r in rows)],'include_positive_fraction_range':[min(r['include_positive_fraction'] for r in rows),max(r['include_positive_fraction'] for r in rows)],'positive_fraction_change_percentage_point_range':[min(r['positive_fraction_change_percentage_points'] for r in rows),max(r['positive_fraction_change_percentage_points'] for r in rows)],'exact_class_mass_matching_identities_passed':True,'interpretation':'The existing comparison changes class mass as well as the source feature distribution and fitted preprocessing. It does not isolate a semantic or physically verified label benefit. The weighted control is a proposed diagnostic, not an executed fit or new learning method.'}
    (out/'result.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8');print(json.dumps(result,indent=2))
if __name__=='__main__':main()
