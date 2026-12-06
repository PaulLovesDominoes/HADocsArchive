import unittest
import os.path as path
import test

import archive
from utils import dir_utils, file_utils, json_utils

TESTDATA_DIR = path.join(path.dirname(test.__file__), "..", "testdata")
iso8601Regex = '20[1-9][0-9]-[01][0-9]-[0-3][0-9]T[0-2][0-9]:[0-6][0-9]:[0-6][0-9](\\.[0-9]{1,6})?'
DIR_TEST = path.join(TESTDATA_DIR, "dirtest")
process_count = 0
processed_total = 0

class TestInventoryPairWalk(unittest.TestCase):
    # @classmethod
    # def setUpClass(cls):
        # print("***** SET UP *****")
        # global process_count, processed_total
        # process_count = inventory.rebuild_file_count
        # inventory.build(DIR_TEST)
        # processed_total = inventory.rebuild_file_count - process_count

    # @classmethod
    # def tearDownClass(cls):
        # print("***** TEAR DOWN *****")
        # inventory.removeall(DIR_TEST)

    def test_both_exist(self):
        path1 = path.join(TESTDATA_DIR, "dirtest")
        path2 = path.join(TESTDATA_DIR, "pairtest")
        # self.walk_and_print(archive.pairwalk(path1, path2, left_only=True))
      
        results = list(dir_utils.pairwalk(path1, path2, both_exist=True))
        self.assertEqual(len(results), 2)

        self.assertEqual(path.basename(results[0][0]), "dirtest")
        self.assertEqual(path.basename(results[0][1]), "pairtest")
        self.assertEqual(path.basename(results[1][0]), "subdirtest")
        self.assertEqual(path.basename(results[1][1]), "subdirtest")
        self.assertEqual(path.basename(path.dirname(results[1][0])), "dirtest")
        self.assertEqual(path.basename(path.dirname(results[1][1])), "pairtest")
        
    def test_all(self):
        path1 = path.join(TESTDATA_DIR, "dirtest")
        path2 = path.join(TESTDATA_DIR, "pairtest")
        # self.walk_and_print(archive.pairwalk(path1, path2, left_only=True))
            
        results = list(dir_utils.pairwalk(path1, path2, both_exist=False))
        self.assertEqual(len(results), 4)
        self.assertEqual(path.basename(results[0][0]), "dirtest")
        self.assertEqual(path.basename(results[0][1]), "pairtest")
       
        self.assertEqual(path.basename(results[1][0]), "onlyb")
        self.assertEqual(path.basename(results[1][1]), "onlyb")
        self.assertEqual(path.basename(path.dirname(results[1][0])), "dirtest")
        self.assertEqual(path.basename(path.dirname(results[1][1])), "pairtest")
        
        self.assertEqual(path.basename(results[3][0]), "sub-onlyb-inside-exists")
        self.assertEqual(path.basename(results[3][1]), "sub-onlyb-inside-exists")
        self.assertEqual(path.basename(path.dirname(results[3][0])), "subdirtest")
        self.assertEqual(path.basename(path.dirname(results[3][1])), "subdirtest")
        self.assertEqual(path.basename(path.dirname(path.dirname(results[3][0]))), "dirtest")
        self.assertEqual(path.basename(path.dirname(path.dirname(results[3][1]))), "pairtest")
        
        self.assertTrue(
            all(
                list(
                    map(lambda x: x[0][0] == x[1][1] and x[0][1] == x[1][0],
                        zip(
                            dir_utils.pairwalk(path1, path2, both_exist=False), 
                            dir_utils.pairwalk(path2, path1, both_exist=False)
                            )))))


    def test_left_only(self):
        path1 = path.join(TESTDATA_DIR, "dirtest")
        path2 = path.join(TESTDATA_DIR, "pairtest")
        # self.walk_and_print(archive.pairwalk(path1, path2, left_only=True))
            
        results = list(dir_utils.pairwalk(path1, path2, left_only=True))
        self.assertEqual(len(results), 2)
        self.assertEqual(path.basename(results[0][0]), "dirtest")
        self.assertEqual(path.basename(results[0][1]), "pairtest")
        self.assertEqual(path.basename(results[1][0]), "subdirtest")
        self.assertEqual(path.basename(results[1][1]), "subdirtest")
        self.assertEqual(path.basename(path.dirname(results[1][0])), "dirtest")
        self.assertEqual(path.basename(path.dirname(results[1][1])), "pairtest")
        
        results = list(dir_utils.pairwalk(path2, path1, left_only=True))
        # self.walk_and_print(archive.pairwalk(path2, path1, left_only=True))
        self.assertEqual(len(results), 4)
        self.assertEqual(path.basename(results[0][1]), "dirtest")
        self.assertEqual(path.basename(results[0][0]), "pairtest")
       
        self.assertEqual(path.basename(results[1][0]), "onlyb")
        self.assertEqual(path.basename(results[1][1]), "onlyb")
        self.assertEqual(path.basename(path.dirname(results[1][1])), "dirtest")
        self.assertEqual(path.basename(path.dirname(results[1][0])), "pairtest")
        
        self.assertEqual(path.basename(results[3][0]), "sub-onlyb-inside-exists")
        self.assertEqual(path.basename(results[3][1]), "sub-onlyb-inside-exists")
        self.assertEqual(path.basename(path.dirname(results[3][0])), "subdirtest")
        self.assertEqual(path.basename(path.dirname(results[3][1])), "subdirtest")
        self.assertEqual(path.basename(path.dirname(path.dirname(results[3][1]))), "dirtest")
        self.assertEqual(path.basename(path.dirname(path.dirname(results[3][0]))), "pairtest")


    def walk_and_print(self, pair_iter):
        for pair in pair_iter:
            print("*   " + pair[0] + "\n    " + pair[1] + "\n")

if __name__ == '__main__':
    unittest.main()