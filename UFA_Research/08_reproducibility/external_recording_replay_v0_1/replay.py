"""Standard-library replay of saved offline UAV recording-model artifacts; no fits."""
from pathlib import Path
from fractions import Fraction
import argparse,hashlib,json,math,statistics,sys

def require(condition,message):
    if not condition:raise ValueError(message)

def load(path):return json.loads(path.read_text(encoding='utf-8-sig'))
def close(a,b,what):require(math.isclose(a,b,rel_tol=2e-11,abs_tol=2e-12),what)
def metric(rows):
    positives=sum(r['label'] for r in rows);negatives=len(rows)-positives
    require(positives>0 and negatives>0,'Metric requires both classes')
    ap=Fraction(0)
    for value in sorted({r['score'] for r in rows},reverse=True):
        at=[r for r in rows if r['score']==value];above=[r for r in rows if r['score']>=value]
        ap+=Fraction(sum(r['label'] for r in at),positives)*Fraction(sum(r['label'] for r in above),len(above))
    positive=[r['score'] for r in rows if r['label']];negative=[r['score'] for r in rows if not r['label']]
    auc=Fraction(sum(2*(a>b)+(a==b) for a in positive for b in negative),2*positives*negatives)
    return {'ap':float(ap),'auc':float(auc),'constant_score_ap':positives/len(rows),'n':len(rows),'positives':positives,'negatives':negatives}

