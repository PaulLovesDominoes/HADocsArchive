import unittest
import json
import decimal
import fractions
import os.path as path
import inspect
import re
import test
from utils import dir_utils, file_utils, json_utils

class SchemaCheckJsonEncoder(json.JSONEncoder):
    """ A JsonEncoder for printing schema output. Mostly handles types and ranges.
    """
    def default(self, o):   # pylint:  disable=E0202
        if (o is type) or inspect.isclass(o):
            return "type(" + o.__name__ + ")"
        else:
            return "WEIRD ITEM: " + str(o) + " = " + str(type(o))


def value_filter(key, value):
    if key == "b":
        return value[:4]
    else:
        return value

TESTDATA_DIR = path.join(path.dirname(test.__file__), "..", "testdata")
ISO8601_REGEX = '^20[1-9][0-9]-[01][0-9]-[0-3][0-9]T[0-2][0-9]:[0-6][0-9]:[0-6][0-9](\\.[0-9]{1,6})?$'

class TestUtils(unittest.TestCase):
    def test_json(self):
        json_to_test = {
            "a":decimal.Decimal(7), 
            "b":fractions.Fraction(10, 5), 
            "c":fractions.Fraction(13,2),
            "d":fractions.Fraction(7,1)
            }
        self.assertEqual('{"a": 7.0, "b": 2, "c": 6.5, "d": 7}',
                         json.dumps(json_to_test, allow_nan=False, sort_keys=True, cls=json_utils.JsonEncoder))
        
    def test_md5(self):
        self.assertEqual('91237d83602cef5fc8184f7368799cb0',
                         str(file_utils.md5file(path.join(TESTDATA_DIR, "img492.tif"))) )
        
        self.assertEqual('c3fcd3d76192e4007dfb496cca67e13b',
                         str(file_utils.md5file(path.join(TESTDATA_DIR,"md5test.txt"))) )

    def test_is_derived_dir(self):
        self.assertTrue(dir_utils.is_derived_dir("/a/b/_c"))
        self.assertTrue(dir_utils.is_derived_dir("/a/b/_c/"))
        self.assertTrue(dir_utils.is_derived_dir("\\a\\b\\_c"))
        self.assertTrue(dir_utils.is_derived_dir("\\a\\b\\_c\\"))
        self.assertFalse(dir_utils.is_derived_dir("/a/b/c"))
        self.assertFalse(dir_utils.is_derived_dir("/a/b/c/"))
        self.assertFalse(dir_utils.is_derived_dir("\\a\\b\\c"))
        self.assertFalse(dir_utils.is_derived_dir("\\a\\b\\c\\"))


    def test_contained_within(self):
        self.assertTrue(json_utils.contained_within({'a':5, 'b':'hello'}, {'c':10, 'a':5, 'b':'hello'}))
        self.assertFalse(json_utils.contained_within({'a':5, 'b':'hello'}, {'c':10, 'a':6, 'b':'hello'}))
        self.assertFalse(json_utils.contained_within({'a':5, 'b':'hello'}, {'c':10, 'a':6}))
        self.assertFalse(json_utils.contained_within({'a':5, 'b':'hello'}, {'c':10, 'a':5, 'b':'hellox'}))
        self.assertTrue(json_utils.contained_within({'a':5, 'b':[{"ax10":50}, {"bx10":60}]}, {'c':10, 'a':5, 'b':[{"ax10":50}, {"bx10":60}]}))
        self.assertFalse(json_utils.contained_within({'a':5, 'b':[{"ax10":50}, {"bx10":60}]}, {'c':10, 'a':5, 'b':[{"ax10":50}]}))
        self.assertTrue(json_utils.contained_within({'a':5, 'b':[{"ax10":50}]}, {'c':10, 'a':5, 'b':[{"ax10":50}, {"bx10":60}]}))
        self.assertFalse(json_utils.contained_within({'a':5, 'b':'hello'}, [{'c':10, 'a':5, 'b':'hello'}]))
        
        self.assertFalse(json_utils.contained_within(
            {'a':5, 'b':"ax10"}, 
            {'a':5, 'b':"ax10.22"}) )

        self.assertTrue(json_utils.contained_within(
            {'a':'5', 'b':"ax10"}, 
            {'a':'5', 'b':"ax10.22"}, value_filter=value_filter) )

        self.assertFalse(json_utils.contained_within(
            {'a':'5', 'b':"ax10"}, 
            {'a':'5.5', 'b':"ax10.22"}, value_filter=value_filter) )

    def test_schema_check(self):
        # Check literal
        self.schema_assert_true ( {"a":"b"}, {"a":"b"} )
        self.schema_assert_false( {"a":"b"}, {"a":"c"} )
        
        # Check types
        self.schema_assert_true ( {"a":str}, {"a":"b"} )
        self.schema_assert_false( {"a":str}, {"a":5} )
        self.schema_assert_true ( {"a":int}, {"a":5} )
        self.schema_assert_true ( {"a":float}, {"a":5.5} )
        self.schema_assert_false( {"a":str}, {"a":5.5} )
        
        # Check lists
        self.schema_assert_true ( {"a":[]}, {"a":[1,2,3]} )
        self.schema_assert_true ( {"a":list}, {"a":[1,2,3]} )
        self.schema_assert_false( {"a":[]}, {"a":"hello"} )
        self.schema_assert_false( {"a":list}, {"a":"hello"} )

        # Check elements
        self.schema_assert_true ( {"a":[int]}, {"a":[1,2,3]} )
        self.schema_assert_false( {"a":[str]}, {"a":[1,2,3]} )
        self.schema_assert_false( {"a":[int]}, {"a":["1",2,3]} )
        self.schema_assert_false( {"a":[int]}, {"a":[1,"2",3]} )
        self.schema_assert_false( {"a":[int]}, {"a":[1,2,"3"]} )
        
        self.schema_assert_true ( {"a":[str]}, {"a":["1","2","3"]} )
        self.schema_assert_false( {"a":[int]}, {"a":["1","2","3"]} )
        
        # Check fields in object, additional are OK, missing fields are not
        self.schema_assert_true ( {"a":"b"}, {"a":"b", "c":"d"} )
        self.schema_assert_false( {"a":"b"}, {"x":"b", "c":"d"} )

        # Check multiple fields        
        self.schema_assert_true ( {"a":"b", "c":None}, {"a":"b", "c":"d"} )
        self.schema_assert_false( {"a":"b", "c":None}, {"a":"b", "x":"d"} )
        self.schema_assert_false( {"a":"b", "c":"x" }, {"a":"b", "c":"d"} )
        
        # Check integer ranges
        self.schema_assert_true ( {"a":range(1,6)}, {"a":5} )
        self.schema_assert_false( {"a":range(1,5)}, {"a":5} )
        self.schema_assert_true ( {"a":range(1,10,3)}, {"a":4} )
        self.schema_assert_false( {"a":range(1,10,3)}, {"a":5} )
        
        # Check regex
        self.schema_assert_true ( {"a":re.compile("abc[123]")}, {"a":"abc3"} )
        self.schema_assert_true ( {"a":re.compile("abc[123]")}, {"a":"abc3b"} )
        self.schema_assert_false( {"a":re.compile("abc[123]")}, {"a":"abcx"} )
        self.schema_assert_false( {"a":re.compile("abc[123]$")}, {"a":"abc3b"} )
        self.schema_assert_true( {"a":re.compile("abc[123]$")}, {"a":"abc3"} )
        self.schema_assert_false( {"a":re.compile("abc[123]$")}, {"a":"abc4"} )
        
        # Check nested fields
        self.schema_assert_true ( {"a":{"b":int, "c":[], "n":{"h":str}}}, 
                                  {"a":{"b":5,   "c":[{"d":6}, {"e":"world"}], "n":{"h":"hello", "j":"mundo"}}} )
        self.schema_assert_false( {"a":{"b":int, "c":[], "n":{"h":str}}}, 
                                  {"a":{"b":"5", "c":[{"d":6}, {"e":"world"}], "n":{"h":"hello", "j":"mundo"}}} )
        self.schema_assert_false( {"a":{"b":int, "c":[], "n":{"h":str}}}, 
                                  {"a":{"b":5,   "c":12, "n":{"h":"hello", "j":"mundo"}}} )
        self.schema_assert_false( {"a":{"b":int, "c":[], "n":{"h":str}}}, 
                                  {"a":{"b":5,   "c":[{"d":6}, {"e":"world"}], "n":{"hx":"hello", "jx":"mundo"}}} )
        self.schema_assert_false( {"a":{"b":int, "c":[], "n":{"h":str}}}, 
                                  {"a":{"b":5,   "c":[{"d":6}, {"e":"world"}], "n":{"h":6, "j":"mundo"}}} )

    def schema_assert_true(self, check_json, in_json):
        results = json_utils.schema_check(check_json, in_json)
        if results[0]:
            self.assertTrue(results[0])
            return

        check_string = json.dumps(check_json, cls=SchemaCheckJsonEncoder)
        in_string = json.dumps(in_json)
        self.fail(msg=("Schema should match but doesn't: field = %s, schema_msg = %s\ncheck = %s\nin_json = %s" %
                       (results[1], results[2], check_string, in_string)) )

    def schema_assert_false(self, check_json, in_json):
        results = json_utils.schema_check(check_json, in_json)
        if not results[0]:
            self.assertFalse(results[0])
            return

        check_string = json.dumps(check_json, cls=SchemaCheckJsonEncoder)
        in_string = json.dumps(in_json)
        self.fail(msg=("Schema matches but shouldn't\ncheck = %s\nin_json = %s" %
                       (check_string, in_string)) )

    def test_walk_dirs(self):
        dirs = list(dir_utils.walk_dirs(path.join(TESTDATA_DIR,"pairtest")))
        # print(dirs)
        self.assertEqual(len(dirs), 5)
        self.assertEqual("pairtest",path.basename(dirs[0]))
        self.assertEqual("sub-onlyb-inside-exists",path.basename(dirs[4]))

    def test_walk_archive_folders(self):
        dirs = list(dir_utils.walk_archive_folders(TESTDATA_DIR,"pairtest"))
        # print(dirs)
        self.assertEqual(len(dirs), 5)
        self.assertEqual( "pairtest",dirs[0])
        self.assertEqual(path.join("pairtest","subdirtest","sub-onlyb-inside-exists"),dirs[4])

    def test_get_storage_md(self):
        storage_md = file_utils.get_storage_md(path.join(TESTDATA_DIR,"img249.jpg"))
        self.assertEqual(storage_md['size'], 3278706)
        self.assertRegex(storage_md['created'], ISO8601_REGEX)
        self.assertRegex(storage_md['modified'], ISO8601_REGEX)
        
    def test_sorted_dir(self):
        dir_path = path.join(TESTDATA_DIR,"source_dirtest", "subdirtest2")
        children = dir_utils.sorted_dir(dir_path, skip_derived=True)
        self.assertEqual(children[0], "img052.jpg")
        self.assertEqual(children[3], "inventory.json")

    def test_walk_hidden(self):
        dirs = list(dir_utils.walk_hidden_files(path.join(TESTDATA_DIR,"hidden_test")))
        print(dirs)
        self.assertEqual(len(dirs), 2)
        self.assertTrue(dirs[0].endswith("hidden_test\\.im_hidden1"))
        self.assertTrue(dirs[1].endswith("hidden_test\\subdir\\.im_hidden2"))

    def test_is_hidden(self):
        self.assertTrue(file_utils.is_hidden(".hello"))
        self.assertFalse(file_utils.is_hidden(""))
        self.assertTrue(file_utils.is_hidden(".hello\\world"))
        self.assertTrue(file_utils.is_hidden("abc\\.hello\\.world"))
        self.assertFalse(file_utils.is_hidden("abc\\.hello\\world"))
        self.assertTrue(file_utils.is_hidden("C:\\abc\\.hello\\.world"))
        self.assertFalse(file_utils.is_hidden("C:\\abc\\.hello\\world"))

    #
    # Testing directory name manipulations
    #


    def test_remove_trailing_sep(self):
        self.assertEqual(dir_utils.remove_trailing_sep("C:\\Weiss Memories\\"), "C:\\Weiss Memories")
        self.assertEqual(dir_utils.remove_trailing_sep("C:\\Weiss Memories\\\\\\"), "C:\\Weiss Memories")
        self.assertEqual(dir_utils.remove_trailing_sep("C:\\Weiss Memories"), "C:\\Weiss Memories")
        self.assertEqual(dir_utils.remove_trailing_sep("C:/Weiss Memories/"), "C:/Weiss Memories")
        self.assertEqual(dir_utils.remove_trailing_sep("C:/Weiss Memories///"), "C:/Weiss Memories")
        self.assertEqual(dir_utils.remove_trailing_sep("C:/Weiss Memories"), "C:/Weiss Memories")
        self.assertEqual(dir_utils.remove_trailing_sep("\\"), "")

    def test_trailing_directory(self):
        self.assertEqual(dir_utils.split_trailing_directory("C:\\Weiss Memories\\"), 
                         ("C:\\","Weiss Memories"))
        self.assertEqual(dir_utils.split_trailing_directory("C:\\Weiss Memories"), 
                         ("C:\\","Weiss Memories"))
        self.assertEqual(dir_utils.split_trailing_directory("C:/Weiss Memories/"), 
                         ("C:/", "Weiss Memories"))
        self.assertEqual(dir_utils.split_trailing_directory("\\"), 
                         ("\\", ""))
        self.assertEqual(dir_utils.split_trailing_directory("Weiss Memories"), 
                         ("", "Weiss Memories"))

    def test_folder_to_parent(self):
        self.assertEqual(dir_utils.folder_to_parent("Weiss Memories\\hello\\world\\"), "Weiss Memories/hello/world")
        self.assertEqual(dir_utils.folder_to_parent("Weiss Memories"), "Weiss Memories")

if __name__ == '__main__':
    unittest.main()
