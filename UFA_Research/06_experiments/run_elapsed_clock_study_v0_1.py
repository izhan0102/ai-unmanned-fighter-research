"""Offline raw-backed contract validation and exact time sensitivity calculations."""
from pathlib import Path
from fractions import Fraction
import csv,hashlib,json
from elapsed_clock_contract_v0_1 import ClockReference,ClockContractError,ingest_elapsed_clock,tick_sequence_sha256
from analyse_idfds_content_audit_v0_1 import literal_ns
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'06_experiments/results/elapsed_clock_study_v0_1'


def summary(label,ticks,units_per_second,interpretation):
    n=len(ticks)
    if n<2 or ticks[-1]<=ticks[0]:raise ValueError('Undefined duration or rate; do not repair')
    duration=Fraction(ticks[-1]-ticks[0],units_per_second)
    step=Fraction(ticks[1]-ticks[0],units_per_second)
    return dict(scenario=label,points=n,intervals=n-1,elapsed_seconds_exact=str(duration),
        first_step_seconds_exact=str(step),mean_interval_rate_hz_exact=str(Fraction(n-1)/duration),
        first_step_rate_hz_exact=str(1/step),nonincreasing_steps=sum(b<=a for a,b in zip(ticks,ticks[1:])),
        interpretation=interpretation)


