"""Read public ZIP directory metadata only, with bounded HTTP Range requests."""
from concurrent.futures import ThreadPoolExecutor
from collections import Counter
from pathlib import Path
import csv,hashlib,io,json,urllib.request,zipfile
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'04_data/aircraft_candidate_audit_v0_1'


class RemoteMetadata(io.RawIOBase):
    def __init__(self,url,size):
        self.url=url;self.size=size;self.position=0;self.requests=[]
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
        if n>4_000_000:raise ValueError('Directory request exceeds 4 MB cap')
        start=self.position;end=start+n-1
        req=urllib.request.Request(self.url,headers={'Range':f'bytes={start}-{end}','User-Agent':'Academic public archive metadata audit'})
        with urllib.request.urlopen(req,timeout=25) as response:
            if response.status!=206:raise ValueError(f'Server did not honor Range: HTTP {response.status}; body not downloaded')
            content_range=response.headers.get('Content-Range')
            if content_range!=f'bytes {start}-{end}/{self.size}':raise ValueError(f'Unexpected Content-Range {content_range}')
            data=response.read(n+1)
        if len(data)!=n:raise ValueError('Range byte count mismatch')
        self.requests.append(dict(start=start,end=end,bytes=len(data),sha256=hashlib.sha256(data).hexdigest()))
        self.position+=n;return data


def inspect(file):
    remote=RemoteMetadata(file['links']['self'],file['size'])
    result=dict(name=file['key'],declared_zip_bytes=file['size'],declared_checksum=file['checksum'],
        checksum_verified=False,source_url=file['links']['self'],flight_values_loaded=False)
    try:
        with zipfile.ZipFile(remote) as z:entries=z.infolist()
        target=OUT/('speedybee_directory.csv' if file['key'].startswith('Speedybee') else 'pixhawk_directory.csv')
        with target.open('w',newline='',encoding='utf-8') as f:
            w=csv.writer(f);w.writerow(['path','is_directory','declared_uncompressed_bytes','declared_compressed_bytes','declared_crc32'])
            for e in entries:w.writerow([e.filename,e.is_dir(),e.file_size,e.compress_size,f'{e.CRC:08x}'])
        result.update(directory_read=True,entries=len(entries),files=sum(not e.is_dir() for e in entries),
            declared_uncompressed_bytes=sum(e.file_size for e in entries),
            suffix_counts=dict(Counter(Path(e.filename).suffix.lower() or '[none]' for e in entries if not e.is_dir())),
            directory_inventory=str(target.relative_to(ROOT)))
    except Exception as error:result.update(directory_read=False,error=f'{type(error).__name__}: {error}')
    result['http_ranges']=remote.requests;result['downloaded_directory_bytes']=sum(r['bytes'] for r in remote.requests)
    return result


if __name__=='__main__':
    if OUT.exists():raise RuntimeError('Refusing candidate audit overwrite')
    OUT.mkdir()
    source=json.loads((ROOT/'01_sources/artifact_metadata/S21_fixedwing_record.json').read_text())
    with ThreadPoolExecutor(max_workers=2) as pool:results=list(pool.map(inspect,source['files']))
    report=dict(date='2026-12-01',record_id=source['id'],record_access=source['metadata']['access_right'],
        declared_license=source['metadata']['license'],archives=results,
        limits='Directory metadata only. No archive-wide checksum or member CRC verified; no numerical flight data loaded. No hardware RAM benchmark or novel method claimed.')
    (ROOT/'07_logs/part_35_remote_directory_audit.json').write_text(json.dumps(report,indent=2))
    print(json.dumps(report,indent=2))
