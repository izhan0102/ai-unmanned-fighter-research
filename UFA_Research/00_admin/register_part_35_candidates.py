"""Register source availability and a bounded next data-audit question."""
from pathlib import Path
import csv,hashlib,json,subprocess
ROOT=Path(__file__).resolve().parents[1]


def main():
    docs=json.loads((ROOT/'07_logs/part_35_archive_documentation.json').read_text())
    for archive in docs['archives']:
        for doc in archive['docs']:
            assert hashlib.sha256((ROOT/doc['path']).read_bytes()).hexdigest()==doc['sha256']
    p=ROOT/'03_notes/part_35_aircraft_question_and_data_feasibility.md'
    t=p.read_text(encoding='utf-8')
    needle='## Proposed next audit and stopping rules\n'
    t=t.replace(needle,'''## Included documentation actually read

I retrieved and read both small README members. They are byte-identical, with member CRCs checked by `zipfile`. The README treats a lap/flight as a shared label and says grouped and ungrouped layouts contain the same data. It also records a calibration caveat for entries 117–120. It does not establish a raw-recording-to-segment mapping. Neither copying layouts nor using the word flight proves the segments are independent sorties. I have not applied a calibration correction or inferred missing grouping from the text.

The first documentation request failed with HTTP 500; subsequent bounded attempts also encountered an invalid ZIP response before succeeding. Those are acquisition failures, not evidence of a corrupt public archive. Original bytes, successful range hashes and retry outcomes are retained. Full-archive checksums are still unverified.

'''+needle,1)
    assert needle in t;p.write_text(t,encoding='utf-8')
    rows=[
      ['S19','Predicting Battery Life for Electric UAVs','NASA catalogue landing page','https://data.nasa.gov/dataset/predicting-battery-life-for-electric-uavs','2026-12-01','Part 35: landing page archived/read; lists paper resource, numeric dataset not acquired; no model reproduced'],
      ['S20','PARASITE UAS wind measurement validation record 18268508','creator Zenodo metadata, restricted file access at review','https://zenodo.org/records/18268508','2026-12-01','Part 35: public description and original API metadata; restricted and superseded status; no file access attempted'],
      ['S21','Fixed-Wing UAS Telemetry Benchmark IDF_DS record 16992976','creator Zenodo dataset metadata and bounded archive inspection','https://zenodo.org/records/16992976','2026-12-01','Part 35: original API metadata; both ZIP directories; two original README members fully read; no numeric telemetry, archive-wide MD5 unverified'],
      ['P36','An open benchmark dataset for machine learning and intelligent trajectory optimization in fixed-wing unmanned aerial systems','data paper metadata and abstract only','https://doi.org/10.1038/s41597-026-06716-3','2026-12-01','Part 35: author-institution/indexed abstract and Crossref metadata; fulltext unavailable in attempted routes; methods not reviewed'],
      ['P37','Leakage-Aware Benchmarking of Public UAV Telemetry for Machine-Learning Energy Prediction and Battery-Feasibility Risk Assessment','publisher indexed abstract and Crossref bibliographic metadata','https://doi.org/10.1109/ACCESS.2026.3728890','2026-12-01','Part 35: targeted abstract overlap screen; original metadata archived; full methods/code not acquired or reproduced']]
    register=ROOT/'04_data/source_register.csv'
    with register.open(newline='',encoding='utf-8') as f:existing=list(csv.DictReader(f))
    assert not {r['id'] for r in existing}&{r[0] for r in rows}
    with register.open('a',newline='',encoding='utf-8') as f:csv.writer(f).writerows(rows)
    for ident in ['P36','P37']:
        m=json.loads((ROOT/f'01_sources/artifact_metadata/{ident}_crossref.json').read_text())['message']
        authors=' and '.join(a.get('given','')+' '+a['family'] for a in m['author'])
        (ROOT/f'01_sources/bibliography/{ident}.bib').write_text('@article{'+ident.lower()+'2026,\n title={'+m['title'][0]+'},\n author={'+authors+'},\n year={2026}, doi={'+m['DOI']+'},\n url={https://doi.org/'+m['DOI']+'},\n note={Metadata and abstract screened only; full methods not reviewed}\n}\n',encoding='utf-8')
    matrix=[('X56_physical_reproduction','defer','Public model/data feasibility remains unverified; historical restrictions recorded.','03_notes/part_27_primary_limitations_and_candidate_data.md'),
            ('NASA_battery_data','defer','Landing page resource is a paper; numeric data not acquired.','01_sources/web_archive/S19_battery_page.html'),
            ('PARASITE_reference_measurements','defer','Current record says restricted and superseded; public API has no file entries.','01_sources/artifact_metadata/S20_wind_record.json'),
            ('IDF_DS_sample_independence','select_for_next_audit','Public directories and README acquired; source-recording to lap mapping remains unresolved.','07_logs/part_35_remote_directory_audit.json')]
    with (ROOT/'04_data/part_35_candidate_decisions.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.writer(f);w.writerow(['candidate','decision','reason','evidence_path']);w.writerows(matrix)
    claims=[('R35-01','The metadata says 240 missions.','Source claim; independent physical-flight count not verified.','01_sources/artifact_metadata/S21_fixedwing_record.json'),
            ('R35-02','Pixhawk directory has 120 grouped CSVs and 13 raw ULogs.','Supported directory observation, not proof of leakage or a contradiction.','04_data/aircraft_candidate_audit_v0_1/pixhawk_directory.csv'),
            ('R35-03','Complete raw archives and checksums were acquired/verified.','False; bounded directory and README access only.','07_logs/part_35_remote_directory_audit.json'),
            ('R35-04','A public metadata record guarantees unrestricted file access.','False for current S20 record; no restricted access attempted.','01_sources/artifact_metadata/S20_wind_record.json'),
            ('R35-05','A new UAV algorithm or fighter capability was demonstrated.','Not established; candidate selection and provenance research only.','03_notes/part_35_aircraft_question_and_data_feasibility.md')]
    with (ROOT/'04_data/part_35_claim_ledger.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.writer(f);w.writerow(['id','claim','assessment','evidence_path']);w.writerows(claims)
    assert all((ROOT/r[3]).exists() for r in matrix+claims)
    (ROOT/'07_logs/part_35_work_log.md').write_text('''# Part 35 work log

Date: 1 December 2026. Automated research/coding assistance was used for primary-source screening, bounded archive metadata acquisition, calculations and documentation. No numeric flight logs were opened, models fitted or aircraft functions implemented.

I compared the existing X-56 reference, NASA battery source, current PARASITE wind-validation record and public fixed-wing telemetry release. The NASA page's resource list does not establish numeric data access; PARASITE currently restricts files and says the record is superseded. I retained public metadata rather than seek restricted access. The fixed-wing release offers inspectable archive directories and small documentation members. Its whole raw archives total about 2.7 GB; I did not acquire them in full or verify publisher-declared MD5 values.

Bounded HTTP ranges read the two ZIP directories, with about 3.04 MB received for that first directory inspection. Declared member counts/sizes/CRCs and request hashes were retained. I acquired two 1,988-byte README members with CRC checks; the copies are byte-identical and use a lap/flight label. Directory counts reveal different categories (120 grouped CSVs versus 13 raw ULogs), but do not establish the number of independent physical flights or prove a defect. The source-recording/derived-segment hierarchy is the next audit question, not a new-method or publication claim. The largest grouped CSV is declared as 14,427,627 bytes; no laptop memory/performance benchmark was run.

Fulltext routes for P36 failed (publisher non-PDF response / public XML timeout). P37 full methods were not acquired. Bibliographic metadata and primary indexed abstracts were screened as limited prior-art evidence; no complete methods review or reproduction is claimed. Initial README acquisition failed HTTP 500, then bounded retries encountered invalid ZIP responses before successful retrieval. The retry handling was improved to log per-archive outcomes without losing the other result; original sources were not changed. No failure is presented as proof the published archive is corrupt.

I appended five source-register rows, bibliographic metadata, candidate decisions, a claim ledger and the question-selection report. Checks independently recompute directory category counts, verify acquired source/doc hashes, and confirm preservation of prior research output and the previous source-register prefix. Earlier maintenance and interface studies remain separate pilots. The next step is mapping sample provenance, not another adaptive engine fit or a claimed unmanned-fighter simulator.
''',encoding='utf-8')
    p=ROOT.parent/'README.md';t=p.read_text(encoding='utf-8');t=t.replace('## Start here\n','## Start here\n\n- [Aircraft question selection and fixed-wing data feasibility](UFA_Research/03_notes/part_35_aircraft_question_and_data_feasibility.md)\n',1);p.write_text(t,encoding='utf-8')
    p=ROOT/'README.md';t=p.read_text(encoding='utf-8');needle='## Current research status — 1 December 2026\n';assert needle in t
    t=t.replace(needle,needle+'\nNewest: [Part 35 question/data selection](03_notes/part_35_aircraft_question_and_data_feasibility.md) selects the public fixed-wing IDF_DS release for a source-recording versus processed-segment audit. Bounded directory and README acquisition succeeded; no numerical flight data were analysed. Flight count/independence, channel semantics and novelty remain unverified. Other candidates and access failures are documented.\n',1);p.write_text(t,encoding='utf-8')
    print('Registered five sources and a bounded next data-audit question.')


if __name__=='__main__':main()
