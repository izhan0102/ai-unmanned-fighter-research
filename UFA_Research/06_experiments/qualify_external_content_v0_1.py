"""Read only raw-log schema and quality counts; never produce predictors or scores."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,importlib.metadata,inspect,json,sys
ROOT=Path(__file__).resolve().parents[1];LOCAL=ROOT.parent/'.local_runtime/external_qualification_v0_1';OUT=ROOT/'04_data/external_qualification_v0_1'
sys.path.insert(0,str(ROOT.parent/'.local_runtime/annotation_replay_deps'));sys.path.insert(0,str(ROOT.parent/'.local_runtime/external_qualification_deps'))
import numpy as np
import pyulog
FIELDS=[f'{name}[{i}]' for name in ('gyro_rad','accelerometer_m_s2') for i in range(3)]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    assert not (OUT/'result.json').exists()
    plan=json.loads((OUT/'plan_before_download.json').read_text());acq=json.loads((LOCAL/'acquisition.json').read_text(encoding='utf-8-sig'))
    assert sha(OUT/'plan_before_download.json')==acq['plan_sha256']
    assert np.__version__=='2.2.6' and importlib.metadata.version('pyulog')=='1.4.0'
    assert sha(LOCAL/acq['wheel']['filename'])==acq['wheel']['sha256']
    config={'recorded_utc':datetime.now(timezone.utc).isoformat(),'plan_sha256':sha(OUT/'plan_before_download.json'),'script_sha256':sha(Path(__file__)),'parser_module_sha256':sha(Path(pyulog.__file__).with_name('core.py')),'parser_version':importlib.metadata.version('pyulog'),'numpy_version':np.__version__,'parser_interface':str(inspect.signature(pyulog.ULog)),'filtered_topics':['sensor_combined','vehicle_local_position','vehicle_status'],'disable_str_exceptions':False,'minimum_finite_joint_rows_for_future_features':256,'wheel':acq['wheel']}
    (OUT/'config_before_parse.json').write_text(json.dumps(config,indent=2)+'\n',encoding='utf-8')
    records=[]
    for row in plan['records']:
        path=LOCAL/f"pilot_{row['index']}.ulg";assert path.stat().st_size==row['bytes'] and sha(path)==row['sha256']
        with path.open('rb') as f:assert f.read(7)==b'ULog\x01\x12\x35'
        record={k:row[k] for k in ('index','role','key','sha256','bytes','classes')}
        try:
            log=pyulog.ULog(str(path),message_name_filter_list=config['filtered_topics'],disable_str_exceptions=False)
            topics=[{'name':d.name,'multi_id':d.multi_id,'rows':len(d.data.get('timestamp',[])),'fields':sorted(d.data)} for d in log.data_list]
            sensor=next((d for d in log.data_list if d.name=='sensor_combined' and d.multi_id==0),None)
            has=sensor is not None and all(f in sensor.data for f in FIELDS+['timestamp'])
            quality=None
            if has:
                times=sensor.data['timestamp'];finite=np.ones(len(times),dtype=bool)
                for field in FIELDS:finite &= np.isfinite(sensor.data[field])
                ordered=bool(np.all(times[1:]>times[:-1]))
                quality={'rows':len(times),'joint_finite_rows':int(finite.sum()),'strictly_increasing_timestamps':ordered,'timestamp_min':int(times.min()) if len(times) else None,'timestamp_max':int(times.max()) if len(times) else None,'fields_present':FIELDS}
            record.update({'parse_success':True,'file_corruption_flag':bool(log.file_corruption),'start_timestamp':int(log.start_timestamp),'last_timestamp':int(log.last_timestamp),'topics':topics,'required_sensor_schema':has,'quality':quality,'future_norm_summary_schema_eligible':bool(has and quality['joint_finite_rows']>=256 and quality['strictly_increasing_timestamps'] and not log.file_corruption)})
        except Exception as e:record.update({'parse_success':False,'error':type(e).__name__+': '+str(e),'future_norm_summary_schema_eligible':False})
        records.append(record)
    a,b=records[:2];assert a['sha256']==b['sha256'] and (LOCAL/'pilot_0.ulg').read_bytes()==(LOCAL/'pilot_1.ulg').read_bytes()
    result={'date':'2026-12-03','paths_checked':len(records),'unique_content_identities':len({r['sha256'] for r in records}),'raw_bytes_verified':sum(r['bytes'] for r in records),'all_planned_paths_acquired':True,'all_planned_paths_parse':all(r['parse_success'] for r in records),'schema_eligible_paths':sum(r['future_norm_summary_schema_eligible'] for r in records),'duplicate_alias_bytes_equal':True,'duplicate_metadata_class_sets_differ':a['classes']!=b['classes'],'qualification':'CONDITIONAL_FOR_RECORDING_LEVEL_ANNOTATED_CLASS_STUDY' if all(r['future_norm_summary_schema_eligible'] for r in records) else 'CONTENT_GATE_INCOMPLETE_OR_FAILED','onset_replication_qualified':False,'physical_ground_truth_qualified':False,'future_cohort_requires_per_object_checks':True,'new_model_fits':0,'predictive_metrics_computed':False,'feature_aggregates_computed':False,'pilot_identities_excluded_from_future_cohort':plan['future_cohort_excluded_identities'],'scope':'Five unique pilot contents across six paths; schema availability does not certify the entire source or physical state-estimation truth.'}
    for name,data in [('content_records.json',records),('result.json',result),('acquisition_record.json',acq)]: (OUT/name).write_text(json.dumps(data,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result,indent=2))
if __name__=='__main__':main()
