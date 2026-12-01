"""Source and descriptive-inventory verification; no test-label or predictive evaluation."""
from pathlib import Path
from collections import Counter
import csv,hashlib,io,json,math,re,zipfile

ROOT=Path(__file__).resolve().parents[1]


def main():
    checks={}
    acquisition=json.loads((ROOT/'07_logs/part_27_source_acquisition.json').read_text())
    checks['pdf_hashes']={r['id']:hashlib.sha256((ROOT/f"01_sources/papers/{r['id']}.pdf").read_bytes()).hexdigest()==r['sha256'] for r in acquisition['sources']}
    assert all(checks['pdf_hashes'].values())
    paper=(ROOT/'02_extractions/P28_reading.txt').read_text(encoding='utf-8')
    page2=paper.split('=== PDF PAGE 2 ===')[1].split('=== PDF PAGE 3 ===')[0]
    assert 'currently ITAR-restricted' in page2
    checks['historical_restriction_statement_located']=True
    web=json.loads((ROOT/'07_logs/part_27_dataset_lead.json').read_text())
    assert hashlib.sha256((ROOT/'01_sources/web_archive/S18.html').read_bytes()).hexdigest()==web['sha256']
    outer=json.loads((ROOT/'07_logs/part_27_dataset_audit.json').read_text())
    path=ROOT.parent/outer['local_zip']
    assert hashlib.sha256(path.read_bytes()).hexdigest()==outer['sha256']
    nested=json.loads((ROOT/'07_logs/part_27_nested_dataset_audit.json').read_text())
    with zipfile.ZipFile(path) as archive:
        assert archive.testzip() is None
        payload=archive.read(nested['outer_member'])
    assert hashlib.sha256(payload).hexdigest()==nested['inner_sha256']
    inventory=json.loads((ROOT/'04_data/cmapss_source_audit/training_inventory.json').read_text())
    lifetimes=list(csv.DictReader((ROOT/'04_data/cmapss_source_audit/training_run_lengths.csv').open(encoding='utf-8')))
    totals={}
    with zipfile.ZipFile(io.BytesIO(payload)) as archive:
        assert archive.testzip() is None
        readme=archive.read('readme.txt')
        assert readme==(ROOT/'02_extractions/S18_readme.txt').read_bytes()
        assert re.search(r'Data Set: FD004\s+Train trjectories: 248',readme.decode('cp1252'))
        for subset,saved in inventory['subsets'].items():
            data=archive.read(saved['member']);assert hashlib.sha256(data).hexdigest()==saved['sha256']
            counts=Counter();previous={};rows=0
            for raw in data.decode('ascii').splitlines():
                values=[float(x) for x in raw.split()];assert len(values)==26 and all(math.isfinite(x) for x in values)
                unit,cycle=int(values[0]),int(values[1]);assert unit==values[0] and cycle==values[1]
                assert cycle==previous.get(unit,0)+1;previous[unit]=cycle;counts[unit]+=1;rows+=1
            assert rows==saved['rows'] and len(counts)==saved['engine_units']
            assert {int(r['unit']):int(r['observed_training_run_cycles']) for r in lifetimes if r['subset']==subset}==dict(counts)
            totals[subset]={'rows':rows,'units':len(counts)}
    assert totals['FD004']['units']==249
    plot=json.loads((ROOT/'05_figures/cmapss_source_audit/provenance.json').read_text())
    assert hashlib.sha256((ROOT/plot['source']).read_bytes()).hexdigest()==plot['sha256']
    checks.update({'dataset_outer_and_inner_hashes_and_crcs_verified':True,'original_readme_preserved':True,
        'training_inventory_recomputed':totals,'readme_FD004_discrepancy_verified':True,'plot_source_hash_verified':True,
        'test_values_numerically_inspected':False,'model_fit':False,'validation_scope':'Source/inventory checks; no prediction results or aircraft validation'})
    (ROOT/'07_logs/part_27_evidence_checks.json').write_text(json.dumps(checks,indent=2),encoding='utf-8')
    print('Verified two PDFs, source/ZIP hashes, nested CRCs, four training inventories, README discrepancy and plot provenance; no model fitted.')


if __name__=='__main__':main()
