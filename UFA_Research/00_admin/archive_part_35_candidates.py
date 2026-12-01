"""Small public source/metadata acquisition only; no flight archives or modelling."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import hashlib,json,urllib.request
ROOT=Path(__file__).resolve().parents[1]
ITEMS=[
 ('S19_battery_page','https://data.nasa.gov/dataset/predicting-battery-life-for-electric-uavs','01_sources/web_archive/S19_battery_page.html'),
 ('S20_wind_metadata','https://zenodo.org/api/records/18268508','01_sources/artifact_metadata/S20_wind_record.json'),
 ('S21_fixedwing_metadata','https://zenodo.org/api/records/16992976','01_sources/artifact_metadata/S21_fixedwing_record.json'),
 ('P36_fulltext','https://www.ebi.ac.uk/europepmc/webservices/rest/PMC12982758/fullTextXML','01_sources/papers/P36.xml'),
 ('P36_reference_pdf','https://www.nature.com/articles/s41597-026-06716-3_reference.pdf','01_sources/papers/P36_reference.pdf'),
 ('P37_metadata','https://api.crossref.org/works/10.1109/ACCESS.2026.3728890','01_sources/artifact_metadata/P37_crossref.json')]


def acquire(item):
    ident,url,name=item;path=ROOT/name
    if path.exists():raise RuntimeError('Refusing source replacement')
    try:
        req=urllib.request.Request(url,headers={'User-Agent':'Academic public data availability review'})
        with urllib.request.urlopen(req,timeout=35) as response:
            data=response.read(8_000_001);resolved=response.url;ctype=response.headers.get('Content-Type','')
        assert len(data)<=8_000_000,'Metadata/document byte cap exceeded'
        if name.endswith('.json'):json.loads(data)
        elif name.endswith('.xml'):assert b'<article' in data[:2000]
        elif name.endswith('.pdf'):assert data.startswith(b'%PDF')
        path.write_bytes(data)
        return dict(id=ident,url=url,path=name,bytes=len(data),sha256=hashlib.sha256(data).hexdigest(),resolved_url=resolved,content_type=ctype,acquired=True)
    except Exception as e:
        return dict(id=ident,url=url,acquired=False,error=f'{type(e).__name__}: {e}')


if __name__=='__main__':
    if (ROOT/'07_logs/part_35_source_acquisition.json').exists():raise RuntimeError('Refusing acquisition-log overwrite')
    with ThreadPoolExecutor(max_workers=3) as pool:rows=list(pool.map(acquire,ITEMS))
    (ROOT/'07_logs/part_35_source_acquisition.json').write_text(json.dumps(dict(date='2026-12-01',sources=rows,
        limits='Metadata/documents only, no numeric flight logs, no trained models or prediction outputs.'),indent=2))
    print(json.dumps(rows,indent=2))
