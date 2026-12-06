import test

import os
import os.path as path
import unittest

import api
import image.operations

TESTDATA_DIR = path.join(path.dirname(test.__file__),"..","testdata")
SAVE_FILE_ROOT = api.CONFIG['files_root']

class TestImageOps(unittest.TestCase):
    img_in_file = path.abspath(path.join(TESTDATA_DIR, "img249.jpg"))
    img_out_file = path.abspath(path.join(TESTDATA_DIR, "img249_tmp.jpg"))

    @classmethod
    def setUpClass(cls):
        api.CONFIG['files_root'] = path.join(TESTDATA_DIR, "archive")

        # Remove it so it works the next time around
        try:
            os.remove(TestArchive.img_out_file)
        except:
            pass  # if it doesn't exist, then there is no error


    @classmethod
    def tearDownClass(cls):
        api.CONFIG['files_root'] = SAVE_FILE_ROOT

        # Remove it so it works the next time around
        try:
            os.remove(TestArchive.img_out_file)
            pass
        except:
            pass  # if it doesn't exist, then there is no error

    def test_size_check(self):
        #image.operations.simple_rotate(TestArchive.img_in_file, TestArchive.img_out_file, 90)
        pass