"""Freeze a small source-content probe from already inspected metadata."""
from pathlib import Path
from urllib.parse import quote
import hashlib,json
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'04_data/external_qualification_v0_1'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    assert not OUT.exists();OUT.mkdir()
    treepath=ROOT/'01_sources/artifact_metadata/S39_uav_sead_inventory_v0_2/current_tree_combined.json';mappath=ROOT/'01_sources/artifact_metadata/S38_uav_sead_audit/mapping_source.json'
    tree=json.loads(treepath.read_text());mapping=json.loads(mappath.read_text());bykey={x['path'][10:-4]:x for x in tree if x['type']=='file' and x['path'].startswith('ulg_files/') and x['path'].endswith('.ulg')}
    allowed={k:v for k,v in bykey.items() if 0<v['size']<=8*1024*1024 and 'lfs' in v}
    fixed=[('duplicate_named','2023-08/2022-06-15/08_23_52'),('duplicate_uncategorized','log_135_2022-6-15-11-24-32'),('named_no_ranges','2018-07-25/sess006/log001')]
    selected=list(fixed);used={allowed[k]['lfs']['oid'] for _,k in fixed}
    def classes(k):return {a['class'] for a in mapping.get(k,{}).get('annotations',[])}
    for role in ('normal_reference','named_range_reference','unmapped_reference'):
        candidates=[]
        for k,v in allowed.items():
            if v['lfs']['oid'] in used:continue
            cs=classes(k)
            good=(cs=={'Normal'}) if role=='normal_reference' else (bool(cs) and not cs&{'Normal','Uncategorized'} and any(a['ranges'] for a in mapping[k]['annotations'])) if role=='named_range_reference' else k not in mapping
            if good:candidates.append(k)
        chosen=min(candidates,key=lambda k:(hashlib.sha256((role+'\0'+k).encode()).hexdigest(),k));selected.append((role,chosen));used.add(allowed[chosen]['lfs']['oid'])
    revision='774a336a1d1d06b248927a35c2ea1f6869e9e1a4';records=[]
    for i,(role,k) in enumerate(selected):
        v=allowed[k];records.append({'index':i,'role':role,'key':k,'path':v['path'],'bytes':v['size'],'sha256':v['lfs']['oid'],'classes':sorted(classes(k)),'range_topics':[g[0] for a in mapping.get(k,{}).get('annotations',[]) for g in a['ranges']],'url':'https://huggingface.co/datasets/aykutkabaoglu/uav-flight-anomaly-dataset/resolve/'+revision+'/'+quote(v['path'],safe='/')})
    assert sum(r['bytes'] for r in records)<=32*1024*1024
    plan={'date':'2026-12-03','revision':revision,'protocol_sha256':sha(ROOT/'00_admin/external_content_qualification_protocol_v0_1.md'),'script_sha256':sha(Path(__file__)),'input_hashes':{str(p.relative_to(ROOT)):sha(p) for p in (treepath,mappath)},'records':records,'bytes_requested':sum(r['bytes'] for r in records),'max_requested_bytes':32*1024*1024,'model_outcomes_inspected':False,'future_cohort_excluded_identities':sorted(used)}
    (OUT/'plan_before_download.json').write_text(json.dumps(plan,indent=2)+'\n',encoding='utf-8');print(json.dumps({'bytes_requested':plan['bytes_requested'],'paths':[{k:r[k] for k in ('role','key','bytes')} for r in records]},indent=2))
if __name__=='__main__':main()
