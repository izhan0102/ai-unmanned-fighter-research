import unittest
from rul_official_checkpoint_v0_1 import checkpoint_record,np


class CheckpointTests(unittest.TestCase):
    def rows(self,n):
        x=np.zeros((n,26));x[:,0]=1;x[:,1]=np.arange(1,n+1);return x

    def test_reconstruction_and_exclusion(self):
        self.assertIsNone(checkpoint_record(self.rows(99),12))
        row,y=checkpoint_record(self.rows(100),12);self.assertEqual(y,12);self.assertEqual(row[0,1],100)
        _,y=checkpoint_record(self.rows(150),12);self.assertEqual(y,62)

    def test_future_rows_do_not_enter_features(self):
        x=self.rows(150);a,y=checkpoint_record(x,12)
        x[100:,2:]=999999;b,z=checkpoint_record(x,99)
        np.testing.assert_array_equal(a,b);self.assertNotEqual(y,z)

    def test_reject_invalid_inputs(self):
        x=self.rows(120);x[100,1]=99
        with self.assertRaises(ValueError):checkpoint_record(x,1)
        with self.assertRaises(ValueError):checkpoint_record(self.rows(120),-1)


if __name__=='__main__':unittest.main()
