"""Check compilation claims, source pointers, populations and exact sign limits."""
from pathlib import Path
from fractions import Fraction
import csv,hashlib,json,math,re
ROOT=Path(__file__).resolve().parents[1];O=ROOT/'09_compilation/v0_1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def close(a,b):assert math.isclose(a,b,rel_tol=1e-12,abs_tol=1e-12),(a,b)

def main():
    index=read(O/'artifact_index.json');generation=read(O/'generation_record.json')
    for artifact in index['artifacts']:
        p=ROOT/artifact['path'];assert p.stat().st_size==artifact['bytes'] and sha(p)==artifact['sha256'],artifact['path']
    assert sha(ROOT/'00_admin/build_compilation_evidence_v0_1.py')==generation['script_sha256']
    facts=read(O/'numerical_facts.json');ids={r['fact_id'] for r in facts};assert len(ids)==len(facts)==31
    for fact in facts:
        source=read(ROOT/fact['source_path'])
        if fact['operation']=='pointer_times_scale':
            value=source
            for key in fact['json_pointer'].strip('/').split('/'):value=value[int(key)] if isinstance(value,list) else value[key]
        else:
            values=[r['mean_ap_U_minus_W'] for r in source if r['defined']]
            assert fact['operation'] in {'min_defined_then_times_scale','max_defined_then_times_scale'}
            value=min(values) if fact['operation'].startswith('min_') else max(values)
        close(fact['value'],value*fact['scale'])
    claims=read(O/'claim_evidence.json')['claims'];assert len({r['claim_id'] for r in claims})==len(claims)==12
    known={r['path'] for r in index['artifacts']}
    for claim in claims:
        assert claim['evidence'] and claim['necessary_limits'] and set(claim['evidence'])<=known
        assert set(claim['fact_ids'])<=ids
    assert set.union(*(set(c['fact_ids']) for c in claims))==ids
    with (O/'claim_evidence.csv').open(encoding='utf-8') as f:
        csvclaims=list(csv.DictReader(f))
    assert [r['claim_id'] for r in csvclaims]==[r['claim_id'] for r in claims]
    for structured,flat in zip(claims,csvclaims,strict=True):
        assert flat['proposed_statement']==structured['proposed_statement'] and flat['necessary_limits']==structured['necessary_limits']
        assert flat['evidence'].split(';')==structured['evidence']
    sources=generation['source_json_paths'];alfa=read(ROOT/sources['control']);ap=read(ROOT/sources['ap']);auc=read(ROOT/sources['auc'])
    assert alfa['evaluation_rows']==46967 and ap['rows']==47111 and auc['uncertain_rows']==144
    assert alfa['evaluation_rows']+auc['uncertain_rows']==ap['rows']
    assert ap['sessions']==auc['sessions']==12 and ap['model_fits']==0
    exact_ap=[Fraction(v) for v in ap['paired_macro_exact']];exact_auc=[Fraction(v) for v in auc['primary_macro_paired_exact']]
    assert 0<exact_ap[0]<=exact_ap[1] and exact_auc[0]<=exact_auc[1]<0
    for exact,stored in zip(exact_ap,ap['paired_macro_interval'],strict=True):close(float(exact),stored)
    for exact,stored in zip(exact_auc,auc['primary_macro_paired_interval'],strict=True):close(float(exact),stored)
    removed=next(r for r in read(ROOT/sources['ap_delete'])['records'] if r['removed_session']=='2018-07-30-16')
    assert removed['macro_lower']<=removed['macro_upper']<0
    temporal=read(ROOT/sources['ablation']);close(1-temporal['ordered_macro_width']/temporal['unordered_macro_width'],temporal['relative_width_reduction_from_temporal_constraint'])
    assert temporal['sessions_where_temporal_order_resolves_otherwise_unidentified_sign']==0
    quality=read(ROOT/sources['quality']);features=read(ROOT/sources['feature_records'])['records'];cohort=read(ROOT/sources['cohort'])
    assert len(cohort)==113 and len(features)==107 and sum(not r['eligible'] for r in quality)==6
    labelled=[r for r in features if r['label_state']=='labelled'];unknown=[r for r in features if r['label_state']=='unannotated']
    assert len(labelled)==64 and sum(r['label']==0 for r in labelled)==43 and sum(r['label']==1 for r in labelled)==21 and len(unknown)==43
    counts=list(csv.DictReader((O/'external_admission_counts.csv').open(encoding='utf-8')))
    assert sum(int(r['selected']) for r in counts)==113 and sum(int(r['admitted']) for r in counts)==107 and sum(int(r['excluded']) for r in counts)==6
    external=read(ROOT/sources['external']);d=read(ROOT/sources['external_deletions'])
    assert external['new_real_fits']==9 and external['primary_endpoint']<0 and all(r['ap_U_minus_W']<0 for r in external['fold_differences'])
    assert len(d)==49 and all(r['defined'] and r['mean_ap_U_minus_W']<0 for r in d)
    selected_groups={r['group'] for r in cohort if r['label_state']=='labelled'};admitted_groups={r['group'] for r in labelled}
    assert len(selected_groups)==49 and len(admitted_groups)==46 and len(selected_groups-admitted_groups)==3
    assert external['fold_differences'][1]['auc_U_minus_W']>0 and external['fold_differences'][2]['auc_U_minus_W']==0
    timing=read(ROOT/sources['timing_decision']);novelty=read(ROOT/sources['novelty'])
    assert not timing['physical_coverage_calibrated'] and not novelty['established_novelty']
    refs=list(csv.DictReader((O/'reference_map.csv').open(encoding='utf-8')))
    assert len(refs)==10 and {'P52','S42'}<={r['source_id'] for r in refs if 'unreviewed' in r['review_scope_for_compilation']}
    assert 'same work as P38' in next(r for r in refs if r['source_id']=='P38R')['review_scope_for_compilation']
    assert 'Selected HTML' in next(r for r in refs if r['source_id']=='P43')['review_scope_for_compilation']
    outline=(O/'paper_outline.md').read_text(encoding='utf-8')
    for c in claims:assert c['outline_section'] in outline,c['claim_id']
    readiness=read(O/'readiness.json');assert not readiness['submission_ready'] and not readiness['novelty_established'] and not readiness['manuscript_written'] and readiness['new_fits_for_compilation']==0
    # Check local Markdown links in the new compilation prose, excluding URL links.
    checked_links=0
    for p in [O/'paper_outline.md',O/'README.md',ROOT/'03_notes/part_88_compilation_evidence.md']:
        for target in re.findall(r'\]\(([^)]+)\)',p.read_text(encoding='utf-8')):
            if '://' not in target:
                assert (p.parent/target.split('#')[0]).is_file(),(str(p),target);checked_links+=1
    report={'date':'2026-12-04','all_passed':True,'claims_checked':len(claims),'source_backed_facts_checked':len(facts),'artifact_hashes_checked':len(index['artifacts']),'local_markdown_links_checked':checked_links,'ALFA_populations_distinguished':True,'cross_dataset_effect_pooling_not_performed':True,'reference_scope_and_two_access_gaps_preserved':True,'external_negative_and_metric_disagreement_preserved':True,'new_model_fits':0,'limitation':'Document consistency and source arithmetic checks; reuses earlier experiment validation, does not establish novelty, physical labels or independent personnel replication.'}
    (ROOT/'07_logs/part_88_compilation_checks.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(report,indent=2))

if __name__=='__main__':main()
