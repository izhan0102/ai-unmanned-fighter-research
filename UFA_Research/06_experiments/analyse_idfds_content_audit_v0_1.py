"""Schema/time-literal analysis; physical unit interpretation remains conditional."""
from pathlib import Path
from datetime import datetime
from decimal import Decimal
import csv,hashlib,json
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'04_data/idfds_content_audit_v0_1'


def literal_ns(value):
    whole,fraction=value.split('.')
    if len(fraction)!=9:raise ValueError('Expected exact nine-digit fraction')
    dt=datetime.strptime(whole,'%Y-%m-%d %H:%M:%S')-datetime(1970,1,1)
    return (dt.days*86400+dt.seconds)*1000000000+int(fraction)


def main():
    data=json.loads((OUT/'audit.json').read_text());summaries=[];topics={};grouped={}
    for item in data['selections']:
        if item.get('error') or not item.get('acquired'):
            raise RuntimeError('Do not hide failed content cases')
        raw=(ROOT/item['local_bytes_path']).read_bytes() if item['kind']=='topic' else (ROOT.parent/item['local_bytes_path']).read_bytes()
        assert hashlib.sha256(raw).hexdigest()==item['sha256']
        if item['kind']=='topic':
            reader=csv.DictReader(raw.decode('utf-8-sig').splitlines());rows=list(reader);times=[int(r['timestamp']) for r in rows]
            topics[item['selection']]=dict(first=times[0],second=times[1],last=times[-1],rows=len(rows))
            summaries.append(dict(kind='topic',selection=item['selection'],columns=len(reader.fieldnames),rows_checked=len(rows),
                first_timestamp=times[0],last_timestamp=times[-1],nonincreasing_timestamp_steps=sum(b<=a for a,b in zip(times,times[1:])),
                full_member_crc_verified=True))
        else:
            complete=raw.decode('utf-8-sig').splitlines()[:-1];reader=csv.DictReader(complete);rows=[r for _,r in zip(range(2),reader)]
            values=[r['timestamp'] for r in rows];ns=[literal_ns(t) for t in values]
            grouped[int(item['selection'])]=dict(values=values,ns=ns)
            summaries.append(dict(kind='grouped',selection=item['selection'],columns=len(reader.fieldnames),rows_checked=len(rows),
                first_timestamp=values[0],last_timestamp=values[-1],nonincreasing_timestamp_steps=int(ns[1]<=ns[0]),full_member_crc_verified=False))
    contrasts=[]
    for n in [32,117,118,119,120]:
        t=topics[f'lap_{n:03d}'];g=grouped[n]
        source_delta=t['second']-t['first'];literal_delta=g['ns'][1]-g['ns'][0]
        contrasts.append(dict(grouped_id=n,topic_first_integer=t['first'],grouped_first_literal_ns=g['ns'][0],
            first_literal_ns_minus_topic_integer=g['ns'][0]-t['first'],topic_first_step_integer=source_delta,
            grouped_first_step_literal_ns=literal_delta,
            topic_step_seconds_if_microseconds=str(Decimal(source_delta)/Decimal(1000000)),
            displayed_datetime_step_seconds=str(Decimal(literal_delta)/Decimal(1000000000)),
            conditional_display_to_topic_seconds_ratio=str(Decimal(literal_delta)/(Decimal(source_delta)*1000))))
    with (OUT/'time_literal_comparisons.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(contrasts[0]));w.writeheader();w.writerows(contrasts)
    summary=dict(date='2026-12-01',selections=summaries,paired_time_cases=len(contrasts),
        status_rows_checked=sum(t['rows'] for t in topics.values()),
        root_and_nested_lap32_bytes_identical=False,
        root_and_nested_lap32_first_timestamps=[topics['lap_032']['first'],topics['lap_005/lap_032']['first']],
        conditional_interpretation='PX4 documentation specifies microseconds for original ULog/topic timestamps. If exported topic integers preserve that convention, literal datetime elapsed seconds are about 1/1000 of topic elapsed seconds in these first-step comparisons. Export/firmware provenance and transformation intent remain unverified. No automatic repair or definitive publisher-error claim.',
        no_utc_flight_date_inferred=True,new_fits=0)
    root=next(i for i in data['selections'] if i['kind']=='topic' and i['selection']=='lap_032')
    nested=next(i for i in data['selections'] if i['kind']=='topic' and i['selection']=='lap_005/lap_032')
    summary['root_and_nested_lap32_bytes_identical']=root['sha256']==nested['sha256']
    (OUT/'analysis_summary.json').write_text(json.dumps(summary,indent=2))
    print(json.dumps(dict(status_rows_checked=summary['status_rows_checked'],paired_time_comparisons=contrasts),indent=2))


if __name__=='__main__':main()
