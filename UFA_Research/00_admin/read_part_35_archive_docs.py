"""Acquire only small README members from the public fixed-wing archives."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import hashlib,json,zipfile
from inspect_part_35_remote_archives import ROOT,RemoteMetadata


def read_docs_once(file):
    remote=RemoteMetadata(file['links']['self'],file['size'])
    docs=[]
    with zipfile.ZipFile(remote) as z:
        for item in z.infolist():
            if not item.filename.lower().endswith('.md'):continue
            if item.file_size>200000:raise ValueError('Documentation size cap exceeded')
            raw=z.read(item)
            name='S21_speedybee_readme_original.txt' if file['key'].startswith('Speedybee') else 'S21_pixhawk_readme_original.txt'
            target=ROOT/'02_extractions'/name
            if target.exists():raise RuntimeError('Refusing documentation overwrite')
            target.write_bytes(raw)
            docs.append(dict(archive=file['key'],member=item.filename,path=str(target.relative_to(ROOT)),
                bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),member_crc_checked_by_zipfile=True))
    return dict(archive=file['key'],docs=docs,ranges=remote.requests,flight_values_loaded=False)


def read_docs(file):
    errors=[]
    for attempt in range(2):
        try:
            result=read_docs_once(file)
            result['prior_attempt_errors']=errors
            return result
        except Exception as error:
            errors.append(f'{type(error).__name__}: {error}')
    return dict(archive=file['key'],docs=[],errors=errors,acquired=False,flight_values_loaded=False)


if __name__=='__main__':
    if (ROOT/'07_logs/part_35_archive_documentation.json').exists():raise RuntimeError('Refusing documentation-log overwrite')
    metadata=json.loads((ROOT/'01_sources/artifact_metadata/S21_fixedwing_record.json').read_text())
    with ThreadPoolExecutor(max_workers=2) as pool:rows=list(pool.map(read_docs,metadata['files']))
    (ROOT/'07_logs/part_35_archive_documentation.json').write_text(json.dumps(dict(date='2026-12-01',archives=rows,
        limits='README member CRCs checked; complete archive checksums unverified, no numeric flight logs read.'),indent=2))
    print(json.dumps(rows,indent=2))
