"""Check allocation invariants and finite-sample ranks before fitting."""
import json
import unittest
from rul_checkpoint_core_v0_1 import ROOT, conformal_radius
from rul_allocation_core_v0_1 import allocations, SEEDS


class AllocationTests(unittest.TestCase):
    def test_original_allocation_retained(self):
        old=json.loads((ROOT/'04_data/rul_split_robustness_v0_1/splits.json').read_text())['splits']
        for original in old:
            current=allocations(original['seed'])[0]
            for field in ['fit_units','calibration_units','validation_units']:
                self.assertEqual(original[field],current[field])

    def test_disjoint_nested_fixed_validation(self):
        for seed in SEEDS:
            group=allocations(seed)
            for row in group:
                a,b,c=[set(row[k]) for k in ['fit_units','calibration_units','validation_units']]
                n=row['calibration_size']
                self.assertEqual([len(a),len(b),len(c)],[80-n,n,20])
                self.assertEqual(len(a|b|c),100)
                self.assertEqual(row['validation_units'],group[0]['validation_units'])
            for left,right in zip(group,group[1:]):
                self.assertTrue(set(right['fit_units']) < set(left['fit_units']))
                self.assertTrue(set(left['calibration_units']) < set(right['calibration_units']))

    def test_rank_arithmetic(self):
        for n,rank in [(20,19),(40,37),(60,55)]:
            radius,k=conformal_radius(list(range(n)))
            self.assertEqual(k,rank)
            self.assertEqual(radius,rank-1)


if __name__=='__main__':
    unittest.main()
