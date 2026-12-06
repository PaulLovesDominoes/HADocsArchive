import unittest
import os.path as path
import test
import archive.inventory.filetypes as filetypes

TESTDATA_DIR = path.join(path.dirname(test.__file__),"..","testdata")

class TestFileTypes(unittest.TestCase):

    def test_initialization(self):
        # Test that something got imported
        self.assertTrue(len(filetypes.all_filetypes) >= 2)
        self.assertTrue(len(filetypes.exttypes) >= 4)
        self.assertTrue(len(filetypes.module_type_mappings) >= 2)

        # Test some basic extensions
        self.assertTrue('tiff' in filetypes.exttypes)
        self.assertTrue('tif' in filetypes.exttypes)
        self.assertTrue('jpeg' in filetypes.exttypes)
        self.assertTrue('jpg' in filetypes.exttypes)

        # Test some basic mappings
        self.assertTrue('PIL:TIFF' in filetypes.module_type_mappings)
        self.assertTrue('PIL:JPEG' in filetypes.module_type_mappings)

        # Test that a file typs contains a mime
        self.assertTrue(filetypes.module_type_mappings['PIL:TIFF']['mime'] == "image/tiff")

    def test_files(self):
        # Test generating the type for known files
        results_json = filetypes.analyze(path.join(TESTDATA_DIR,"img249.jpg"))
        #print(json.dumps(resultsJson, indent=2, allow_nan=False, sort_keys=True))
        self.assertEqual(results_json['dpi'][0], 600)
        self.assertEqual(results_json['dpi'][1], 600)
        self.assertEqual(results_json['size'][0], 5100)
        self.assertEqual(results_json['size'][1], 7019)
        self.assertEqual(results_json['mime'], 'image/jpeg')
        
        
        results_json = filetypes.analyze(path.join(TESTDATA_DIR,"img492.tif"))
        #print(json.dumps(resultsJson, indent=2, allow_nan=False, sort_keys=True, cls=JsonEncoder))
        self.assertEqual(results_json['dpi'][0], 600)
        self.assertEqual(results_json['dpi'][1], 600)
        self.assertEqual(results_json['size'][0], 5100)
        self.assertEqual(results_json['size'][1], 7019)
        self.assertEqual(results_json['mime'], 'image/tiff')
        
        # Test a file with the wrong extension
        results_json = filetypes.analyze(path.join(TESTDATA_DIR,"img249_incorrect_ext.tiff"))
        #print(json.dumps(resultsJson, indent=2, allow_nan=False, sort_keys=True))
        self.assertEqual(results_json['dpi'][0], 600)
        self.assertEqual(results_json['dpi'][1], 600)
        self.assertEqual(results_json['size'][0], 5100)
        self.assertEqual(results_json['size'][1], 7019)
        self.assertEqual(results_json['mime'], 'image/jpeg')
        
        # Test a file which does not exist
        results_json = filetypes.analyze(path.join(TESTDATA_DIR,"non_existant_file.tiff"))
        #print(json.dumps(resultsJson, indent=2, allow_nan=False, sort_keys=True))
        self.assertIsNotNone(results_json.get('error'))
        self.assertIsNotNone(results_json.get('error').get('msg'))
        self.assertEqual(results_json['mime'], 'unknown')
        self.assertIsNone(results_json.get('signature'))
        
        # Test a garbage file
        results_json = filetypes.analyze(path.join(TESTDATA_DIR,"bad_image.jpg"))
        #print(json.dumps(resultsJson, indent=2, allow_nan=False, sort_keys=True))
        self.assertIsNotNone(results_json['error'])
        self.assertRegex(results_json['error']['msg'],"Unable to find a working analyzer")
        self.assertEqual(results_json['mime'], 'unknown')
        self.assertEqual(results_json["signature"], "900150983cd24fb0d6963f7d28e17f72")

        # Test file with bad extension
        results_json = filetypes.analyze(path.join(TESTDATA_DIR,"bad_image2.jpgjunkxxx"))
        #print(json.dumps(resultsJson, indent=2, allow_nan=False, sort_keys=True))
        self.assertIsNotNone(results_json['error'])
        self.assertRegex(results_json['error']['msg'],"Extension jpgjunkxxx has no type")
        self.assertEqual(results_json['mime'], 'unknown')

if __name__ == '__main__':
    unittest.main()
