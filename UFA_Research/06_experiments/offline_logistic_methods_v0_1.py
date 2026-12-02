"""Fixed generic logistic baseline for offline data-policy robustness only."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'.local_runtime/annotation_replay_deps'))
import numpy as np

def sigmoid(values):
    return np.exp(-np.logaddexp(0.0,-values))

def objective(design, y, theta):
    logits=design@theta
    return float(np.mean(np.logaddexp(0.0,logits)-y*logits)+.5*(theta[1:]@theta[1:]))

def fit_logistic(x,y):
    x=np.asarray(x,dtype=np.float64);y=np.asarray(y,dtype=np.float64)
    assert x.ndim==2 and len(x)==len(y) and 0<y.mean()<1
    medians=np.array([np.median(c[np.isfinite(c)]) if np.isfinite(c).any() else 0.0 for c in x.T])
    filled=np.where(np.isfinite(x),x,medians);means=filled.mean(0);scales=filled.std(0)
    scales=np.where(scales>1e-12,scales,1.0);z=(filled-means)/scales
    design=np.column_stack([np.ones(len(y)),z]);theta=np.zeros(design.shape[1])
    prevalence=float(y.mean());theta[0]=np.log(prevalence/(1-prevalence))
    trace=[];converged=False
    for iteration in range(100):
        logits=design@theta;p=sigmoid(logits)
        gradient=design.T@(p-y)/len(y)+np.r_[0.0,theta[1:]]
        norm=float(np.max(np.abs(gradient)));loss=objective(design,y,theta)
        trace.append({'iteration':iteration,'objective':loss,'gradient_infinity':norm})
        if norm<=1e-9:
            converged=True;break
        weights=p*(1-p)
        hessian=design.T@(design*weights[:,None])/len(y)+np.diag(np.r_[0.0,np.ones(x.shape[1])])
        step=np.linalg.solve(hessian,gradient);decrease=float(gradient@step);assert decrease>0
        rate=1.0;accepted=False
        for _ in range(30):
            candidate=theta-rate*step;candidate_loss=objective(design,y,candidate)
            if np.isfinite(candidate_loss) and candidate_loss<=loss-1e-4*rate*decrease:
                theta=candidate;accepted=True;break
            rate*=.5
        if not accepted:
            raise RuntimeError('Frozen Newton line search failed')
    if not converged:
        raise RuntimeError('Frozen logistic iteration budget exhausted')
    model={'medians':medians,'means':means,'scales':scales,'beta':theta[1:],'intercept':np.array(theta[0]),
           'training_rows':np.array(len(y)),'lambda':np.array(1.0),'iterations':np.array(len(trace)),
           'gradient_infinity':np.array(trace[-1]['gradient_infinity']),'objective':np.array(trace[-1]['objective'])}
    return model,trace

def predict(x,model):
    filled=np.where(np.isfinite(x),x,model['medians'])
    return ((filled-model['means'])/model['scales'])@model['beta']+float(model['intercept'])
