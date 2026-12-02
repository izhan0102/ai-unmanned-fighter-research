"""Paginated pinned metadata inventory and paper-cited revision comparison."""
from pathlib import Path
from urllib.request import Request,urlopen
from urllib.error import HTTPError
import json,hashlib,re
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'01_sources/artifact_metadata/S39_uav_sead_inventory_v0_2'
def main():
    assert not OUT.exists();OUT.mkdir();records=[]
    def get(url,name):
        with urlopen(Request(url,headers={'User-Agent':'StudentResearchMetadataAudit/1.0'}),timeout=60) as response:
            body=response.read(6_000_001);assert len(body)<=6_000_000;link=response.headers.get('Link','');final=response.url
        (OUT/name).write_bytes(body);records.append({'url':url,'resolved_url':final,'file':str((OUT/name).relative_to(ROOT)),'bytes':len(body),'sha256':hashlib.sha256(body).hexdigest(),'link_header':link});return json.loads(body),link
    repo='aykutkabaoglu/uav-flight-anomaly-dataset';rev='774a336a1d1d06b248927a35c2ea1f6869e9e1a4'
    nexturl=f'https://huggingface.co/api/datasets/{repo}/tree/{rev}?recursive=true&expand=false&limit=1000';pages=[];seen=set()
    for i in range(30):
        assert nexturl not in seen and nexturl.startswith('https://huggingface.co/api/datasets/'+repo+'/tree/'+rev);seen.add(nexturl)
        page,link=get(nexturl,f'current_tree_page_{i:02}.json');assert isinstance(page,list);pages.extend(page)
        matches=re.findall(r'<([^>]+)>;\s*rel="next"',link)
        if not matches:break
        assert len(matches)==1;nexturl=matches[0]
    else:raise RuntimeError('Pagination cap reached; completeness not established')
    assert len({p['path'] for p in pages})==len(pages)
    (OUT/'current_tree_combined.json').write_text(json.dumps(pages,indent=2)+'\n')
    historical,_=get(f'https://huggingface.co/api/datasets/{repo}/revision/e14602d','paper_revision_api.json');oldrev=historical['sha']
    get(f'https://huggingface.co/datasets/{repo}/resolve/{oldrev}/mapping.json','paper_revision_mapping.json')
    # README is not JSON, so retain original bytes using a separate bounded reader.
    url=f'https://huggingface.co/datasets/{repo}/resolve/{oldrev}/README.md'
    try:
        with urlopen(Request(url,headers={'User-Agent':'StudentResearchMetadataAudit/1.0'}),timeout=60) as response:body=response.read(1_000_001);assert len(body)<=1_000_000
        (OUT/'paper_revision_README.md').write_bytes(body);records.append({'url':url,'file':str((OUT/'paper_revision_README.md').relative_to(ROOT)),'bytes':len(body),'sha256':hashlib.sha256(body).hexdigest()})
    except HTTPError as error:
        if error.code!=404:raise
        records.append({'url':url,'http_status':404,'interpretation':'Optional README absent at this revision; no substitute or content inferred.'})
    report={'accessed_utc':datetime.now(timezone.utc).isoformat(),'current_revision':rev,'paper_cited_revision':oldrev,'tree_pages':i+1,'tree_entries':len(pages),'pagination_terminated_without_next_link':True,'unique_paths':True,'records':records,'telemetry_downloaded':False,'scope':'Filenames, sizes and annotations only; remote object metadata is not a downloaded-content checksum verification.'}
    (ROOT/'07_logs/part_57_inventory_acquisition.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items() if k!='records'},indent=2))
if __name__=='__main__':main()