def main():
    if OUT.exists():raise RuntimeError('Refusing clock-study overwrite')
    freeze=json.loads((ROOT/'00_admin/elapsed_clock_study_freeze_v0_1.json').read_text())
    for name,digest in freeze['sha256'].items():assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest
    proof=json.loads((ROOT/'07_logs/part_38_raw_clock_checks.json').read_text());assert proof['passed']
    extra=proof['additional_complete_csv_timestamp_check'];assert extra['contiguous']
    raw_result=json.loads((ROOT/'04_data/ulog_full_member_v0_1/result.json').read_text())
    raw_meta=json.loads((ROOT/'04_data/ulog_full_member_v0_1/parsed_timestamp_metadata.json').read_text())
    start=extra['start_indices'][0]
    raw_ticks=[r['timestamp_integer'] for r in raw_meta['vehicle_status_timestamps'][start:start+extra['rows']]]
    with (ROOT/'04_data/idfds_content_audit_v0_1/source_members/lap_032_vehicle_status.csv').open(newline='',encoding='utf-8-sig') as f:
        values=[r['timestamp'] for r in csv.DictReader(f)]
    assert list(map(int,values))==raw_ticks
    proof_hash=hashlib.sha256((ROOT/'07_logs/part_38_raw_clock_checks.json').read_bytes()).hexdigest()
    reference=ClockReference(raw_result['member'],raw_result['sha256'],proof_hash,expected_sequence_sha256=tick_sequence_sha256(map(str,raw_ticks)))
    declared=dict(unit='us',origin='system_start',representation='uint64_decimal',source_member=reference.source_member,source_sha256=reference.source_sha256)
    series=ingest_elapsed_clock(values,declared=declared,reference=reference)
    assert list(series.raw_microseconds)==raw_ticks and all(a*1000==b for a,b in zip(raw_ticks,series.canonical_nanoseconds))
    acquisition=json.loads((ROOT/'04_data/clock_study_source_v0_1/acquisition.json').read_text());assert acquisition['acquired']
    grouped_path=ROOT.parent/acquisition['local_source'];grouped_bytes=grouped_path.read_bytes()
    assert hashlib.sha256(grouped_bytes).hexdigest()==acquisition['sha256']
    reader=csv.reader(grouped_bytes.decode('utf-8-sig').splitlines());header=next(reader);index=header.index('timestamp');literal_values=[]
    for row in reader:
        if len(row)!=len(header):raise ValueError('Grouped row-width mismatch; no row dropped')
        literal_values.append(row[index])
    grouped_ticks=[literal_ns(value) for value in literal_values]
    controls=[]
    def control(name,source,changed,metadata,reason):
        try:ingest_elapsed_clock(changed,declared=metadata,reference=reference);actual='accepted'
        except ClockContractError as error:actual=error.reason
        controls.append(dict(case=name,input_source=source,expected_reason=reason,actual_result=actual,matched_expected=actual==reason))
    d=dict(declared);d['unit']='ns';control('wrong_unit_label','synthetic declaration on actual topic',values,d,'conflicting_unit')
    d=dict(declared);d['origin']='utc';control('wrong_origin','synthetic declaration on actual topic',values,d,'conflicting_origin')
    control('unresolved_grouped_datetime','actual complete grouped main timestamp strings',literal_values,declared,'noncanonical_uint64_text')
    changed=list(values);changed[-1]=str(int(changed[-1])+1);control('changed_payload','synthetic one-tick change',changed,declared,'timestamp_payload_mismatch')
    changed=list(values);changed[1]=changed[0];control('duplicate_timestamp','synthetic duplicate',changed,declared,'nonincreasing_or_reset_clock')
    changed=list(values);changed[2]='0';control('clock_reset','synthetic reset',changed,declared,'nonincreasing_or_reset_clock')
    d=dict(declared);del d['origin'];control('missing_origin','synthetic missing declaration',values,d,'missing_origin')
    d=dict(declared);d['source_member']='different_or_unverified.ulg';control('wrong_source','synthetic source identity',values,d,'conflicting_source_member')
    assert all(c['matched_expected'] for c in controls)
    scenarios=[summary('source_backed_raw_microseconds',raw_ticks,1000000,'Original raw-backed units; not UTC.'),
        summary('actual_grouped_datetime_literals',grouped_ticks,1000000000,'Literal calendar spacing only; intended export interpretation unresolved.'),
        summary('controlled_raw_ticks_as_nanoseconds',raw_ticks,1000000000,'Deterministic wrong-unit sensitivity scenario; not another physical recording.')]
    OUT.mkdir(parents=True)
    (OUT/'config.json').write_text(json.dumps(dict(date='2026-12-02',freeze=freeze,reference=reference.__dict__,declaration=declared,
        new_models_fitted=0,limits='Known one-case development verification, not an independent benchmark or new conversion method.'),indent=2))
    row_data=[dict(row=i+1,raw_microseconds=str(t),canonical_nanoseconds=str(ns),elapsed_seconds_exact=str(Fraction(t-raw_ticks[0],1000000))) for i,(t,ns) in enumerate(zip(raw_ticks,series.canonical_nanoseconds))]
    for name,records in [('canonical_clock.csv',row_data),('negative_controls.csv',controls),('scenario_metrics.csv',scenarios)]:
        with (OUT/name).open('w',newline='',encoding='utf-8') as f:
            w=csv.DictWriter(f,fieldnames=list(records[0]));w.writeheader();w.writerows(records)
    ratios=[]
    base=scenarios[0]
    for scenario in scenarios[1:]:
        ratios.append(dict(scenario=scenario['scenario'],duration_ratio_exact=str(Fraction(scenario['elapsed_seconds_exact'])/Fraction(base['elapsed_seconds_exact'])),
            interval_rate_ratio_exact=str(Fraction(scenario['mean_interval_rate_hz_exact'])/Fraction(base['mean_interval_rate_hz_exact']))))
    result=dict(date='2026-12-02',accepted_source_points=len(values),canonical_rows=len(row_data),negative_controls=len(controls),
        expected_negative_controls_rejected=sum(c['matched_expected'] for c in controls),grouped_rows=len(grouped_ticks),grouped_columns=len(header),
        scenarios=scenarios,ratios=ratios,new_models_fitted=0,automatic_repairs=0,
        limits='Trusted reference metadata and timestamp-series binding only; no reference authentication, all-channel accuracy, exporter intent, physical-flight independence or publication novelty established.')
    (OUT/'summary.json').write_text(json.dumps(result,indent=2))
    print(json.dumps(result,indent=2))


if __name__=='__main__':main()
