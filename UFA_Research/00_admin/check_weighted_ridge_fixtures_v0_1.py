"""Prefit arithmetic/equivalence fixtures, separate from scientific fits."""
from pathlib import Path
import sys,json,hashlib
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'06_experiments'))
import offline_weighted_ridge_v0_1 as weighted
import offline_ridge_metrics_v0_1 as legacy
import numpy as np
def main():
    output=ROOT/'07_logs/part_66_weighted_solver_fixtures.json';assert not output.exists()
    x=np.empty((4,0));y=np.array([0.,0.,1.,1.]);a=weighted.fit(x,y,np.array([1.,1.,1.,3.]),weighted.preprocessing(x));assert abs(float(a['intercept'])-2/3)<1e-12
    x=np.array([[-2.],[-1.],[1.],[2.]]);prep=weighted.preprocessing(x);b=weighted.fit(x,y,np.ones(4),prep);reference=legacy.fit_ridge(x,y)
    assert np.allclose(weighted.predict(x,b),legacy.predict(x,reference),rtol=0,atol=1e-12)
    w=np.array([1.,2.,3.,4.]);c=weighted.fit(x,y,w,prep);d=weighted.fit(x,y,7*w,prep);assert np.allclose(weighted.predict(x,c),weighted.predict(x,d),rtol=0,atol=1e-12)
    report={'passed':True,'fixture_fits':5,'weighted_fixture_fits':4,'legacy_reference_fixture_fits':1,'study_fits_before_fixtures':0,'checks':['Intercept-only weighted mean equals 2/3','Unit weights match previous fixed ridge predictions','Multiplying every weight by seven leaves predictions unchanged'],'method_sha256':hashlib.sha256(Path(weighted.__file__).read_bytes()).hexdigest()}
    output.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
