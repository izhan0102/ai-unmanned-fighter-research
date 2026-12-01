"""Independently recompute the real-case clock data and sensitivity metrics."""
from pathlib import Path
from fractions import Fraction
from decimal import Decimal
import csv,hashlib,json,subprocess,sys,zlib
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'06_experiments/results/elapsed_clock_study_v0_1'


def main():
    config=json.loads((OUT/'config.json').read_text());summary=json.loads((OUT/'summary.json').read_text())
    for name,digest in config['freeze']['sha256'].items():assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest
    with (ROOT/'04_data/idfds_content_audit_v0_1/source_members/lap_032_vehicle_status.csv').open(encoding='utf-8-sig',newline='') as f:
        raw=[r['timestamp'] for r in csv.DictReader(f)]
    ticks=list(map(int,raw));canonical=list(csv.DictReader((OUT/'canonical_clock.csv').open()))
    assert len(ticks)==len(canonical)==summary['accepted_source_points']==555
    expected_digest=hashlib.sha256(('['+','.join('"'+x+'"' for x in raw)+']').encode('ascii')).hexdigest()
    assert expected_digest==config['reference']['expected_sequence_sha256']
    for i,row in enumerate(canonical):
        assert int(row['row'])==i+1 and row['raw_microseconds']==raw[i]
        assert int(row['canonical_nanoseconds'])==ticks[i]*1000
        assert Fraction(row['elapsed_seconds_exact'])==Fraction(ticks[i]-ticks[0],1000000)
    acq=json.loads((ROOT/'04_data/clock_study_source_v0_1/acquisition.json').read_text())
    blob=(ROOT.parent/acq['local_source']).read_bytes()
    assert hashlib.sha256(blob).hexdigest()==acq['sha256'] and f'{zlib.crc32(blob):08x}'=='b84bb504'
    reader=csv.reader(blob.decode('utf-8-sig').splitlines());header=next(reader);assert len(header)==3003
    grouped=[]
    for row in reader:
        assert len(row)==len(header)
        text=row[0];assert text.startswith('1970-01-01 00:00:')
        grouped.append(int(Decimal(text.rsplit(':',1)[1])*1000000000))
    assert len(grouped)==summary['grouped_rows']==555
    expected={}
    for name,values,divisor in [('source_backed_raw_microseconds',ticks,1000000),('actual_grouped_datetime_literals',grouped,1000000000),('controlled_raw_ticks_as_nanoseconds',ticks,1000000000)]:
        duration=Fraction(values[-1]-values[0],divisor);step=Fraction(values[1]-values[0],divisor)
        expected[name]=dict(elapsed_seconds_exact=duration,first_step_seconds_exact=step,
            mean_interval_rate_hz_exact=Fraction(len(values)-1)/duration,first_step_rate_hz_exact=1/step)
    saved=list(csv.DictReader((OUT/'scenario_metrics.csv').open()));assert len(saved)==3
    for row in saved:
        for key,value in expected[row['scenario']].items():assert Fraction(row[key])==value
        assert int(row['points'])==555 and int(row['intervals'])==554 and int(row['nonincreasing_steps'])==0
    assert expected['source_backed_raw_microseconds']['elapsed_seconds_exact']==Fraction(70081,250)
    assert expected['actual_grouped_datetime_literals']['elapsed_seconds_exact']==Fraction(70081,250000)
    for row in summary['ratios']:
        assert Fraction(row['duration_ratio_exact'])==Fraction(1,1000)
        assert Fraction(row['interval_rate_ratio_exact'])==1000
    controls=list(csv.DictReader((OUT/'negative_controls.csv').open()))
    reasons={'wrong_unit_label':'conflicting_unit','wrong_origin':'conflicting_origin','unresolved_grouped_datetime':'noncanonical_uint64_text',
        'changed_payload':'timestamp_payload_mismatch','duplicate_timestamp':'nonincreasing_or_reset_clock','clock_reset':'nonincreasing_or_reset_clock',
        'missing_origin':'missing_origin','wrong_source':'conflicting_source_member'}
    assert len(controls)==8 and {c['case'] for c in controls}==set(reasons)
    assert all(c['actual_result']==c['expected_reason']==reasons[c['case']] and c['matched_expected']=='True' for c in controls)
    tests=subprocess.run([sys.executable,'-m','unittest','test_elapsed_clock_contract_v0_1'],cwd=ROOT/'06_experiments',capture_output=True,text=True)
    assert tests.returncode==0,tests.stderr
    result=dict(date='2026-12-02',passed=True,canonical_rows_checked=555,complete_grouped_rows_checked=555,
        scenario_metrics_checked=3,negative_control_results_checked=8,unit_tests=tests.stderr,
        raw_duration_seconds='280.324',grouped_literal_duration_seconds='0.280324',exact_duration_ratio='1/1000',exact_interval_rate_ratio='1000',
        limits='One known-case development check and authored failures; not empirical error prevalence, reference authentication, independent new-flight validation or novel-method proof.')
    (ROOT/'07_logs/part_39_clock_study_checks.json').write_text(json.dumps(result,indent=2))
    print(json.dumps(result,indent=2))


if __name__=='__main__':main()
