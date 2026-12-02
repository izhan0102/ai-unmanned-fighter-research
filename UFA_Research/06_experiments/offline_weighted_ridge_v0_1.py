"""Fixed weighted ridge with externally frozen training-only preprocessing."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'.local_runtime/annotation_replay_deps'))
import numpy as np
def preprocessing(x):
    med=np.array([np.median(c[np.isfinite(c)]) if np.isfinite(c).any() else 0. for c in x.T])
    filled=np.where(np.isfinite(x),x,med);mean=filled.mean(0);scale=filled.std(0);scale[scale<=1e-12]=1.
    return {'medians':med,'means':mean,'scales':scale}
def transform(x,prep):return (np.where(np.isfinite(x),x,prep['medians'])-prep['means'])/prep['scales']
def fit(x,y,w,prep):
    y=np.asarray(y,dtype=np.float64);w=np.asarray(w,dtype=np.float64)
    assert len(x)==len(y)==len(w) and np.isfinite(w).all() and (w>0).all()
    z=transform(x,prep);d=np.column_stack([np.ones(len(y)),z]);mass=float(w.sum())
    penalty=np.diag(np.r_[0.,np.ones(z.shape[1])]);matrix=d.T@(w[:,None]*d)/mass+penalty;rhs=d.T@(w*y)/mass
    theta=np.linalg.solve(matrix,rhs);residual=float(abs(matrix@theta-rhs).max())
    objective=float(np.sum(w*(y-d@theta)**2)/(2*mass)+.5*(theta[1:]@theta[1:]))
    return {**prep,'intercept':np.array(theta[0]),'beta':theta[1:],'lambda':np.array(1.),'training_rows':np.array(len(y)),'weight_mass':np.array(mass),'positive_weight_mass':np.array(float(w@y)),'normal_equation_residual':np.array(residual),'objective':np.array(objective)}
def predict(x,model):return transform(x,model)@model['beta']+float(model['intercept'])
