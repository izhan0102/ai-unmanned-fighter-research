"""Replay the existing fixed synthetic schedule, keeping all capability results."""
from pathlib import Path
from fractions import Fraction
import csv,json,random,statistics,hashlib
import paired_onset_auc_bounds_v0_1 as ordered
import unordered_paired_auc_bounds_v0_1 as unordered
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'06_experiments/results/onset_ablation_capability_v0_1'
def main():
    assert not OUT.exists();OUT.mkdir();rng=random.Random(20261202);rows=[];first=None
    for case in range(120):
        sizes=[rng.randint(1,3) for _ in range(1+case%4)];n=2+sum(sizes);groups=[];index=2
        for size in sizes:groups.append(list(range(index,index+size)));index+=size
        fixed=[1,0]+[0]*(n-2);sa=[rng.randrange(7) for _ in range(n)];sb=[rng.randrange(7) for _ in range(n)]
        a=ordered.bounds(sa,sb,fixed,groups);b=unordered.bounds(sa,sb,fixed,[i for g in groups for i in g]);al,au=Fraction(a['lower_exact']),Fraction(a['upper_exact']);bl,bu=Fraction(b['lower_exact']),Fraction(b['upper_exact']);assert bl<=al<=au<=bu
        signa=1 if al>0 else -1 if au<0 else 0;signb=1 if bl>0 else -1 if bu<0 else 0;gain=signa!=0 and signb==0
        reduction=float(1-(au-al)/(bu-bl)) if bu>bl else 0.
        rows.append({'case':case,'band_sizes':'|'.join(map(str,sizes)),'ordered_lower':float(al),'ordered_upper':float(au),'unordered_lower':float(bl),'unordered_upper':float(bu),'relative_width_reduction':reduction,'additional_sign_identification':gain})
        if gain and first is None:first={'case':case,'scores_a':sa,'scores_b':sb,'fixed_labels':fixed,'bands':groups,'ordered':a,'unordered':b,'selection':'First qualifying example in the previously fixed 120-case development schedule; not a new test or aircraft observation.'}
    with (OUT/'all_cases.csv').open('w',encoding='utf-8',newline='') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    if first:(OUT/'first_sign_identification_example.json').write_text(json.dumps(first,indent=2)+'\n',encoding='utf-8')
    result={'date':'2026-12-02','cases':120,'same_existing_seed_schedule':True,'new_test_set':False,'model_fits':0,'cases_with_strictly_narrower_ordered_interval':sum(r['relative_width_reduction']>1e-12 for r in rows),'cases_with_additional_sign_identification':sum(r['additional_sign_identification'] for r in rows),'median_relative_width_reduction':statistics.median(r['relative_width_reduction'] for r in rows),'maximum_relative_width_reduction':max(r['relative_width_reduction'] for r in rows),'scope_sha256':hashlib.sha256((ROOT/'00_admin/onset_ablation_capability_scope_v0_1.md').read_bytes()).hexdigest(),'interpretation':'Constructed mathematical capability only. It does not replace the small incremental gain observed on ALFA, establish physical validity, or prove novelty.'}
    (OUT/'result.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8');print(json.dumps(result,indent=2))
if __name__=='__main__':main()
