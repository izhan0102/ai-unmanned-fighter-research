"""Independent byte/CRC, CSV shape and exact time-literal arithmetic checks."""
from pathlib import Path
from collections import Counter
from decimal import Decimal
import csv,hashlib,json,zlib
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'04_data/idfds_content_audit_v0_1'


def main():
    audit=json.loads((OUT/'audit.json').read_text())
    for path,digest in audit['freeze']['sha256'].items():assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==digest
    time_data={};rows_total=0;headers=[]
    assert len(audit['selections'])==12
    for s in audit['selections']:
        assert s['acquired'] and not s.get('error')
        p=(ROOT if s['kind']=='topic' else ROOT.parent)/s['local_bytes_path'];raw=p.read_bytes()
        assert len(raw)==s['bytes'] and hashlib.sha256(raw).hexdigest()==s['sha256']
        if s['kind']=='topic':assert f'{zlib.crc32(raw):08x}'==s['declared_crc32'] and len(raw)==s['declared_member_bytes']
        else:assert len(raw)<=524288 and not s['whole_member_crc_verified']
        lines=raw.decode('utf-8-sig').splitlines()
        if s['kind']=='grouped':lines=lines[:-1]
        reader=csv.reader(lines);header=next(reader);assert header==s['header']
        duplicates=sorted(k for k,v in Counter(header).items() if v>1);assert duplicates==s['duplicate_column_names']
        records=list(reader) if s['kind']=='topic' else [row for _,row in zip(range(2),reader)]
        assert len(records)==s['rows_inspected'] and all(len(row)==len(header) for row in records)
        assert {str(k):v for k,v in Counter(map(len,records)).items()}==s['row_width_counts']
        index=header.index('timestamp');values=[row[index] for row in records]
        if s['kind']=='topic':
            numbers=list(map(int,values));assert all(b>a for a,b in zip(numbers,numbers[1:]));rows_total+=len(records)
            time_data[('topic',s['selection'])]=numbers[:2]
        else:
            # These selected literals use 1970-01-01 at 00:00; no UTC meaning asserted.
            assert all(v.startswith('1970-01-01 00:00:') for v in values)
            numbers=[int(Decimal(v.rsplit(':',1)[1])*1000000000) for v in values]
            time_data[('grouped',int(s['selection']))]=numbers
        headers.append(dict(kind=s['kind'],selection=s['selection'],columns=len(header),rows_checked=len(records)))
    comparisons=list(csv.DictReader((OUT/'time_literal_comparisons.csv').open()))
    assert len(comparisons)==5 and rows_total==3059
    for c in comparisons:
        n=int(c['grouped_id']);t=time_data[('topic',f'lap_{n:03d}')];g=time_data[('grouped',n)]
        td=t[1]-t[0];gd=g[1]-g[0]
        assert int(c['topic_first_integer'])==t[0] and int(c['grouped_first_literal_ns'])==g[0]
        assert int(c['first_literal_ns_minus_topic_integer'])==g[0]-t[0]
        assert int(c['topic_first_step_integer'])==td and int(c['grouped_first_step_literal_ns'])==gd
        assert Decimal(c['topic_step_seconds_if_microseconds'])==Decimal(td)/1000000
        assert Decimal(c['displayed_datetime_step_seconds'])==Decimal(gd)/1000000000
        assert Decimal(c['conditional_display_to_topic_seconds_ratio'])==Decimal(gd)/(Decimal(td)*1000)
    summary=json.loads((OUT/'analysis_summary.json').read_text());assert summary['status_rows_checked']==rows_total
    assert not summary['root_and_nested_lap32_bytes_identical']
    clock=json.loads((ROOT/'07_logs/part_37_clock_source_acquisition.json').read_text())
    for s in clock['sources']:assert hashlib.sha256((ROOT/s['path']).read_bytes()).hexdigest()==s['sha256']
    checks=dict(date='2026-12-02',passed=True,full_topic_member_crcs=6,prefix_hashes_verified=6,
        topic_rows_verified=rows_total,schema_cases=headers,paired_exact_time_comparisons=5,
        unit_interpretation='Conditional on exported topic integers retaining original ULog microseconds; export transform/firmware not independently traced.',
        no_new_models=True,physical_lineage_verified=False)
    (ROOT/'07_logs/part_37_content_checks.json').write_text(json.dumps(checks,indent=2))
    print(json.dumps(checks,indent=2))


if __name__=='__main__':main()
