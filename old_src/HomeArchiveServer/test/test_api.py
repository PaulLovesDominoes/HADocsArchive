import test
import os
import os.path as path
import shutil

import unittest
import werkzeug
import api

TESTDATA_DIR = path.join(path.dirname(test.__file__),"..","testdata")
SAVE_FILE_ROOT = api.CONFIG['files_root']

class TestAPI(unittest.TestCase):
    mod_file = path.abspath(path.join(TESTDATA_DIR, "archive", "Weiss Memories/Box 11/Loose Letters 1/IMG_1959_JPG_sm_mod.jpg"))

    @classmethod
    def setUpClass(cls):
        api.CONFIG['files_root'] = path.join(TESTDATA_DIR, "archive")

        # Remove it so it works the next time around
        try:
            os.remove(TestAPI.mod_file)
        except:
            pass  # if it doesn't exist, then there is no error


    @classmethod
    def tearDownClass(cls):
        api.CONFIG['files_root'] = SAVE_FILE_ROOT

        # Remove it so it works the next time around
        try:
            os.remove(TestAPI.mod_file)
        except:
            pass  # if it doesn't exist, then there is no error


    def test_size_check(self):
        api.check_size("sm")
        api.check_size("lg")
        try:
            api.check_size("sx")
            self.fail()
        except:
            pass

    def test_item_id_check(self):
        good_ids = ["Weiss Memories", "Weiss Memories/Box 11", "Weiss Memories/Box 11/Loose Letters 1",
                    "Weiss Memories/Box 11/Loose Letters 1", "Weiss Memories/Box 11/Loose Letters 1/IMG_1959.jpg"]

        bad_ids = ["", "/", "Weiss Memories/..", "Weiss Memories/../..", "..\\..\\..", 
                    "Weiss Memories/Box 11/Loose Letters 1/", "Weiss Memories/"]

        for item_id in good_ids:
            print("TESTING:", "GOOD", item_id)
            api.check_id(item_id)
        
        for item_id in bad_ids:
            print("TESTING:", "BAD", item_id)
            try:
                api.check_id(item_id)
                self.fail()
            except werkzeug.exceptions.BadRequest as e:
                print("Properly caught exception", str(e))

    def test_id_to_file(self):
        api.CONFIG['files_root'] = path.join(TESTDATA_DIR, "archive")
        file1 = path.abspath(path.join(TESTDATA_DIR, "archive", "Weiss Memories/Box 11/Loose Letters 1/IMG_1959_JPG_sm.jpg"))
        file2 = api.id_to_file("Weiss Memories/Box 11/Loose Letters 1/IMG_1959.JPG", "sm", which=api.WhichFile.ORIGINAL)
        self.assertEqual(file1, file2)

        file2 = api.id_to_file("Weiss Memories/Box 11/Loose Letters 1/IMG_1959.JPG", "sm", which=api.WhichFile.LATEST)
        self.assertEqual(file1, file2)

        try:
            file2 = api.id_to_file("Weiss Memories/Box 11/Loose Letters 1/IMG_1959.JPG", "sm", which=api.WhichFile.MODIFIED, must_exist=True)
            self.fail()
        except werkzeug.exceptions.BadRequest as e:
            print("Properly caught exception", str(e))

        shutil.copyfile(file1, TestAPI.mod_file)

        # This time, there is no error
        file2 = api.id_to_file("Weiss Memories/Box 11/Loose Letters 1/IMG_1959.JPG", "sm", which=api.WhichFile.MODIFIED, must_exist=True)
        self.assertEqual(TestAPI.mod_file, file2)

        # And it's also the latest
        file2 = api.id_to_file("Weiss Memories/Box 11/Loose Letters 1/IMG_1959.JPG", "sm", which=api.WhichFile.LATEST, must_exist=False)
        self.assertEqual(TestAPI.mod_file, file2)

        file1 = path.abspath(path.join(TESTDATA_DIR, "archive", "Weiss Memories/Box 11/Loose Letters 1/IMG_1959_JPG_sm_tmp.jpg"))
        file2 = api.id_to_file("Weiss Memories/Box 11/Loose Letters 1/IMG_1959.JPG", "sm", which=api.WhichFile.TEMP, must_exist=False)
        self.assertEqual(file1, file2)

