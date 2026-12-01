import unittest
from rul_robustness_core_v0_1 import np,SEEDS,ARMS,make_split,fit_model,aggregate
from rul_checkpoint_core_v0_1 import predict
from test_rul_checkpoint_v0_1 import PipelineTests


class RobustnessTests(unittest.TestCase):
    def test_predeclared_group_splits(self):
        seen=set()
        for seed in SEEDS:
            split=make_split(range(1,101),seed)
            groups=[set(split[k]) for k in ['fit_units','calibration_units','validation_units']]
            self.assertEqual([len(g) for g in groups],[60,20,20])
            self.assertEqual(len(set.union(*groups)),100)
            seen.add(tuple(tuple(sorted(g)) for g in groups))
        self.assertEqual(len(seen),10);self.assertNotIn(20261201,SEEDS)

    def test_checkpoint_mean_uses_fit_units_only(self):
        def unit(length,identifier):
            rows=np.zeros((length,26));rows[:,0]=identifier;rows[:,1]=np.arange(1,length+1);return rows
        units={1:unit(110,1),2:unit(130,2),3:unit(500,3)}
        model,info=fit_model(units,[1,2],'checkpoint_constant')
        self.assertEqual(info['fit_rows'],2)
        self.assertEqual(model['intercept'],20.)
        units[3]=unit(1000,3)
        again,_=fit_model(units,[1,2],'checkpoint_constant');self.assertEqual(model,again)

    def test_aggregation_is_mean_of_split_rmse(self):
        rows=[]
        for arm in ARMS:
            for rmse in [3.,4.]:rows.append({'arm':arm,'engines':20,'rmse_cycles':rmse,'mae_cycles':2.,'bias_cycles':0.,
                'empirical_coverage':.9,'average_interval_width_cycles':10.})
        summary=aggregate(rows)
        self.assertEqual(summary['age']['rmse_cycles']['mean_of_splits'],3.5)
        self.assertEqual(summary['age']['validation_appearances'],40)


if __name__=='__main__':unittest.main()
