import unittest
from rul_checkpoint_core_v0_1 import np,fit_ridge,predict,features,conformal_radius,checkpoint_rows,intervals


class PipelineTests(unittest.TestCase):
    def test_weighted_mean_floor(self):
        m=fit_ridge(np.empty((2,0)),np.array([10.,30.]),np.array([3.,1.]),[])
        self.assertAlmostEqual(m['intercept'],15.)

    def test_known_ridge_solution(self):
        x=np.array([[0.],[1.],[2.]])
        m=fit_ridge(x,np.array([3.,5.,7.]),np.ones(3),['x'])
        np.testing.assert_allclose(predict(m,x),[3.5,5.,6.5],atol=1e-12)

    def test_constant_feature_is_finite(self):
        x=np.full((1000,1),518.67)
        m=fit_ridge(x,np.arange(1000.),np.ones(1000),['constant'])
        self.assertEqual(m['scale'],[1.]);self.assertEqual(m['mean'],[518.67])
        self.assertTrue(np.isfinite(predict(m,np.full((2,1),518.67))).all())

    def test_engine_id_not_in_features(self):
        row=np.arange(26.,dtype=float).reshape(1,-1);other=row.copy();other[0,0]=999
        for arm in ['constant','age','sensors','age_sensors']:
            np.testing.assert_array_equal(features(row,arm)[0],features(other,arm)[0])

    def test_future_features_do_not_change_checkpoint(self):
        rows=np.zeros((110,26));rows[:,0]=1;rows[:,1]=np.arange(1,111)
        before,_=checkpoint_rows({1:rows},[1]);changed=rows.copy();changed[100:,2:]=1e9
        after,_=checkpoint_rows({1:changed},[1]);np.testing.assert_array_equal(before,after)

    def test_finite_sample_rank(self):
        radius,k=conformal_radius(np.arange(1.,21.));self.assertEqual(k,19);self.assertEqual(radius,19.)

    def test_infinite_radius_for_too_few_scores(self):
        radius,k=conformal_radius([1.]);self.assertEqual(k,2);self.assertTrue(np.isinf(radius))

    def test_negative_predictions_and_bounds_clipped(self):
        m=fit_ridge(np.empty((2,0)),np.array([-3.,-1.]),np.ones(2),[])
        point=predict(m,np.empty((2,0)));np.testing.assert_array_equal(point,[0.,0.])
        lower,upper=intervals(point,2.);np.testing.assert_array_equal(lower,[0.,0.]);np.testing.assert_array_equal(upper,[2.,2.])


if __name__=='__main__':unittest.main()
