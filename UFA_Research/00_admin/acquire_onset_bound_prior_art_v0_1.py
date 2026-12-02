"""Archive accessible primary reading; record closest blocked lead as unresolved."""
from pathlib import Path
from urllib.request import Request,urlopen
from urllib.error import HTTPError
from datetime import datetime,timezone
import hashlib,json
from acquire_uav_sead_audit_sources_v0_1 import Text
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'01_sources/artifact_metadata/S41_onset_bound_prior_art'
def main():
    assert not OUT.exists();OUT.mkdir();records=[]
    for name,url in [('P48_metric_taxonomy.html','https://link.springer.com/article/10.1007/s10618-023-00988-8'),('P49_statistical_sequence_abstract.html','https://arxiv.org/abs/2008.05788v1')]:
        try:
            with urlopen(Request(url,headers={'User-Agent':'StudentResearchEvidenceReview/1.0'}),timeout=45) as response:body=response.read(4_000_001);assert len(body)<=4_000_000
            (OUT/name).write_bytes(body);p=Text();p.feed(body.decode('utf-8'));extracted=''.join(p.parts);(ROOT/'02_extractions'/name.replace('.html','.txt')).write_text(extracted,encoding='utf-8');records.append({'url':url,'path':str((OUT/name).relative_to(ROOT)),'bytes':len(body),'sha256':hashlib.sha256(body).hexdigest(),'content_status':'challenge_only' if 'Client Challenge' in extracted else 'article_or_abstract'})
        except HTTPError as error:records.append({'url':url,'http_status':error.code,'content_acquired':False})
    lead={'title':'Bag Design for Model Evaluation from Aggregate Labels','primary_forum':'https://openreview.net/forum?id=R5trgSDrJp','primary_api':'https://api2.openreview.net/notes?id=R5trgSDrJp','primary_api_attempt_observed_http_status':403,'primary_forum_and_pdf_browser_outcome':'Verification challenge; substantive primary content not acquired','secondary_discovery_url':'https://acceptodds.com/papers/iclr2027-61719','status':'Potentially close prior art; primary methods unavailable in this session. Do not treat secondary text as a verified technical comparison or infer priority. No challenge bypass attempted.'}
    queries=['time series anomaly detection evaluation uncertain labels partial identification precision recall bounds','"average precision" "bounds" "incomplete" judgments','"AUC" "uncertain labels" "bounds"','"AUC difference" "unknown labels"','"Bag Design for Model Evaluation from Aggregate Labels"','"AUC" "onset uncertainty" bounds','"AUC" "label uncertainty" "dynamic programming"','"ROC" "imprecise labels" bounds','"sharp" "AUC" "temporal" labels']
    report={'accessed_utc':datetime.now(timezone.utc).isoformat(),'primary_sources':records,'unresolved_closest_lead':lead,'representative_executed_search_queries':queries,'scope':'Bounded narrative search; representative queries only; full result pages not mirrored. No proof that an exact method is absent from literature.','reading_depth':'P48 temporal tolerance and label-imprecision taxonomy passages via primary HTML; P49 primary abstract only. No source method reproduced.'}
    (ROOT/'07_logs/part_70_prior_art_scope.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
