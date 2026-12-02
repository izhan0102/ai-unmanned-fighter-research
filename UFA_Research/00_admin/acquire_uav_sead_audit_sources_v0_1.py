"""Acquire pinned documentation and annotations without telemetry or code execution."""
from pathlib import Path
from urllib.request import Request,urlopen
from html.parser import HTMLParser
import json,hashlib
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'01_sources/artifact_metadata/S38_uav_sead_audit'
class Text(HTMLParser):
    def __init__(self):super().__init__();self.parts=[];self.skip=0
    def handle_starttag(self,tag,attrs):
        if tag in {'script','style'}:self.skip+=1
        if tag in {'p','div','section','h1','h2','h3','h4','tr','li'}:self.parts.append('\n')
    def handle_endtag(self,tag):
        if tag in {'script','style'}:self.skip-=1
    def handle_data(self,data):
        if not self.skip:self.parts.append(data)
def main():
    assert not OUT.exists();OUT.mkdir();records=[]
    def get(url,name):
        with urlopen(Request(url,headers={'User-Agent':'StudentResearchMetadataAudit/1.0','Accept':'application/vnd.github+json'}),timeout=60) as response:
            body=response.read(6_000_001);assert len(body)<=6_000_000;final=response.url
        (OUT/name).write_bytes(body);records.append({'url':url,'resolved_url':final,'file':str((OUT/name).relative_to(ROOT)),'bytes':len(body),'sha256':hashlib.sha256(body).hexdigest()});return body
    revision='774a336a1d1d06b248927a35c2ea1f6869e9e1a4'
    get(f'https://huggingface.co/datasets/aykutkabaoglu/uav-flight-anomaly-dataset/resolve/{revision}/mapping.json','mapping_source.json')
    paper=get('https://arxiv.org/html/2602.13900v1','P43_full_paper.html');parser=Text();parser.feed(paper.decode('utf-8'));(ROOT/'02_extractions/P43_full_html_text.txt').write_text(''.join(parser.parts),encoding='utf-8')
    repo='aykutkabaoglu/ulog_annotation_tool'
    commit=json.loads(get(f'https://api.github.com/repos/{repo}/commits/master','tool_commit.json'))['sha']
    get(f'https://api.github.com/repos/{repo}/git/trees/{commit}?recursive=1','tool_tree.json')
    for path,name in [('README.md','tool_README_source.md'),('LICENSE','tool_LICENSE_source.txt'),('server/app.py','tool_app_source.py.txt')]:get(f'https://raw.githubusercontent.com/{repo}/{commit}/{path}',name)
    result={'accessed_utc':datetime.now(timezone.utc).isoformat(),'dataset_revision':revision,'tool_commit':commit,'protocol_sha256':hashlib.sha256((ROOT/'00_admin/uav_sead_metadata_audit_protocol_v0_1.md').read_bytes()).hexdigest(),'records':records,'scope':'Static documentation and annotation metadata only. Toolbox not installed or executed; no numeric flight telemetry acquired or predictive models fitted.'}
    (ROOT/'07_logs/part_56_source_acquisition.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
if __name__=='__main__':main()
