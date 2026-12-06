import unittest
import json
import os.path as path
from pathlib import Path
import time
import test
from archive import inventory

TESTDATA_DIR = path.join(path.dirname(test.__file__),"..", "testdata")
ISO8601_REGEX = '20[1-9][0-9]-[01][0-9]-[0-3][0-9]T[0-2][0-9]:[0-6][0-9]:[0-6][0-9](\\.[0-9]{1,6})?'
DIR_TEST = path.join(TESTDATA_DIR, "dirtest")
process_count = 0
processed_total = 0

class TestInventory(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        global process_count, processed_total
        process_count = inventory.rebuild_file_count
        inventory.build(DIR_TEST)
        processed_total = inventory.rebuild_file_count - process_count

    @classmethod
    def tearDownClass(cls):
        inventory.removeall(DIR_TEST)

    def test_main_dir(self):
        global processed_total
        
        inventory_file = path.join(DIR_TEST, "inventory.json")
        self.assertTrue(path.exists(inventory_file))
        self.assertEqual(processed_total,3)
        
        inventory_json = None
        with open(inventory_file, "r") as containerFp:
            inventory_json = json.load(containerFp)
        #print(json.dumps(inventory_json, indent=2, allow_nan=False, sort_keys=True))
        self.assertIsNotNone(inventory_json.get('contents'))
        
        test_inventory = inventory.Inventory(inventory_file)
        #print(str(inventory_map))
        
        item_json = test_inventory["img249.jpg"]
        self.assertEqual(item_json['type'],"digital-file")
        self.assertEqual(item_json['name'],"img249.jpg")
        
        storage_md = item_json.get("storage_md")
        self.assertEqual(storage_md['ext'], 'jpg')
        self.assertEqual(storage_md['size'], 3278706)
        self.assertRegex(storage_md['created'], ISO8601_REGEX)
        self.assertRegex(storage_md['modified'], ISO8601_REGEX)
        
        tech_md = item_json.get("tech_md")
        self.assertEqual(tech_md['signature'], "009f0b4176a081b818ad0bf0ee0956a0")
        self.assertEqual(tech_md['mime'], 'image/jpeg')
        self.assertEqual(tech_md['dpi'][0], 600)
        self.assertEqual(tech_md['dpi'][1], 600)
        self.assertEqual(tech_md['size'][0], 5100)
        self.assertEqual(tech_md['size'][1], 7019)
        
        self.assertEqual(inventory.serious_warning_count, 0)
        
    def test_reprocess_quick(self):
        print("*** test_reprocess_quick(SELF) **** = " + str(inventory.rebuild_file_count))
        tmp_process_count = inventory.rebuild_file_count
        image = path.join(DIR_TEST, "subdirtest", "img208.jpg")

        sub_file = path.join(DIR_TEST, "subdirtest", "inventory.json")
        old_inventory = inventory.Inventory(sub_file)
        print("*** test_reprocess_quick(SELF) **** = " + str(inventory.rebuild_file_count))

        time.sleep(3)  # sleep a couple of seconds to make sure the modified time will be changed enough (probably not necessary, but who knows?)
        Path(image).touch()
        
        inventory.build(DIR_TEST, quick=True)
        print("*** test_reprocess_quick(SELF) **** = " + str(inventory.rebuild_file_count))
        self.assertEqual(tmp_process_count + 1, inventory.rebuild_file_count)
        self.assertEqual(inventory.serious_warning_count, 0)
        
        new_inventory = inventory.Inventory(sub_file)
        
        self.assertNotEqual(old_inventory['img208.jpg']['storage_md']['modified'], new_inventory['img208.jpg']['storage_md']['modified'])
        
        #
        # Now, re-test that the rest of the modified inventory file is correct
        self.test_sub_dir()
        
        self.assertEqual(inventory.serious_warning_count, 0)
        
    def test_sub_dir(self):
        #
        # Test the sub-directory
        #
        sub_file = path.join(DIR_TEST, "subdirtest", "inventory.json")
        inventory_obj = inventory.Inventory(sub_file)
        #print(str(inventory_map))
        
        item_json = inventory_obj["img210.jpg"]
        self.assertEqual(item_json['type'],"digital-file")
        self.assertEqual(item_json['name'],"img210.jpg")
        
        storage_md = item_json.get("storage_md")
        self.assertEqual(storage_md['size'], 4997529)
        self.assertEqual(storage_md['ext'], 'jpg')
        self.assertRegex(storage_md['created'], ISO8601_REGEX)
        self.assertRegex(storage_md['modified'], ISO8601_REGEX)
        tech_md = item_json.get("tech_md")
        self.assertEqual(tech_md['signature'], "571DFD0BB8E63EF34180104AC84C0FF5".lower())
        self.assertEqual(tech_md['mime'], 'image/jpeg')
        self.assertEqual(tech_md['dpi'][0], 600)
        self.assertEqual(tech_md['dpi'][1], 600)
        self.assertEqual(tech_md['size'][0], 4882)
        self.assertEqual(tech_md['size'][1], 3545)

        item_json = inventory_obj["img208.jpg"]
        self.assertEqual(item_json['type'],"digital-file")
        self.assertEqual(item_json['name'],"img208.jpg")
        
        storage_md = item_json.get("storage_md")
        self.assertEqual(storage_md['size'], 2404861)
        self.assertEqual(storage_md['ext'], 'jpg')
        self.assertRegex(storage_md['created'], ISO8601_REGEX)
        self.assertRegex(storage_md['modified'], ISO8601_REGEX)
        tech_md = item_json.get("tech_md")
        self.assertEqual(tech_md['mime'], 'image/jpeg')
        self.assertEqual(tech_md['signature'], "7D21C89005DB715BC164F1E7BDD58AA2".lower())
        self.assertEqual(tech_md['dpi'][0], 600)
        self.assertEqual(tech_md['dpi'][1], 600)
        self.assertEqual(tech_md['size'][0], 2387)
        self.assertEqual(tech_md['size'][1], 3404)
        
        self.assertEqual(inventory.serious_warning_count, 0)

    def test_cleanup(self):
        #
        # Test Cleanup
        #
        cleanupdir = path.join(TESTDATA_DIR, "cleanuptest")
        inventory.build(cleanupdir)
        
        main_file = path.join(cleanupdir, "inventory.json")
        self.assertTrue(path.exists(main_file))
        
        sub_file = path.join(cleanupdir, "subdirtest", "inventory.json")
        self.assertTrue(path.exists(sub_file))

        inventory.removeall(cleanupdir)
        self.assertFalse(path.exists(main_file))
        self.assertFalse(path.exists(sub_file))

if __name__ == '__main__':
    unittest.main()