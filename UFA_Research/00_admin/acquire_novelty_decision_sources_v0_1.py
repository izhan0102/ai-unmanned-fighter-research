"""Archive selected primary evidence for a bounded novelty decision."""
from pathlib import Path
from urllib.request import Request,urlopen
from urllib.error import HTTPError
from datetime import datetime,timezone
import hashlib,json
from acquire_uav_sead_audit_sources_v0_1 import Text
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'01_sources/artifact_metadata/S40_novelty_decision'
def main():
    assert not OUT.exists();OUT.mkdir();records=[]
    sources=[('P44_wu_keogh_abstract.html','https://arxiv.org/abs/2009.13807v5'),('P45_tsb_ad_abstract.html','https://papers.nips.cc/paper_files/paper/2024/hash/c3f3c690b7a99fba16d0efd35cb83b2c-Abstract-Datasets_and_Benchmarks_Track.html'),('P46_pu_abstract.html','https://arxiv.org/abs/2405.18929v3'),('P46_pu_full.html','https://arxiv.org/html/2405.18929v3'),('P47_uavews_full.html','https://www.mdpi.com/2306-5729/11/9/247')]
    for name,url in sources:
        try:
            with urlopen(Request(url,headers={'User-Agent':'StudentResearchEvidenceReview/1.0'}),timeout=45) as response:
                body=response.read(4_000_001);assert len(body)<=4_000_000;resolved=response.url
            path=OUT/name;path.write_bytes(body);parser=Text();parser.feed(body.decode('utf-8'));extracted=ROOT/'02_extractions'/name.replace('.html','.txt');extracted.write_text(''.join(parser.parts),encoding='utf-8')
            records.append({'url':url,'resolved_url':resolved,'path':str(path.relative_to(ROOT)),'bytes':len(body),'sha256':hashlib.sha256(body).hexdigest(),'extraction':str(extracted.relative_to(ROOT))})
        except HTTPError as error:records.append({'url':url,'http_status':error.code,'content_acquired':False})
    report={'accessed_utc':datetime.now(timezone.utc).isoformat(),'records':records,'scope':'Selected primary abstracts and targeted methods/provenance sections only. No model reproduction, full systematic review or proof of absence of prior work.'}
    (ROOT/'07_logs/part_62_primary_source_acquisition.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
