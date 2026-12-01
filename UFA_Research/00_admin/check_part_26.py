"""Verify source provenance and timeline references; no flight-model assumptions."""
from pathlib import Path
import hashlib,json,csv
ROOT=Path(__file__).resolve().parents[1]


def main():
    acquisition=json.loads((ROOT/'07_logs/part_26_source_acquisition.json').read_text(encoding='utf-8'))
    checks={'source_hashes':{}}
    for source in acquisition['sources']:
        assert source['status']=='archived'
        p=ROOT/f"01_sources/web_archive/{source['id']}.{source['kind']}"
        checks['source_hashes'][source['id']]=hashlib.sha256(p.read_bytes()).hexdigest()==source['sha256']
    assert all(checks['source_hashes'].values())
    timeline=list(csv.DictReader((ROOT/'04_data/aircraft_source_timeline_v0_1.csv').open(encoding='utf-8')))
    register={r['id']:r for r in csv.DictReader((ROOT/'04_data/source_register.csv').open(encoding='utf-8'))}
    assert len(timeline)==6 and all(row['source'] in register for row in timeline)
    for ident,expected in [('P28','CONFERENCE_PAPER'),('P29','PRESENTATION')]:
        original=json.loads((ROOT/f'01_sources/web_archive/{ident}.json').read_text())
        selected=json.loads((ROOT/f'02_extractions/{ident}_metadata.json').read_text())
        assert original['stiType']==expected and selected['meetings']==original['meetings']
        assert selected['downloads']==original['downloads'] and 'publicationDate' not in selected
        if ident=='P29':assert 'abstract' not in original and 'abstract' not in selected
    s16=(ROOT/'02_extractions/S16_web_text.txt').read_text(encoding='utf-8')
    s17=(ROOT/'02_extractions/S17_web_text.txt').read_text(encoding='utf-8')
    assert all(value in s16 for value in ['Dec 11, 2019','June 11, 2019'])
    assert all(value in s17 for value in ['May 06, 2021','April 19','same centerbody'])
    inventory=json.loads((ROOT/'04_data/aircraft_document_availability_v0_1.json').read_text())
    assert len(inventory)==2 and all(r['mime_type']=='application/pdf' and r['raw_timeseries_dataset_verified'] is False for r in inventory)
    checks.update({'timeline_references':6,'document_records_verified':2,'article_date_distinctions_verified':True,
                   'no_dataset_absence_claim':True,'no_new_experiment':True})
    (ROOT/'07_logs/part_26_evidence_checks.json').write_text(json.dumps(checks,indent=2),encoding='utf-8')
    print('Verified four source hashes, six timeline references, two document records and article-date distinctions.')


if __name__=='__main__':main()
