"""Pre-fit analytic intercept/symmetry and scale checks for the fixed solver."""
from pathlib import Path
import json
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'06_experiments'))
from offline_logistic_methods_v0_1 import fit_logistic,predict
import numpy as np

def main():
    output=ROOT/'07_logs/part_53_logistic_solver_fixtures.json';assert not output.exists()
    records=[]
    for name,x,y,expected_intercept in [
        ('balanced_zero_features',np.zeros((4,2)),np.array([0,1,0,1]),0.0),
        ('imbalanced_zero_features',np.zeros((4,2)),np.array([0,0,0,1]),float(np.log(1/3)))]:
        model,trace=fit_logistic(x,y)
        assert np.max(np.abs(model['beta']))<1e-12 and abs(float(model['intercept'])-expected_intercept)<1e-12
        assert float(model['gradient_infinity'])<=1e-9
        records.append({'fixture':name,'expected_intercept':expected_intercept,'observed_intercept':float(model['intercept']),
                        'max_abs_coefficient':float(np.abs(model['beta']).max()),'gradient_infinity':float(model['gradient_infinity'])})
    x=np.array([[-1.0],[-1.0],[1.0],[1.0]]);y=np.array([0,0,1,1])
    one,trace=fit_logistic(x,y);scaled,other_trace=fit_logistic(x*100,y)
    beta=float(one['beta'][0]);assert beta>0 and abs(float(one['intercept']))<1e-12
    # Symmetry yields beta - (1-sigmoid(beta)) = 0 for this objective.
    scalar_residual=beta-(1-1/(1+np.exp(-beta)));assert abs(scalar_residual)<1e-9
    assert np.allclose(predict(x,one),predict(x*100,scaled),rtol=0,atol=1e-12)
    assert all(b['objective']<=a['objective']+1e-14 for a,b in zip(trace,trace[1:]))
    records.append({'fixture':'symmetric_and_scale_invariant','positive_beta':beta,'analytic_scalar_residual':scalar_residual,
                    'max_scaled_prediction_difference':float(np.abs(predict(x,one)-predict(x*100,scaled)).max())})
    output.write_text(json.dumps({'date':'2026-12-02','fixtures':records,'passed':True,
        'small_fixture_fits':4,'study_fits_before_check':0},indent=2)+'\n',encoding='utf-8')
    print('Analytic intercept/symmetry/scale fixtures passed before new study fits.')

if __name__=='__main__':main()
