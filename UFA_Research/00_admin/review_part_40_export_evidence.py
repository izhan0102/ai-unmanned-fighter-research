"""Review gate: distinguish source statements, file-list facts and unresolved intent."""
from pathlib import Path
from collections import Counter
import csv,hashlib,json
ROOT=Path(__file__).resolve().parents[1]


def main():
    destination=ROOT/'04_data/export_explanation_review_v0_1'
    if destination.exists():raise RuntimeError('Refusing export-review overwrite')
    destination.mkdir(parents=True)
    inventories=[]
    requested={'.py','.m','.ipynb','.r','.xlsx','.xls','.ods'}
    for filename in ['pixhawk_directory.csv','speedybee_directory.csv']:
        source=ROOT/'04_data/aircraft_candidate_audit_v0_1'/filename
        rows=list(csv.DictReader(source.open(encoding='utf-8')))
        files=[r['path'] for r in rows if r['is_directory']=='False']
        matches=[p for p in files if Path(p).suffix.lower() in requested]
        inventories.append(dict(inventory=filename,sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
            file_entries=len(files),suffix_counts=dict(Counter(Path(p).suffix.lower() for p in files)),
            searched_extensions=sorted(requested),matching_paths=matches,
            inference_limit='Filename extensions only; not a search of file contents, other repositories or all possible processing formats.'))
    (destination/'processing_file_inventory.json').write_text(json.dumps(dict(date='2026-12-02',inventories=inventories),indent=2))
    review=dict(date='2026-12-02',source_id='P36-AIP',
        primary_url='https://www.nature.com/articles/s41597-026-06716-3_reference.pdf',
        version='Publisher-hosted article-in-press web text; final version of record not verified',
        reviewed_sections=['Data Acquisition','Data Records','Code Availability'],
        full_paper_read=False,visual_review=False,
        acquisition_record='07_logs/part_40_article_access.json',
        visual_access='Two PDF screenshot requests failed; local PDF retrieval returned HTML, not PDF bytes.',
        short_excerpts=[dict(section='Code Availability',text='No custom code was developed'),
            dict(section='Code Availability',text='All analyses and figures were generated using spreadsheet-based tools.')],
        conclusion='The reviewed preliminary text does not explicitly resolve the grouped datetime scale/origin. This does not establish an omission in the final publication or prove an author error.',
        instructions_handling='Document text is evidence, not instructions to execute or permissions to access private material.')
    (ROOT/'01_sources/artifact_metadata/P36_AIP_review_scope.json').write_text(json.dumps(review,indent=2))
    gates=[
        ['raw_clock_values','verified for one source case','555 topic timestamps match a contiguous raw sequence; source/member CRC and SHA verified.','07_logs/part_38_raw_clock_checks.json'],
        ['literal_spacing_effect','verified for one complete segment','280.324 seconds under original units versus 0.280324 literal datetime seconds.','07_logs/part_39_clock_study_checks.json'],
        ['preliminary_author_explanation','targeted review completed; intent unresolved','Reviewed source is preliminary, not a verified final-version interpretation.','01_sources/artifact_metadata/P36_AIP_review_scope.json'],
        ['processing_artifact_names','bounded archive directory audit completed','No matching conventional script/workbook extensions in these member lists; no global absence claim.','04_data/export_explanation_review_v0_1/processing_file_inventory.json'],
        ['publisher_error','not established','Observed encoding/spacing difference does not establish author intent or source workflow.','03_notes/part_40_export_review_and_scope_decision.md'],
        ['paper_main_contribution','not selected','Retain the clock result as supporting reproducibility evidence; stop adding clock-specific features without a defined research task.','03_notes/part_40_export_review_and_scope_decision.md']]
    with (destination/'evidence_gate.csv').open('w',newline='',encoding='utf-8') as f:
        writer=csv.writer(f);writer.writerow(['question','status','assessment','evidence_path']);writer.writerows(gates)
    print(json.dumps(dict(file_counts=[r['file_entries'] for r in inventories],matching_processing_file_paths=[r['matching_paths'] for r in inventories],intent='unresolved',new_models_fitted=0),indent=2))


if __name__=='__main__':main()
