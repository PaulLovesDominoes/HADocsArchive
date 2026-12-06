import unittest
import os
import os.path as path
import archive.inventory as inventory
from utils import dir_utils, file_utils, json_utils
import re
import archive
import shutil
import test

TESTDATA_DIR = path.join(path.dirname(test.__file__),"..","testdata")
iso8601Regex = '^20[1-9][0-9]-[01][0-9]-[0-3][0-9]T[0-2][0-9]:[0-6][0-9]:[0-6][0-9](\\.[0-9]{1,6})?$'

class TestArchive(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        fromDir = path.join(TESTDATA_DIR, "dirtest")
        archive_path = path.join(TESTDATA_DIR, "archive_dirtest")
        if path.exists(archive_path):
            shutil.rmtree(archive_path)
        shutil.copytree(fromDir, archive_path)
        
        backup_path = path.join(TESTDATA_DIR, "backup_dirtest - save")
        tmp_backup_path = path.join(TESTDATA_DIR, "backup_dirtest")
        if path.exists(tmp_backup_path):
            shutil.rmtree(tmp_backup_path)
        shutil.copytree(backup_path, tmp_backup_path, copy_function=archive.copy_and_print)

    @classmethod
    def tearDownClass(cls):
        archive_path = path.join(TESTDATA_DIR, "archive_dirtest")
        shutil.rmtree(archive_path)
        tmp_backup_path = path.join(TESTDATA_DIR, "backup_dirtest")
        shutil.rmtree(tmp_backup_path)

    def test_archive_stats(self):
        dir = path.join(TESTDATA_DIR, "dirtest")
        stats = archive.ArchiveStats(dir)
        self.assertEqual(stats.archive_path, dir)
        self.assertEqual(stats.total_dirs, 2)
        self.assertEqual(stats.total_files, 3)
        self.assertEqual(stats.total_bytes, 3278706 + 2404861 + 4997529
)
        self.assertEqual(stats.hidden_files, 0)
        stats.print()

        stats2 = archive.ArchiveStats()
        stats2.total_dirs = 3
        stats2.total_files = 2
        stats2.total_bytes = 10000

        stats3 = archive.ArchiveStats()
        stats3.total_dirs = 5
        stats3.total_files = 5
        stats3.total_bytes = 10000 + 3278706 + 2404861 + 4997529

        stats4 = archive.ArchiveStats()
        stats4.total_dirs = 5
        stats4.total_files = 6
        stats4.total_bytes = 10000 + 3278706 + 2404861 + 4997529
        
        self.assertTrue( (stats + stats2) == stats3 )
        self.assertTrue( (stats + stats2) != stats4 )

        # Test deleted and updated items
        
        stats2 = archive.ArchiveStats()
        stats2.total_dirs = 3
        stats2.total_files = 2
        stats2.total_bytes = 10000
        
        stats2.deleted_dirs = 1
        stats2.deleted_files = 2
        stats2.deleted_bytes = 10
        stats2.updated_files = 2

        stats3 = archive.ArchiveStats()
        stats3.total_dirs = 5
        stats3.total_files = 5
        stats3.total_bytes = 44444

        stats3.deleted_dirs = 10
        stats3.deleted_files = 20
        stats3.deleted_bytes = 100
        stats3.updated_files = 8

        stats4 = archive.ArchiveStats()
        stats4.total_dirs = 3 + 5
        stats4.total_files = 2 + 5
        stats4.total_bytes = 10000 + 44444
        
        stats4.deleted_dirs = 10 + 1
        stats4.deleted_files = 20 + 2
        stats4.deleted_bytes = 100 + 10
        stats4.updated_files = 10

        self.assertTrue( (stats2 + stats3) == stats4 )

    def test_update_to_archive(self):
        archive_path = path.join(TESTDATA_DIR, "archive_dirtest")
        source_path = path.join(TESTDATA_DIR, "source_dirtest")
        
        print("### TEST: Computing change between source & archive ###")
        change_stats = archive.update_to_archive(source_path, archive_path, only_calculate=True)
        change_stats.print()
        self.assertEqual(change_stats.total_dirs, 1)
        self.assertEqual(change_stats.total_files, 4)
        # self.assertEqual(change_stats.total_bytes, 7294756 + 1703321)
        self.assertEqual(change_stats.total_bytes, 1703321 + 1937325 + 3976835 + 1380596)

        print("Archive before the move:")
        archive_stats = archive.ArchiveStats(archive_path)
        archive_stats.print()
        self.assertEqual(archive_stats.total_dirs,2)
        self.assertEqual(archive_stats.total_files,3)
        self.assertEqual(archive_stats.total_bytes, 3278706 + 2404861 + 4997529)
        
        inventory_pre = inventory.Inventory(path.join(archive_path, "subdirtest"))
        self.assertEqual(len(inventory_pre), 2)

        print("Copying the files and directories")
        change_stats = archive.update_to_archive(source_path, archive_path, only_calculate=False)
        print("Stats Copied")
        change_stats.print()
        self.assertEqual(change_stats.total_dirs,1)
        self.assertEqual(change_stats.total_files,4)
        self.assertEqual(change_stats.total_bytes, 7294756 + 1703321)

        print("Archive after the move:")
        archive_stats_after = archive.ArchiveStats(archive_path)
        archive_stats_after.print()
        self.assertEqual(archive_stats_after.total_dirs,2+1)
        self.assertEqual(archive_stats_after.total_files,3+4)
        self.assertEqual(archive_stats_after.total_bytes, 1703321 + 1937325 + 3976835 + 1380596 + 3278706 + 2404861 + 4997529)
        
        self.assertTrue( (archive_stats + change_stats) == archive_stats_after )
        self.assertFalse( (archive_stats + change_stats) != archive_stats_after )
        
        ## The inventory should NOT have the new file (because the MD5 needs to be rebuilt)
        inventory_post = inventory.Inventory(path.join(archive_path, "subdirtest"))
        print("INVENTORY_POST (before rebuild): " + str(inventory_post))
        self.assertEqual(len(inventory_post), 2)
        self.assertTrue('img090.jpg' not in inventory_post)
        self.assertEqual(inventory_post['img208.jpg']['tech_md']['signature'], '7d21c89005db715bc164f1e7bdd58aa2')
        self.assertEqual(inventory_post['img210.jpg']['tech_md']['signature'], '571dfd0bb8e63ef34180104ac84c0ff5')

        ## Now rebuild the inventory
        inventory.build(path.join(archive_path, "subdirtest"), quick=True)
        inventory_post = inventory.Inventory(path.join(archive_path, "subdirtest"))
        print("INVENTORY_POST (after rebuild): " + str(inventory_post))
        self.assertEqual(len(inventory_post), 3)
        newImage = inventory_post['img090.jpg']
        self.assertIsNotNone(newImage)
        self.assertEqual(newImage['tech_md']['signature'], 'd135d46e7a59174e91ca6ecc2d04fe44')
        self.assertEqual(inventory_post['img208.jpg']['tech_md']['signature'], '7d21c89005db715bc164f1e7bdd58aa2')
        self.assertEqual(inventory_post['img210.jpg']['tech_md']['signature'], '571dfd0bb8e63ef34180104ac84c0ff5')

    def test_update_to_archive_for_backup(self):
        archive_path = path.join(TESTDATA_DIR, "source_dirtest")
        backup_path = path.join(TESTDATA_DIR, "backup_dirtest")

        print("Computing change between archive & backup")
        change_stats = archive.update_to_archive(archive_path, backup_path, only_calculate=True, for_backup=True)
        change_stats.print()
        self.assertEqual(change_stats.total_dirs, 1)
        self.assertEqual(change_stats.total_files, 4)
        self.assertEqual(change_stats.total_bytes, 14697146)
        self.assertEqual(change_stats.hidden_files, 0)

        self.assertEqual(change_stats.deleted_dirs, 2)
        self.assertEqual(change_stats.deleted_files, 3)
        self.assertEqual(change_stats.deleted_bytes, 10988436)
        self.assertEqual(change_stats.updated_files, 1)

        change_stats2 = archive.update_to_archive(archive_path, backup_path, only_calculate=False, for_backup=True)
        change_stats.print()

        self.assertTrue(change_stats == change_stats2)
        
        # Now, let's check to see that they are equal, that the differences are zero
        change_stats3 = archive.update_to_archive(archive_path, backup_path, only_calculate=True, for_backup=True)
        self.assertTrue( change_stats3 == archive.ArchiveStats() )

        self.assertTrue(path.exists(path.join(backup_path,"subdirtest2")))
        self.assertTrue(path.exists(path.join(backup_path,"subdirtest2","img362.jpg")))
        self.assertFalse(path.exists(path.join(backup_path,"dir-to-remove")))
        self.assertFalse(path.exists(path.join(backup_path,"subdirtest","File Feb 03, 4 08 58 PM.jpeg")))
        self.assertTrue(path.exists(path.join(backup_path,"subdirtest","img208.jpg")))
        

        
    def test_copy_and_compare_to_itself(self):
        archive_path = path.join(TESTDATA_DIR, "source_dirtest")
        source_path = path.join(TESTDATA_DIR, "source_dirtest")
        
        print("Computing change between source & archive")
        change_stats = archive.update_to_archive(source_path, archive_path, only_calculate=True)

        self.assertTrue(change_stats == archive.ArchiveStats())
        


    def test_file_copy(self):
        from_file = path.join(TESTDATA_DIR, "img492.tif")
        to_file = path.join(TESTDATA_DIR, "img492_copy.tif")

        try:
            os.remove(to_file)
        except:
            pass  # do nothing

        archive.copy_and_print(from_file, to_file)
        from_stat = os.stat(from_file)
        to_stat = os.stat(to_file)
        
        self.assertEqual(from_stat.st_atime,to_stat.st_atime)
        self.assertEqual(from_stat.st_mtime,to_stat.st_mtime)
        self.assertEqual(int(from_stat.st_ctime),int(to_stat.st_ctime))
        
        os.remove(to_file)

    
if __name__ == '__main__':
    unittest.main()
