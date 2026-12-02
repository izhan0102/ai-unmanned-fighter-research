"""Bounded creator-document acquisition only; no telemetry or model execution."""
from pathlib import Path
from urllib.request import Request,urlopen
import hashlib,json
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'01_sources/artifact_metadata/S37_uav_sead'
def main():
    assert not OUT.exists();OUT.mkdir();records=[]
    def get(url,name):
        with urlopen(Request(url,headers={'User-Agent':'StudentResearchMetadataAudit/1.0'}),timeout=60) as response:
            body=response.read(4_000_001);assert len(body)<=4_000_000;final=response.url
        (OUT/name).write_bytes(body);records.append({'url':url,'resolved_url':final,'file':str((OUT/name).relative_to(ROOT)),'bytes':len(body),'sha256':hashlib.sha256(body).hexdigest()});return body
    base='https://huggingface.co';repo='aykutkabaoglu/uav-flight-anomaly-dataset'
    meta=json.loads(get(f'{base}/api/datasets/{repo}','dataset_api.json'));revision=meta['sha']
    get(f'{base}/datasets/{repo}/resolve/{revision}/README.md','README_source.md')
    get('https://arxiv.org/abs/2602.13900v1','P43_arxiv_abstract.html')
    get(f'{base}/api/datasets/{repo}/tree/{revision}?recursive=false&expand=false','root_tree.json')
    result={'accessed_utc':datetime.now(timezone.utc).isoformat(),'dataset_revision':revision,'records':records,'review_scope':'Creator card, registry metadata, first root tree page, paper abstract only; no full-paper methods review, telemetry download, annotation parsing, external fitting or confirmation.','pagination':'Only first root listing page; not asserted exhaustive.'}
    (ROOT/'07_logs/part_55_external_source_acquisition.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
if __name__=='__main__':main()
