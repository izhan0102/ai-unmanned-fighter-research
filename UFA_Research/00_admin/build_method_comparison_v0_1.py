"""Render and verify the task 3 comparison from a single structured source."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib,json,re
ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'04_data/method_comparison_v0_1/comparison.json'
OUT=ROOT/'03_notes/part_81_method_comparison.md'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def cell(value):return ('Unknown: primary methods unread' if value is None else str(value)).replace('|','\\|').replace('\n',' ')
def main():
    data=json.loads(DATA.read_text(encoding='utf-8'));rows=data['methods'];ids=[v['id'] for v in rows]
    assert len(ids)==len(set(ids))==13
    inventory=json.loads((ROOT/data['reading_inventory']).read_text(encoding='utf-8'))
    sources={r['source_id']:r for r in inventory['records']}
    primary=[r for r in rows if r['status']=='primary_full_text_reviewed']
    own=[r for r in rows if r['status']=='project_calculation_checked']
    gaps=[r for r in rows if r['status']=='primary_unreviewed_access_gap']
    assert (len(primary),len(own),len(gaps))==(6,5,2)
    for row in rows:
        assert all((ROOT/p).is_file() for p in row['evidence_paths']),row['id']
        if row in primary:
            source=sources[row['source_id']];p=ROOT.parent/source['pdf_local_only']
            assert p.stat().st_size==source['bytes'] and sha(p)==source['sha256']
            assert source['text_pages_read']==list(range(1,source['pages']+1))
        if row in gaps:
            assert all(row[k] is None for k in ('target','inputs_assumptions','calculation','guarantee','cost'))
    # Check numeric statements against frozen records without re-running experiments.
    ablation=json.loads((ROOT/'06_experiments/results/onset_structure_ablation_v0_1/result.json').read_text())
    auc=json.loads((ROOT/'06_experiments/results/paired_onset_auc_bounds_v0_1/result.json').read_text())
    ap=json.loads((ROOT/'06_experiments/results/paired_onset_ap_v0_1/result.json').read_text())
    assert round(100*ablation['relative_width_reduction_from_temporal_constraint'],4)==0.6484
    assert auc['sessions_where_two_global_corners_miss_a_bound']==6 and auc['sessions']==12
    assert ap['total_assignments']==18460
    apcode=(ROOT/'06_experiments/paired_onset_ap_bounds_v0_1.py').read_text()
    assert 'cap=1_000_000' in apcode
    intro='''# Method comparison for uncertain fault onset evaluation

3 December 2026. Task 3 compares the six reviewed primary works with five project calculations. Two unread close leads remain explicitly unknown. I organize the methods by target, assumptions, computation, guarantee, cost and limitations. This table is a synthesis of the existing full-text review and local code; no new model or empirical experiment is introduced.

The targets differ across methods. A fair quantitative comparison must align the score vectors, rows, metric, feasible label set and information available to each method. Statistical coverage additionally needs a compatible sampling design. Reading a theorem or reproducing a finite metric does not establish its assumptions for UAV data.

For finite feasible label sets, a range reports its minimum and maximum. Intermediate values need not all be attainable. An outer enclosure can also have unattainable endpoints, so it must be distinguished from a sharp range.

The published-source entries describe reviewed papers and one technical note. Project rows describe checked implementations. Access-gap rows make no claim about capabilities absent from the unread works. [Task 2](part_80_closest_methods_full_text_review.md) and the [reading inventory](../04_data/closest_methods_review_v0_1/reading_inventory.json) retain version and coverage details.

## Targets and assumptions

'''
    def table(headers,keys):
        lines=['| '+' | '.join(headers)+' |','| '+' | '.join('---' for _ in headers)+' |']
        for row in rows:
            lines.append('| '+' | '.join(cell(row[k]) for k in keys)+' |')
        return '\n'.join(lines)+'\n'
    sections=[intro,table(['Method','Target','Inputs and assumptions'],['name','target','inputs_assumptions']),
        '\n## Calculations and guarantees\n\n',table(['Method','Calculation','What is established'],['name','calculation','guarantee']),
        '\n## Computational cost and limitations\n\n',table(['Method','Cost description','Limitations'],['name','cost','limits']),
        '\n## Role in a fair comparison\n\n',table(['Method','Comparison role','Basis for cost statement'],['name','comparison_role','cost_basis']),
        '''
## How to interpret the cost statements

For project calculations, N is the number of evaluation rows, B the number of ambiguous rows, G the number of bands, b_g the size of band g, and B_previous the total ambiguous rows in earlier bands. S denotes the AP enumeration size. R in the Carterette row is its number of retrieval systems; it renames that paper's S to avoid conflating two different quantities. Adams and Marlin use L instances and M event timestamps.

The project AUC dynamic program has polynomially many count states for the specified disjoint suffix choices. The transition formula counts arithmetic operations, with extra cost for suffix preparation, arbitrary-precision integers and copied witness tuples. The AP implementation enumerates an exponential number of band combinations. Its potential construction, integer denominator size and exact comparisons also consume resources. A small recorded AP runtime does not establish general scalability.

Li's fixed-total sorting subroutine must be distinguished from the main paper's broader search over oracle rankings. I do not assign that sorting subroutine the broader search's factorial cost. The Adams inference complexity must similarly be distinguished from the total cost of training through repeated likelihood evaluations. None of the costs in this table constitutes a matched hardware and workload benchmark.

## What the comparison establishes

Common-label AUC rank contrasts and the basic quadratic expression for paired AP have explicit precedents. Our restricted label geometry and exact implementation remain specific features to assess. Feature differences alone do not establish novelty or practical usefulness. The table supplies evidence for the planned task 4 decision without declaring that decision complete.

The separate marginal AUC and AP ranges already use the ordered onset constraint for each model. Tightening them through a paired calculation isolates common-label coupling. The unordered-to-ordered paired AUC ablation isolates temporal ordering. These comparisons answer different questions and must retain their correct attribution. For AP, the incremental contribution from temporal ordering has not been measured.

The two global onset corners are feasible examples. They do not enclose all mixed band choices. Their failure is a limitation of an incomplete sensitivity check, rather than evidence that every simpler method is invalid.

The current timing band is hypothetical, the dataset has already been inspected, and filename sessions are not certified independent flight events. Our exact ranges remain conditional mathematical results. This comparison supports an offline unarmed UAV evaluation study and does not establish an integrated aircraft system.

## Source locations and evidence

''']
    for row in rows:
        label=f"{row['id']}: {row['name']}"
        if row['source_url']:label=f"[{label}]({row['source_url']})"
        refs='; '.join(f'[{Path(p).name}](../{p})' for p in row['evidence_paths'])
        sections.append(f"- {label}. Locator: {row['locator']}. Evidence: {refs}.\n")
    sections.append('\nThe [structured comparison](../04_data/method_comparison_v0_1/comparison.json) is the single content source for these tables. The build script checks source hashes, evidence links, unread-source fields and quoted project counts. Automated assistance is recorded; these checks do not represent independent personnel or reproduction of the papers.\n')
    output=''.join(sections)
    OUT.write_text(output,encoding='utf-8')
    local_links=[link for link in re.findall(r'\]\(([^)]+)\)',output) if not link.startswith('https://')]
    assert all((OUT.parent/p).is_file() for p in local_links)
    table_rows=sum(line.startswith('| ') for line in output.splitlines())
    assert table_rows==4*(len(rows)+2)
    report={'client_date':'2026-12-03','recorded_utc':datetime.now(timezone.utc).isoformat(),'passed':True,'method_rows':len(rows),'primary_works':len(primary),'project_calculations':len(own),'unread_leads':len(gaps),'tables':4,'internal_links_checked':len(local_links),'core_pdf_hashes_checked':len(primary),'numeric_project_claims_checked':True,'canonical_json_sha256':sha(DATA),'generator_sha256':sha(Path(__file__)),'rendered_markdown_sha256':sha(OUT),'new_experiments':0,'new_model_fits':0,'scope':'Documentation and source-integrity checks, not literature-method replication or novelty clearance.'}
    (ROOT/'07_logs/part_81_comparison_checks.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:report[k] for k in ('passed','method_rows','primary_works','project_calculations','unread_leads','tables','internal_links_checked')}))
if __name__=='__main__':main()
