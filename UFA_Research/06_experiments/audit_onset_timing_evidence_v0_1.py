"""Descriptive annotation-clock audit; no physical onset is inferred."""
from pathlib import Path
from datetime import datetime,timezone
from statistics import median
import ast,csv,hashlib,json,zipfile,zlib
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'04_data/onset_timing_evidence_v0_1'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    assert not OUT.exists();OUT.mkdir()
    acquisition=ROOT/'04_data/alfa_population_annotation_v0_1/acquisition.json'
    source=json.loads(acquisition.read_text(encoding='utf-8'));members=[m for m in source['members'] if '-failure_status-' in m['member']];assert len(members)==37
    protocol=ROOT/'00_admin/onset_timing_evidence_protocol_v0_1.md'
    (OUT/'config_before_spacing.json').write_text(json.dumps({'protocol_sha256':sha(protocol),'script_sha256':sha(Path(__file__)),'acquisition_sha256':sha(acquisition),'recorded_utc':datetime.now(timezone.utc).isoformat()},indent=2)+'\n',encoding='utf-8')
    bounds=list(csv.DictReader((ROOT/'04_data/alfa_annotation_value_gate_v0_1/folder_annotation_bounds.csv').open(encoding='utf-8')))
    records=[];allgaps=[];first_by_folder={}
    for m in members:
        p=ROOT.parent/m['local_path'];raw=p.read_bytes();assert len(raw)==m['bytes'] and sha(p)==m['sha256'] and f'{zlib.crc32(raw)&0xffffffff:08x}'==m['crc32']
        rr=list(csv.DictReader(raw.decode('utf-8-sig').splitlines()));assert rr and set(rr[0])=={'%time','field.data'}
        times=[int(r['%time']) for r in rr];values=[int(r['field.data']) for r in rr];assert all(v>0 for v in values)
        gaps=[b-a for a,b in zip(times,times[1:])];assert all(g>=0 for g in gaps);allgaps.extend(gaps)
        flight=p.parent.name;first_by_folder[flight]=min(first_by_folder.get(flight,times[0]),times[0])
        records.append({'flight':flight,'member':m['member'],'source_sha256':m['sha256'],'rows':len(rr),'first_message_ns':times[0],'last_message_ns':times[-1],'positive_status_only':True,'gap_count':len(gaps),'minimum_gap_ns':min(gaps) if gaps else None,'median_gap_ns':median(gaps) if gaps else None,'maximum_gap_ns':max(gaps) if gaps else None,'gaps_over_200ms':sum(g>200000000 for g in gaps),'zero_gaps':sum(g==0 for g in gaps)})
    assert len(first_by_folder)==36 and sum(r['rows'] for r in records)==2203
    for flight,onset in first_by_folder.items():assert onset==int(next(r['earliest_annotation_ns'] for r in bounds if r['flight']==flight))
    codezip=ROOT/'01_sources/artifact_metadata/S35_federated_code.zip'
    with zipfile.ZipFile(codezip) as z:code=z.read('src/prepare_data.py').decode('utf-8')
    tree=ast.parse(code);functions={n.name:ast.get_source_segment(code,n) for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in {'read_topic','failure_onsets','build_flight'}}
    assert len(functions)==3
    pdf=ROOT.parent/'.local_runtime/alfa_timing_evidence_v0_1/alfa_1907.06268v2.pdf'
    renders=[ROOT.parent/f'.local_runtime/alfa_timing_evidence_v0_1/page_{i}.png' for i in (2,4,5)];assert all(p.is_file() for p in renders)
    result={'date':'2026-12-03','annotation_files':37,'annotated_folders':36,'annotation_rows':2203,'gaps':len(allgaps),'minimum_gap_ns':min(allgaps),'median_gap_ns':median(allgaps),'maximum_gap_ns':max(allgaps),'gaps_over_200ms':sum(g>200000000 for g in allgaps),'files_with_gap_over_200ms':sum(r['gaps_over_200ms']>0 for r in records),'first_messages_match_existing_gate':True,'first_message_latency_measured':False,'physical_onset_coverage_established':False,'publication_delay_model':'One-sided 0 to 0.2 s stated first-message delay; approximately 5 Hz status sampling.','csv_clock_transfer_verified':False,'reviewed_preprocessor':{'zip_sha256':sha(codezip),'function_hashes':{k:hashlib.sha256(v.encode()).hexdigest() for k,v in functions.items()},'interpretation':'Uses first %time per status CSV, minimum across surfaces, then grid>=onset; 100 ms feature means plus forward/backward fill. No physical clock calibration.'},'primary_pdf':{'url':'https://arxiv.org/pdf/1907.06268v2','local_only':str(pdf.relative_to(ROOT.parent)),'sha256':sha(pdf),'bytes':pdf.stat().st_size,'text_pages_read':[1,2,3,4,5,6],'visual_pages':[2,4,5],'render_hashes':{p.name:sha(p) for p in renders}},'scope':'Inter-message gaps are observable after the status starts; they do not measure the unseen initial phase or physical onset latency.'}
    (OUT/'files.json').write_text(json.dumps(records,indent=2)+'\n',encoding='utf-8');(OUT/'result.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:result[k] for k in ('annotation_files','annotation_rows','gaps','median_gap_ns','maximum_gap_ns','gaps_over_200ms','files_with_gap_over_200ms','physical_onset_coverage_established')},indent=2))
if __name__=='__main__':main()
