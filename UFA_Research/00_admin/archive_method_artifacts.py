from pathlib import Path
import urllib.request,json,concurrent.futures,datetime,hashlib
OUT=Path('UFA_Research/01_sources/artifact_metadata');OUT.mkdir(exist_ok=True)
repos=['ServiceNow/picard','marcotcr/checklist','castorini/transformers-selective','esteng/calibration_miso','esteng/calibration_metric']
def get(url):
 req=urllib.request.Request(url,headers={'User-Agent':'research-provenance-review','Accept':'application/vnd.github+json'})
 with urllib.request.urlopen(req,timeout=45) as r:return json.load(r)
def review(repo):
 try:
  meta=get('https://api.github.com/repos/'+repo); commit=get('https://api.github.com/repos/'+repo+'/commits/'+meta['default_branch'])
  readme=get('https://api.github.com/repos/'+repo+'/readme')
  row={'repository':meta['full_name'],'url':meta['html_url'],'retrieved_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'default_branch':meta['default_branch'],'commit':commit['sha'],'license':meta.get('license'),'readme_path':readme['path'],'readme_sha':readme['sha'],'readme_download_url':readme['download_url'],'status':'Metadata verified; implementation not executed or experimentally reproduced'}
 except Exception as e:row={'repository':repo,'error':str(e),'status':'verification incomplete'}
 (OUT/(repo.replace('/','__')+'.json')).write_text(json.dumps(row,indent=2),encoding='utf-8');return row
with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool: rows=list(pool.map(review,repos))
print(json.dumps([{'repo':r['repository'],'status':r['status']} for r in rows]))
