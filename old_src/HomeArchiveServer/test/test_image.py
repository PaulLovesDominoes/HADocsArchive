import test
import unittest
from os import path
import shutil

import image

TESTDATA_DIR = path.join(path.dirname(test.__file__), "..", "testdata")
iso8601Regex = '^20[1-9][0-9]-[01][0-9]-[0-3][0-9]T[0-2][0-9]:[0-6][0-9]:[0-6][0-9](\\.[0-9]{1,6})?$'

image_dir = path.join(TESTDATA_DIR, "source_dirtest", "subdirtest")
renditions_dir = path.join(image_dir, image.RENDITIONS_FOLDER)

# image2_dir = path.join(TESTDATA_DIR, "source_dirtest", "subdirtest2")
# renditions2_dir = path.join(image2_dir, image.RENDITIONS_FOLDER)

class TestImage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pass

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(renditions_dir,)

    def test_renditions(self):
        image.create_renditions(image_dir)
        # image.create_renditions(image2_dir)
        self.assertTrue(path.exists(renditions_dir))
        self.assertTrue(path.exists(path.join(renditions_dir,"img210_large.jpg")))
        self.assertTrue(path.exists(path.join(renditions_dir,"img090_large.jpg")))

        
if __name__ == '__main__':
    unittest.main()
