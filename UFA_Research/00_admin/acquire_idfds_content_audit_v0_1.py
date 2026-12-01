"""Bounded public data-quality audit, with full-path member identities."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import csv,hashlib,io,json,re,zipfile
from probe_idfds_provenance_v0_2 import ROOT,CachedRanges,CACHE
OUT=ROOT/'04_data/idfds_content_audit_v0_1'


def inspect(selection,file):
    remote=CachedRanges(file);kind,key=selection
    result=dict(kind=kind,selection=key)
    try:
        with zipfile.ZipFile(remote) as z:
            if kind=='topic':
                parent='Holybro Pixhawk/processed/UnGrouped flights/'+key+'/'
                matches=[i for i in z.infolist() if i.filename.startswith(parent) and '/' not in i.filename[len(parent):] and i.filename.endswith('_vehicle_status_0.csv')]
            else:
                matches=[i for i in z.infolist() if '/Grouped flights/' in i.filename and re.search(rf'/vuelo_0*{key}_sync\.csv$',i.filename)]
            if len(matches)!=1:raise ValueError(f'Expected one exact member, got {len(matches)}')
            info=matches[0];result.update(member=info.filename,declared_member_bytes=info.file_size,declared_crc32=f'{info.CRC:08x}')
            if kind=='topic':
                if info.file_size>2097152:raise ValueError('Topic member exceeds 2 MiB cap')
                raw=z.read(info)
                target=OUT/'source_members'/(key.replace('/','__')+'_vehicle_status.csv')
                target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(raw)
                result.update(local_bytes_path=str(target.relative_to(ROOT)),whole_member_crc_verified=True)
            else:
                with z.open(info) as stream:raw=stream.read(524288)
                target=CACHE/f'part37_grouped_{int(key):03d}_prefix.bin';target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(raw)
                result.update(local_bytes_path=str(target.relative_to(ROOT.parent)),whole_member_crc_verified=False)
            result.update(acquired=True,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
            # Numeric features/state fields are not used for modelling or interpreted.
            decoded=raw.decode('utf-8-sig');lines=decoded.splitlines()
            complete=lines if kind=='topic' or raw.endswith((b'\n',b'\r')) else lines[:-1]
            reader=csv.reader(complete);header=next(reader,None)
            result.update(header=header,header_complete=header is not None,duplicate_column_names=[] if header is None else sorted({k for k in header if header.count(k)>1}))
            if header is not None:
                records=list(reader) if kind=='topic' else [row for _,row in zip(range(2),reader)]
                time_indices=[i for i,k in enumerate(header) if re.search(r'time|date|source|log|flight|lap',k,re.I)]
                # Preserve lists because duplicate column names must not be collapsed.
                result['time_fields']=[dict(index=i,name=header[i],first_values=[row[i] if len(row)>i else None for row in records[:2]],
                    last_value=records[-1][i] if kind=='topic' and records and len(records[-1])>i else None) for i in time_indices]
                result['rows_inspected']=len(records)
                result['row_width_counts']={str(n):sum(len(row)==n for row in records) for n in sorted({len(row) for row in records})}
    except Exception as error:result.update(acquired=result.get('acquired',False),error=f'{type(error).__name__}: {error}')
    result['ranges']=remote.requests
    return result


if __name__=='__main__':
    if OUT.exists():raise RuntimeError('Refusing content-audit overwrite')
    freeze=json.loads((ROOT/'00_admin/idfds_content_audit_freeze_v0_1.json').read_text())
    for name,digest in freeze['sha256'].items():assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest
    file=next(f for f in json.loads((ROOT/'01_sources/artifact_metadata/S21_fixedwing_record.json').read_text())['files'] if f['key']=='Holybro Pixhawk.zip')
    selections=[('topic',p) for p in ['lap_032','lap_005/lap_032','lap_117','lap_118','lap_119','lap_120']]+[('grouped',n) for n in [1,32,117,118,119,120]]
    OUT.mkdir(parents=True)
    with ThreadPoolExecutor(max_workers=2) as pool:rows=list(pool.map(lambda s:inspect(s,file),selections))
    result=dict(date='2026-12-01',freeze=freeze,selections=rows,new_fits=0,
        limits='Topic values accessed but only schema/time fields analysed; no prediction targets, state codes or flight capability evaluated. Whole archives unverified.')
    (OUT/'audit.json').write_text(json.dumps(result,indent=2))
    print(json.dumps([dict(kind=r['kind'],selection=r['selection'],acquired=r['acquired'],header_columns=len(r.get('header') or []),error=r.get('error')) for r in rows],indent=2))
