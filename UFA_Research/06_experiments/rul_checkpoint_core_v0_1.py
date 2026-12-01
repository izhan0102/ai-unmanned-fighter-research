"""Small civil simulated-engine baselines; no aircraft commands or Qwen updates."""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['MKL_NUM_THREADS']='1'
from pathlib import Path
from fractions import Fraction
import hashlib
import io
import json
import math
import sys
import zipfile

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT.parent/'.local_runtime/plotdeps'))
import numpy as np

ARMS=['constant','age','sensors','age_sensors']


def load_training():
    audit=json.loads((ROOT/'07_logs/part_27_dataset_audit.json').read_text())
    path=ROOT.parent/audit['local_zip']
    if hashlib.sha256(path.read_bytes()).hexdigest()!=audit['sha256']:raise ValueError('Outer source hash mismatch')
    with zipfile.ZipFile(path) as archive:
        inner=archive.read(next(n for n in archive.namelist() if n.endswith('CMAPSSData.zip')))
    with zipfile.ZipFile(io.BytesIO(inner)) as archive:data=archive.read('train_FD001.txt')
    expected=json.loads((ROOT/'04_data/cmapss_source_audit/training_inventory.json').read_text())['subsets']['FD001']['sha256']
    if hashlib.sha256(data).hexdigest()!=expected:raise ValueError('FD001 member hash mismatch')
    array=np.loadtxt(io.BytesIO(data))
    if array.shape!=(20631,26) or not np.isfinite(array).all():raise ValueError('Unexpected training matrix')
    units={int(u):array[array[:,0]==u].copy() for u in np.unique(array[:,0])}
    for u,rows in units.items():
        if not np.array_equal(rows[:,1],np.arange(1,len(rows)+1)):raise ValueError('Noncontiguous cycle rows')
    return units,expected


def features(rows,arm):
    if arm=='constant':return np.empty((len(rows),0)),[]
    names=['setting_1','setting_2','setting_3']+[f'sensor_{i}' for i in range(1,22)]
    if arm=='age':return rows[:,1:2].copy(),['cycle']
    if arm=='sensors':return rows[:,2:26].copy(),names
    if arm=='age_sensors':return rows[:,1:26].copy(),['cycle']+names
    raise ValueError('Unknown predefined arm')


def fitting_rows(units,ids):
    data=np.concatenate([units[int(u)] for u in ids])
    target=np.concatenate([len(units[int(u)])-units[int(u)][:,1] for u in ids])
    weights=np.concatenate([np.full(len(units[int(u)]),1/len(units[int(u)])) for u in ids])
    weights*=len(weights)/weights.sum()
    return data,target,weights


def checkpoint_rows(units,ids,cycle=100):
    selected=[];target=[]
    for unit in ids:
        rows=units[int(unit)];observed=rows[rows[:,1]==cycle]
        if len(observed)!=1:raise ValueError('Checkpoint missing or duplicated')
        selected.append(observed[0]);target.append(len(rows)-cycle)
    return np.asarray(selected),np.asarray(target,dtype=float)


def fit_ridge(x,y,weights,feature_names,penalty=1.):
    if len(x)!=len(y) or len(y)!=len(weights) or not len(y):raise ValueError('Fitting shape mismatch')
    if np.any(weights<=0) or not all(np.isfinite(a).all() for a in [x,y,weights]):raise ValueError('Invalid fitting data')
    intercept=float(np.average(y,weights=weights))
    if x.shape[1]==0:
        return {'feature_names':[],'mean':[],'scale':[],'coefficients':[],'intercept':intercept,'penalty':penalty}
    mean=np.average(x,axis=0,weights=weights)
    scale=np.sqrt(np.average((x-mean)**2,axis=0,weights=weights));scale[scale<1e-12]=1.
    constant=np.ptp(x,axis=0)==0
    mean[constant]=x[0,constant];scale[constant]=1.
    z=(x-mean)/scale
    coefficient=np.linalg.solve(z.T@(weights[:,None]*z)+penalty*np.eye(z.shape[1]),z.T@(weights*(y-intercept)))
    return {'feature_names':feature_names,'mean':mean.tolist(),'scale':scale.tolist(),'coefficients':coefficient.tolist(),
            'intercept':intercept,'penalty':penalty}


def predict(model,x):
    if not model['feature_names']:values=np.full(len(x),model['intercept'])
    else:values=(x-np.asarray(model['mean']))/np.asarray(model['scale'])@np.asarray(model['coefficients'])+model['intercept']
    if not np.isfinite(values).all():raise ValueError('Nonfinite predictions')
    return np.maximum(values,0.)


def conformal_radius(scores,miscoverage=.1):
    scores=np.asarray(scores,dtype=float)
    if scores.ndim!=1 or not len(scores) or not np.isfinite(scores).all() or np.any(scores<0):raise ValueError('Invalid scores')
    if not 0<miscoverage<1:raise ValueError('Invalid miscoverage')
    k=math.ceil((len(scores)+1)*(1-Fraction(str(miscoverage))))
    return (float('inf') if k>len(scores) else float(np.sort(scores)[k-1])),k


def intervals(point,radius):return np.maximum(0.,point-radius),point+radius


def metrics(truth,point,lower,upper):
    error=point-truth;covered=(truth>=lower)&(truth<=upper)
    return {'engines':len(truth),'rmse_cycles':float(np.sqrt(np.mean(error**2))),'mae_cycles':float(np.mean(np.abs(error))),
        'bias_cycles':float(np.mean(error)),'late_prediction_count':int(np.sum(error>0)),
        'covered_engines':int(np.sum(covered)),'empirical_coverage':float(np.mean(covered)),
        'average_interval_width_cycles':float(np.mean(upper-lower))}