def replay(root):
    manifest=load(root/'manifest.json')
    for row in manifest['files']:
        p=root/row['path'];require(p.resolve().is_relative_to(root.resolve()),'Manifest path escapes package')
        require(p.is_file() and p.stat().st_size==row['bytes'] and hashlib.sha256(p.read_bytes()).hexdigest()==row['sha256'],'Integrity mismatch: '+row['path'])
    required={'replay.py','feature_records.json','cohort.json','admission.json','admission_before_fits.json','predictions.json','fold_metrics.json','deletions.json','expected_result.json','provenance.json','README.md','protocol.md'}|{f'model_fold_{f}_{a}.json' for f in range(3) for a in ('Q','U','W')}
    require(required<={r['path'] for r in manifest['files']},'Unbound analytical input')
    for y,s,ap,auc in [([1,1,0,0],[4,3,2,1],Fraction(1),Fraction(1)),([1,0,1],[3,2,1],Fraction(5,6),Fraction(1,2)),([1,0,1],[1,1,1],Fraction(2,3),Fraction(1,2)),([1,0,1,0],[3,3,2,1],Fraction(7,12),Fraction(5,8))]:
        observed=metric([{'label':v,'score':w} for v,w in zip(y,s)])
        close(observed['ap'],float(ap),'AP fixture');close(observed['auc'],float(auc),'AUC fixture')
    data=load(root/'feature_records.json');rows=data['records'];cohort=load(root/'cohort.json');quality=load(root/'admission.json');admission=load(root/'admission_before_fits.json')
    require(len(data['feature_names'])==8 and len(rows)==107 and len(cohort)==len(quality)==113,'Cohort dimensions')
    byid={r['identity']:r for r in rows};source={r['identity']:r for r in cohort}
    require(len(byid)==len(rows) and len(source)==len(cohort),'Repeated content identity')
    require({r['identity'] for r in quality}==set(source) and {r['identity'] for r in quality if r['eligible']}==set(byid),'Admission membership')
    for r in rows:
        require(len(r['features'])==8 and all(math.isfinite(v) for v in r['features']),'Nonfinite or wrong-width features')
        require(all(r[k]==source[r['identity']][k] for k in source[r['identity']]),'Changed frozen record metadata')
    for r in quality:
        require(r['joint_finite_rows']==r['sensor_rows'] and r['strictly_increasing_timestamps'],'Recorded sensor quality differs from archived study')
        require(r['eligible']==(r['joint_finite_rows']>=256),'Recorded admission rule')
    labelled=[r for r in rows if r['label_state']=='labelled'];unknown=[r for r in rows if r['label_state']=='unannotated']
    require(len(labelled)==64 and sum(r['label']==1 for r in labelled)==21 and len(unknown)==43,'Labelled population')
    for r in labelled:require(r['label'] in (0,1),'Nonbinary source label')
    for r in unknown:require(r['label'] is None,'Unknown used as source truth')
    preds=load(root/'predictions.json');saved_metrics=load(root/'fold_metrics.json');expected=load(root/'expected_result.json')
    require(len(preds)==192 and len(saved_metrics)==9,'Prediction/metric coverage')
    pred_by_key={(r['fold'],r['arm'],r['identity']):r for r in preds};require(len(pred_by_key)==len(preds),'Duplicate prediction key')
    require(all(math.isfinite(r['score']) for r in preds),'Nonfinite saved score')
    max_prediction_error=0.;max_gradient=0.;verified_metrics=[];mass_checks=[]
    for f in range(3):
        train=[r for r in labelled if r['fold']!=f];test=[r for r in labelled if r['fold']==f];extra=[r for r in unknown if r['fold']!=f]
        require(not {r['group'] for r in test}&{r['group'] for r in train+extra},'Held-out group leakage')
        require(not {d for r in test for d in r['dates']}&{d for r in train+extra for d in r['dates']},'Held-out calendar date leakage')
        require(not {r['identity'] for r in test}&{r['identity'] for r in train+extra},'Held-out identity leakage')
        require(sum(r['label']==0 for r in test)>=2 and sum(r['label']==1 for r in test)>=2 and extra,'Fold class/unknown gate')
        membership=admission['folds'][f]
        require(membership['test_ids']==[r['identity'] for r in test] and membership['labelled_train_ids']==[r['identity'] for r in train] and membership['unknown_train_ids']==[r['identity'] for r in extra],'Frozen arm membership')
        n0=sum(r['label']==0 for r in train);masses={}
        for arm in ('Q','U','W'):
            saved=load(root/f'model_fold_{f}_{arm}.json');model=saved['parameters'];members=train+extra if arm=='U' else train
            require(saved['fold']==f and saved['arm']==arm and model['lambda']==1,'Frozen model identity/objective')
            require(saved['training_ids']==[r['identity'] for r in members] and model['training_rows']==len(members),'Training identities')
            labels=[r['label'] if r['label_state']=='labelled' else 0 for r in members]
            weights=[(n0+len(extra))/n0 if arm=='W' and v==0 else 1. for v in labels]
            require(saved['assigned_training_labels']==labels and saved['training_weights']==weights,'Training labels or weights')
            for j in range(8):
                values=[r['features'][j] for r in train];mean=math.fsum(values)/len(values);scale=math.sqrt(math.fsum((v-mean)**2 for v in values)/len(values));scale=scale if scale>1e-12 else 1.
                close(model['medians'][j],statistics.median(values),'Training-only median');close(model['means'][j],mean,'Training-only mean');close(model['scales'][j],scale,'Training-only scale')
            theta=[model['intercept']]+model['beta'];require(len(theta)==9 and all(math.isfinite(v) for v in theta),'Parameter shape/finite values')
            design=[[1.]+[(x-mu)/sd for x,mu,sd in zip(r['features'],model['means'],model['scales'])] for r in members]
            errors=[math.fsum(t*x for t,x in zip(theta,d))-y for d,y in zip(design,labels)];mass=math.fsum(weights);positive_mass=math.fsum(w*y for w,y in zip(weights,labels))
            gradient=max(abs(math.fsum(w*e*d[j] for w,e,d in zip(weights,errors,design))/mass+(theta[j] if j else 0.)) for j in range(9))
            require(gradient<1e-10,'Saved parameters violate normal equations');max_gradient=max(max_gradient,gradient)
            objective=math.fsum(w*e*e for w,e in zip(weights,errors))/(2*mass)+math.fsum(t*t for t in theta[1:])/2
            close(objective,model['objective'],'Weighted objective');close(mass,model['weight_mass'],'Weight mass');close(positive_mass,model['positive_weight_mass'],'Positive mass');masses[arm]=(mass,positive_mass)
            require({r['identity'] for r in preds if r['fold']==f and r['arm']==arm}=={r['identity'] for r in test},'Held-out prediction identities')
            for r in test:
                d=[1.]+[(x-mu)/sd for x,mu,sd in zip(r['features'],model['means'],model['scales'])];value=math.fsum(t*x for t,x in zip(theta,d));saved_score=pred_by_key[(f,arm,r['identity'])]
                require(saved_score['label']==r['label'] and saved_score['group']==r['group'],'Prediction label/group')
                close(value,saved_score['score'],'Saved-parameter prediction');max_prediction_error=max(max_prediction_error,abs(value-saved_score['score']))
            observed=metric([r for r in preds if r['fold']==f and r['arm']==arm]);target=next(r for r in saved_metrics if r['fold']==f and r['arm']==arm)
            for key in observed:close(observed[key],target[key],'Fold metric '+key)
            verified_metrics.append({'fold':f,'arm':arm,**observed})
        close(masses['U'][0],masses['W'][0],'U/W total mass');close(masses['U'][1],masses['W'][1],'U/W positive mass');mass_checks.append({'fold':f,'U_W_total_mass':masses['U'][0],'U_W_positive_mass':masses['U'][1]})
    differences=[]
    for f in range(3):
        arms={r['arm']:r for r in verified_metrics if r['fold']==f}
        differences.append({k+'_'+a+'_minus_'+b:arms[a][k]-arms[b][k] for k in ('ap','auc') for a,b in [('U','W'),('U','Q'),('W','Q')]})
    for key,value in expected['macro_differences'].items():close(value,math.fsum(r[key] for r in differences)/3,'Macro difference')
    primary=math.fsum(r['ap_U_minus_W'] for r in differences)/3;close(primary,expected['primary_endpoint'],'Primary endpoint')
    for arm in ('Q','U','W'):
        observed=metric([r for r in preds if r['arm']==arm])
        for key in observed:close(observed[key],expected['pooled_metrics_secondary_descriptive'][arm][key],'Pooled metric')
    deletions=load(root/'deletions.json');selected_groups={r['group'] for r in cohort if r['label_state']=='labelled'};admitted_groups={r['group'] for r in labelled};recomputed=[]
    require(len(deletions)==49 and {r['deleted_group'] for r in deletions}==selected_groups,'All selected deletion views')
    for deletion in deletions:
        fold_differences=[]
        for f in range(3):
            u=[r for r in preds if r['fold']==f and r['arm']=='U' and r['group']!=deletion['deleted_group']];w=[r for r in preds if r['fold']==f and r['arm']=='W' and r['group']!=deletion['deleted_group']]
            fold_differences.append(metric(u)['ap']-metric(w)['ap'] if len({r['label'] for r in u})==2 else None)
        defined=all(v is not None for v in fold_differences);require(defined==deletion['defined'],'Deletion availability')
        for a,b in zip(fold_differences,deletion['fold_ap_U_minus_W']):
            if a is None:require(b is None,'Undefined fold deletion')
            else:close(a,b,'Deletion fold difference')
        if defined:
            value=math.fsum(fold_differences)/3;close(value,deletion['mean_ap_U_minus_W'],'Deletion macro');recomputed.append(value)
        else:require(deletion['mean_ap_U_minus_W'] is None,'Undefined deletion mean')
    benefit=all(r['ap_U_minus_W']>0 for r in differences) and len(recomputed)==len(deletions) and all(v>0 for v in recomputed)
    harm=all(r['ap_U_minus_W']<0 for r in differences) and len(recomputed)==len(deletions) and all(v<0 for v in recomputed)
    require(benefit==expected['consistent_benefit'] and harm==expected['consistent_harm'],'Descriptive consistency rule')
    return {'passed':True,'python':sys.version.split()[0],'standard_library_only':True,'manifest_files_verified':len(manifest['files']),'admitted_recordings':len(rows),'labelled_evaluation_recordings':len(labelled),'unknown_training_pool':len(unknown),'parameter_sets_verified':9,'model_fits':0,'raw_logs_read':0,'feature_vectors_reextracted_from_raw':0,'hand_metric_fixtures':4,'fold_metric_sets_verified':9,'deletion_views_verified':len(deletions),'nonempty_deletions':len(admitted_groups),'empty_selected_deletions':len(selected_groups-admitted_groups),'primary_AP_U_minus_W':primary,'AP_difference_percentage_points':100*primary,'deletion_mean_range':[min(recomputed),max(recomputed)],'consistent_AP_harm_descriptive_only':harm,'maximum_prediction_difference':max_prediction_error,'maximum_objective_gradient':max_gradient,'class_mass_checks':mass_checks,'novelty_established':False,'scope':'Derived-artifact replay only; does not verify raw feature extraction, physical labels, new fitting, flight independence or population generalisation.'}

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',type=Path);args=parser.parse_args()
    try:
        report=replay(Path(__file__).resolve().parent)
        if args.output:
            with args.output.open('x',encoding='utf-8') as f:json.dump(report,f,indent=2,allow_nan=False);f.write('\n')
        print(json.dumps(report,indent=2,allow_nan=False));return 0
    except (ValueError,KeyError,IndexError,StopIteration,OSError,ZeroDivisionError) as error:
        print(json.dumps({'passed':False,'error':str(error),'model_fits':0},indent=2));return 2

if __name__=='__main__':sys.exit(main())
