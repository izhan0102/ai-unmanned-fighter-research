"""Regression for the actual nested-path failure; no network access."""
import unittest
from audit_idfds_fullpath_provenance_v0_2 import folder_key


class FullPathTests(unittest.TestCase):
    def test_nested_and_root_ids_do_not_collide(self):
        root='Holybro Pixhawk/processed/UnGrouped flights/'
        a=folder_key(root+'lap_005/lap_032/log_84_example.csv')
        b=folder_key(root+'lap_032/log_86_example.csv')
        self.assertNotEqual(a,b)
        self.assertEqual(a,'lap_005/lap_032')
        self.assertEqual(b,'lap_032')

    def test_reject_unrelated_root(self):
        with self.assertRaises(ValueError):folder_key('other/lap_032/file.csv')


if __name__=='__main__':unittest.main()
