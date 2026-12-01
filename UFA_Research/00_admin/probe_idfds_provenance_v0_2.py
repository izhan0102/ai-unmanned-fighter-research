"""Bounded source-identifier/time-field probe; no model or aircraft implementation."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import csv,hashlib,io,json,re,time,urllib.request,zipfile
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'04_data/idfds_provenance_probe_v0_2'
CACHE=ROOT.parent/'.local_runtime/idfds_provenance_cache'


class CachedRanges(io.RawIOBase):
    def __init__(self,file):
        self.file=file;self.position=0;self.size=file['size'];self.requests=[]
    def readable(self):return True
    def seekable(self):return True
    def tell(self):return self.position
    def seek(self,offset,whence=0):
        self.position=offset if whence==0 else self.position+offset if whence==1 else self.size+offset
        if self.position<0:raise ValueError('Negative seek')
        return self.position
    def read(self,n=-1):
        if n<0:n=self.size-self.position
        n=min(n,self.size-self.position)
        if n<=0:return b''
        if n>4000000:raise ValueError('Range exceeds 4 MB cap')
        start=self.position;end=start+n-1
        key=hashlib.sha256((self.file['checksum']+f':{start}:{end}').encode()).hexdigest()
        path=CACHE/(key+'.bin');errors=[];cached=path.exists()
        if cached:data=path.read_bytes()
        else:
            for attempt in range(3):
                try:
                    req=urllib.request.Request(self.file['links']['self'],headers={'Range':f'bytes={start}-{end}','User-Agent':'Academic public metadata provenance probe'})
                    with urllib.request.urlopen(req,timeout=35) as response:
                        if response.status!=206:raise ValueError(f'Unexpected status {response.status}; body not downloaded')
                        if response.headers.get('Content-Range')!=f'bytes {start}-{end}/{self.size}':raise ValueError('Content-Range mismatch')
                        data=response.read(n+1)
                    if len(data)!=n:raise ValueError('Range length mismatch')
                    CACHE.mkdir(parents=True,exist_ok=True);path.write_bytes(data);break
                except Exception as error:
                    errors.append(f'{type(error).__name__}: {error}')
            else:
                self.requests.append(dict(start=start,end=end,errors=errors,success=False))
                raise RuntimeError(str(errors))
        assert len(data)==n
        self.requests.append(dict(start=start,end=end,bytes=n,cache_hit=cached,sha256=hashlib.sha256(data).hexdigest(),errors=errors,success=True))
        self.position+=n;return data


def inspect(file):
    remote=CachedRanges(file);results=[];docs=[]
    try:
        with zipfile.ZipFile(remote) as z:
            if file['key'].startswith('Speedybee'):
                selected=[i for i in z.infolist() if i.filename.lower().endswith('/readme.txt')]
                for item in selected:
                    assert item.file_size<20000
                    raw=z.read(item);p=OUT/'speedybee_additional_readme_original.txt';p.write_bytes(raw)
                    docs.append(dict(member=item.filename,path=str(p.relative_to(ROOT)),sha256=hashlib.sha256(raw).hexdigest(),crc_verified=True))
            else:
                allnames=z.namelist()
                for number in (1,2,60,61,117,120):
                    matches=[name for name in allnames if '/Grouped flights/' in name and re.search(rf'/vuelo_0*{number}_sync\.csv$',name)]
                    if len(matches)!=1:
                        results.append(dict(selected_number=number,error=f'Expected one matching path, got {len(matches)}'));continue
                    name=matches[0];info=z.getinfo(name)
                    with z.open(info) as stream:raw=stream.read(32768)
                    local=CACHE/f'grouped_{number:03d}_prefix.bin';local.parent.mkdir(parents=True,exist_ok=True);local.write_bytes(raw)
                    decoded=raw.decode('utf-8-sig');lines=decoded.splitlines()
                    # The possibly incomplete final line is excluded.
                    reader=csv.DictReader(lines[:-1]);first=[]
                    for index,row in enumerate(reader):
                        if index>=2:break
                        first.append({k:v for k,v in row.items() if k and re.search('time|date|source|log|flight|lap',k,re.I)})
                    results.append(dict(selected_number=number,member=name,prefix_bytes=len(raw),prefix_sha256=hashlib.sha256(raw).hexdigest(),
                        local_prefix=str(local.relative_to(ROOT.parent)),whole_member_crc_verified=False,
                        columns=reader.fieldnames,first_two_identifier_time_rows=first,
                        note='Prefix contains numeric telemetry; only header and identifier/time fields analysed.'))
        result=dict(archive=file['key'],acquired=True,selected_members=results,documents=docs)
    except Exception as error:result=dict(archive=file['key'],acquired=False,selected_members=results,documents=docs,error=f'{type(error).__name__}: {error}')
    result['ranges']=remote.requests
    return result


if __name__=='__main__':
    if OUT.exists():raise RuntimeError('Refusing probe evidence overwrite')
    OUT.mkdir(parents=True)
    files=json.loads((ROOT/'01_sources/artifact_metadata/S21_fixedwing_record.json').read_text())['files']
    with ThreadPoolExecutor(max_workers=2) as pool:rows=list(pool.map(inspect,files))
    result=dict(date='2026-12-01',source_record=16992976,protocol_sha256=hashlib.sha256((ROOT/'00_admin/idfds_provenance_probe_protocol_v0_1.md').read_bytes()).hexdigest(),
        script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),archives=rows,new_models_fitted=0,limits='Six-file prefix probe; whole archives unverified. No sample independence or recording groups inferred without explicit evidence.')
    (OUT/'probe.json').write_text(json.dumps(result,indent=2))
    print(json.dumps({'archives':[{'name':r['archive'],'acquired':r['acquired'],'selected':len(r['selected_members']),'error':r.get('error')} for r in rows]},indent=2))
