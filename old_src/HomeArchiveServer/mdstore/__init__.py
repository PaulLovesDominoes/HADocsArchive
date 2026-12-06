from os import path
import json
from datetime import datetime
import logging

from elasticsearch import Elasticsearch
from elasticsearch.helpers import bulk, streaming_bulk
import werkzeug

import archive

from utils import dir_utils, file_utils, json_utils

ARCHIVE_INDEX = "archive"
ARCHIVE_TEMPLATE = "archive_template"
ARCHIVE_TEMPLATE_FILE = path.join(__path__[0],"archive_template.json")

##
## VARIOUS UTILITIES FOR MANIPULATING JSON STRUCTURES
##

def get_agg_count(agg_name, key, result):
    aggs = aggs = result['aggregations'][agg_name]['buckets']

    return next(map(lambda y: y['doc_count'], filter(lambda x: x['key'] == key, aggs)))

def flatten_hits(result, fields):
    return list(
        map(lambda h, f=fields: flatten_hit(h, f), result['hits']['hits'])
        )

def flatten_hit(hit, fields):
    hit_md = {
        "_id":hit['_id']
    }

    for field in fields:
        if field.find('.') >= 0:
            field = field.split('.')[0]

        if field not in hit['_source']:
            continue

        hit_md[field] = hit['_source'][field]
    
    return hit_md

def split_name(name):
    l = len(name)
    c = 0
    for c in range(l-1, -1, -1):
        if not name[c].isdigit():
            break
    sort1 = name[0:c+1]
    sort2_txt = name[c+1:]
    sort2 = 0
    if sort2_txt:
        sort2 = int(sort2_txt)
    return (sort1, sort2)

def now():
    return datetime.utcnow().isoformat(timespec="seconds")

# Note:  Only promoted fields (and their sub-content) are sent to the client
SOURCE_FIELDS_TO_PROMOTE = ['name', 'parent', 'storage_parent', 'storage_path', 'type', 'tech_md', 'desc_md', 'storage_md', 'operations', 'timestamp']

#SOURCE_FIELDS_TO_REMOVE = ['name_sort1', 'name_sort2']

def add_item_source_to_result(result, item_source):
    for field in SOURCE_FIELDS_TO_PROMOTE:
        if field in item_source:
            result[field] = item_source[field]
            del item_source[field]

    # for field in SOURCE_FIELDS_TO_REMOVE:
    #     if field in item_source:
    #         del item_source[field]

    # result['content'] = item_source

def check_es_for_error(result):
    if "error" not in result:
        return
    
    print("Elasticsearch ERROR:", json.dumps(result))

    raise ValueError(result.get("type", "unknown error"), result.get("reason", "unknown reason"))

##
## THE METADATA STORAGE/HANDLER CLASS
##

class MetadataStore:
    def __init__(self):
        self.client = Elasticsearch()
        indices = self.client.indices

        print("CHECK FOR INDEX")
        # Check that the main archive index exists
        if indices.exists(index=ARCHIVE_INDEX):
            return

        print("UPDATE TEMPLATE")
        if indices.exists_template(ARCHIVE_TEMPLATE):
            print("TEMPLATE EXISTS - DELETE TEMPLATE")
            indices.delete_template(name=ARCHIVE_TEMPLATE)
        
        template = None
        with open(ARCHIVE_TEMPLATE_FILE, "r") as afp:
            template = json.load(afp)
        
        indices.put_template(name=ARCHIVE_TEMPLATE, body=template)
        print("CREATED NEW TEMPLATE: " + ARCHIVE_TEMPLATE)

        indices.create(index=ARCHIVE_INDEX)
        print("CREATED INDEX: " + ARCHIVE_INDEX)


    #
    # HIGH LEVEL FUNCTIONS
    #

    def close(self):
        pass

    def flush(self):
        self.client.indices.flush(index=ARCHIVE_INDEX)

    def status(self):
        result = self.client.search(
            index=ARCHIVE_INDEX,
            body={
                "size":0,
                "aggregations":{
                    "summary":{
                        "terms": {
                            "field": "type",
                            "size": 10
                        }
                    }
                }
            })

        return {
            "server_time":now(),
            "status_msg":"ok",
            "total_records":result['hits']['total']['value'],
            "total_files":get_agg_count('summary', 'object', result),
            "total_folders":get_agg_count('summary', 'container', result)
            }


    #
    # ADDING ITEMS TO THE METADATA STORE
    #

    def make_doc_from_inventory(self, inventory_json, folder_path, parent_id, op_type='index'):
        name = inventory_json['name']
        return {
            "_index":ARCHIVE_INDEX,
            "_id":(parent_id + "/" + name),
            "_type":"_doc",
            "_op_type":op_type,
            "_source":{
                "storage_path":path.join(folder_path, name),
                "parent":parent_id,
                "storage_parent":parent_id,
                "type":"object",
                "name":name,
                "name_sort1":name,
                "name_sort2":0,
                "is_derived":False,
                "subsumed":False,
                "storage_md":inventory_json['storage_md'],
                "tech_md":inventory_json['tech_md'],
                "desc_md":{
                    "title":name
                },
                "operations":[]
            }
        }

    def add_storage_folder(self, base_dir, folder):
        """Add a new folder to the index. 
        
        Arguments:
            base_dir: The path up to, but not including the root archive folder (this may change in the future, TBD)
            folder: The relative path from the base_dir to the folder being indexed.
        """
        folder_id = dir_utils.folder_to_parent(folder)
        parent_folder, name = dir_utils.split_trailing_directory(folder)
        name_sort1, name_sort2 = split_name(name)

        if not parent_folder:
            parent_folder = "_root"

        parent_id = dir_utils.folder_to_parent(parent_folder)

        folder_json = {
            "storage_path":path.join(base_dir,folder),
            "parent":parent_id,
            "storage_parent":parent_id,
            "type":"container",
            "name":name,
            "name_sort1":name_sort1,
            "name_sort2":name_sort2,
            "is_derived":False,
            "subsumed":False,
            "desc_md":{
                "title":name
            },
            "operations":[]
        }

        try:
            self.client.create(         # pylint: disable=unexpected-keyword-arg
                index=ARCHIVE_INDEX,
                id=folder_id,
                body=folder_json,
                doc_type="_doc",
                ignore=409
                )
        except Exception as e:
            logging.info(e)



    def add(self, records_iter):
        """
        Index the records specified in the interation, each of which must be in Elasticsearch Bulk JSON format.
        Use make_doc_from_inventor() or other helper. Returns (success_count, error_count).
        """
        success, errors = bulk(self.client, records_iter, raise_on_exception=False, raise_on_error=False, ignore=409)
        count409 = 0
        for err in errors:
            if err['create']['status'] == 409:
                count409 += 1

        print("Success: " + str(success), " - Exists: ", count409, " - Errors: ", len(errors) - count409)

        if count409 != len(errors):
            logging.error("NON-409 ERRORS IN BULK INDEX UPDATE")
            logging.info(errors)
            raise Exception("Non-409 ERRORS IN BULK INDEX UPDATE", str(errors))

        return success + count409, len(errors) - count409


    #
    # FETCHING ITEMS AND THEIR CHILDREN
    #

    FOLDER_FIELDS = ["type", "name", "parent", "desc_md", "tech_md.mime", "timestamp"]

    def item(self, item_id):
        search_result = item_source = None
        took = 0
        try:
            get_result = self.client.get(index=ARCHIVE_INDEX, id=item_id, doc_type="_doc")
            print(get_result)
            print("**** ITEM FETCH ****", str(get_result))
            if get_result['found']:
                item_source = get_result['_source']
                took = get_result['took']
        except:
            pass  # Ignore
        
        if item_source is None:                    ## NOT FOUND - should there be a special error message for this?
            raise werkzeug.exceptions.NotFound("Item Not found " + item_id)

        if item_source['type'] == 'container':
            try:
                search_result = self.client.search(    # pylint: disable=E1123
                    index=ARCHIVE_INDEX,
                    _source=MetadataStore.FOLDER_FIELDS,
                    size=5000,
                    sort="storage_md.modified:asc,name_sort1:asc,name_sort2:asc",
                    body={
                        "query": {
                            "term": {
                                "parent": {
                                    "value": item_id
                                }
                            }
                        }
                    }
                )
                print(search_result)
                took += search_result['took']
            except:
                raise Exception("Error:  Search malformed for some reason? Searching of children of: ", item_id)

            if search_result['hits']['total']['value'] != len(search_result['hits']['hits']):
                raise Exception("Error:  Need to increase size of search request to elasticsearch, count and total are not equal", search_result['hits']['total'], len(search_result['hits']['hits']))


        result = {
            "status_msg":"ok",
            "_id": item_id,
            "took": took,
            "children": None if search_result is None else flatten_hits(search_result, MetadataStore.FOLDER_FIELDS)
        }

        ## promotes some fields to the result and cleanses item_source, then puts the rest of item_source under 'content'
        add_item_source_to_result(result, item_source)  

        return result

    #
    # ### - MANAGING THE ARRAY OF OPERATIONS ON AN OBJECT - ###
    #


    def operations(self, item_id):
        get_result = self.client.get(ARCHIVE_INDEX, item_id, _source_includes=["operations"])  # pylint: disable=unexpected-keyword-arg
        print(get_result)
        if not get_result['found']:
            raise ValueError("Unable to fetch operations - probably a bad item id", item_id)

        return get_result['_source']['operations']


    def set_operations(self, item_id, operations):
        date_now = now()
        body = {
            "script": {
                "source": "ctx._source.operations = params.op; ctx._source.timestamp = params.ts;",
                "lang": "painless",
                "params": {
                    "op": operations,
                    "ts": date_now
                }
            }
        }

        update_result = self.client.update(ARCHIVE_INDEX, item_id, body)
        print("*** SET ALL OPERATIONS ***", item_id, operations, update_result)
        check_es_for_error(update_result)

        return date_now


# BULK OPERATIONS DATA LOOKS LIKE THIS:
# [
#     {
#         "item_id": "Weiss Memories/Box 13/Assorted Newspapers/IMG_0000.jpg",
#         "operations": [
#             {
#                 "degrees": -90,
#                 "timestamp": "2020-07-12T14:45:18",
#                 "type": "rotate"
#             },
#             {
#                 "degrees": -90,
#                 "timestamp": "2020-07-12T22:47:26",
#                 "type": "rotate"
#             },
#             {
#                 "degrees": -90,
#                 "timestamp": "2020-07-12T22:48:36",
#                 "type": "rotate"
#             }
#         ],
#         "timestamp": "2020-07-12T22:48:57"
#     },
#     {
#         "item_id": "Weiss Memories/Box 13/Assorted Newspapers/IMG_0001.jpg",
#         "operations": [
#             {
#                 "degrees": -90,
#                 "timestamp": "2020-07-12T14:45:18",
#                 "type": "rotate"
#             },
#             {
#                 "degrees": -90,
#                 "timestamp": "2020-07-12T22:48:36",
#                 "type": "rotate"
#             }
#         ],
#         "timestamp": "2020-07-12T22:48:57"
#     }
# ]

    def add_operation(self, item_id, op_data):
        date_now = now()
        op_data['timestamp'] = date_now
        body = {
            "script": {
                "source": "ctx._source.operations.add(params.op);ctx._source.timestamp = params.ts;",
                "lang": "painless",
                "params": {
                    "op": op_data,
                    "ts": date_now
                }
            }
        }

        update_result = self.client.update(ARCHIVE_INDEX, item_id, body)
        print("*** ADD OPERATION ***", item_id, op_data, update_result)
        check_es_for_error(update_result)
        return date_now


    def revert_operation(self, item_id):
        date_now = now()
        save_operations = self.operations(item_id)
        body = {
            "script": {
                "source": "ctx._source.operations.remove(ctx._source.operations.getLength()-1);ctx._source.timestamp = params.ts;",
                "lang": "painless",
                "params": {
                    "ts": date_now
                }
            }
        }

        update_result = self.client.update(ARCHIVE_INDEX, item_id, body)
        print("*** revert OPERATION ***", item_id, update_result)
        check_es_for_error(update_result)
        return (date_now, {"item_id":item_id, "operations":save_operations})


    def revert_all_operations(self, item_id):
        date_now = now()
        save_operations = self.operations(item_id)
        body = {
            "script": {
                "source": "ctx._source.operations = [];ctx._source.timestamp = params.ts;",
                "lang": "painless",
                "params": {
                    "ts": date_now
                }
            }
        }

        update_result = self.client.update(ARCHIVE_INDEX, item_id, body)
        print("*** REVERT-ALL OPERATIONS ***", item_id, update_result)
        check_es_for_error(update_result)
        return (date_now, {"item_id":item_id, "operations":save_operations})




# POST /archive/_update/Weiss%20Memories%2FBox%2013%2FAssorted%20Newspapers%2FIMG_0003.jpg

# POST /archive/_update/Weiss%20Memories%2FBox%2013%2FAssorted%20Newspapers%2FIMG_0003.jpg
# {
#   "script": {
#     "source": "ctx._source.operations.add(params.op);ctx._source.timestamp = params.date;",
#     "lang": "painless",
#     "params": {
#       "op": {
#         "type": "simple-rotate",
#         "degrees": -90
#       },
#       "date":"2020-07-05T15:21:32"
#     }
#   }
# }



# SAMPLE GET RESULT FROM ELASTICSEARCH:  (folder)
#
# {
#     '_index': 'archive',
#     '_type': '_doc',
#     '_id': 'Weiss Memories',
#     '_version': 1,
#     'found': True,
#     '_source': {
#         'storage_path': 'E:\\Weiss Memories',
#         'parent': '_root',
#         'storage_parent': '_root',
#         'type': 'container',
#         'name': 'Weiss Memories',
#         'name_sort1': 'Weiss Memories',
#         'name_sort2': 0,
#         'is_derived': False,
#         'subsumed': False,
#         'desc_md': {
#             'title': 'Weiss Memories'
#         },
#         'operations': []
#     }
# }

# SAMPLE GET RESULT FROM ELASTICSEARCH: (object)
#
# {
#   "_index" : "archive",
#   "_type" : "_doc",
#   "_id" : "Weiss Memories/Box 13/Assorted Newspapers/IMG_0003.jpg",
#   "_version" : 1,
#   "found" : true,
#   "_source" : {
#     "storage_path" : """E:\Weiss Memories\Box 13\Assorted Newspapers\IMG_0003.jpg""",
#     "parent" : "Weiss Memories/Box 13/Assorted Newspapers",
#     "storage_parent" : "Weiss Memories/Box 13/Assorted Newspapers",
#     "type" : "object",
#     "name" : "IMG_0003.jpg",
#     "name_sort1" : "IMG_0003.jpg",
#     "name_sort2" : 0,
#     "is_derived" : false,
#     "subsumed" : false,
#     "storage_md" : {
#       "size" : 18718562,
#       "modified" : "2018-03-10T20:57:08",
#       "created" : "2018-03-10T20:57:08",
#       "ext" : "jpg"
#     },
#     "tech_md" : {
#       "signature" : "e97968eb611ac788fb43f6b2c735ebf6",
#       "dpi" : [
#         600.0,
#         600.0
#       ],
#       "size" : [
#         5100,
#         7015
#       ],
#       "_module_type" : "PIL:JPEG",
#       "mime" : "image/jpeg"
#     },
#     "desc_md" : {
#       "title" : "IMG_0003.jpg"
#     },
#     "operations" : [ ]
#   }
# }



# SAMPLE SEARCH RESULT FROM ELASTICSEARCH:
#
# {
#     'took': 13,
#     'timed_out': False,
#     '_shards': {
#         'total': 1,
#         'successful': 1,
#         'skipped': 0,
#         'failed': 0
#     },
#     'hits': {
#         'total': 2,
#         'max_score': None,
#         'hits': [{
#                 '_index': 'archive',
#                 '_type': '_doc',
#                 '_id': 'Weiss Memories/Box 11',
#                 '_score': None,
#                 '_source': {
#                     'parent': 'Weiss Memories',
#                     'name': 'Box 11',
#                     'type': 'container',
#                     'desc_md': {
#                         'title': 'Box 11'
#                     }
#                 },
#                 'sort': [9223372036854775807, 'Box ', 11]
#             }, {
#                 '_index': 'archive',
#                 '_type': '_doc',
#                 '_id': 'Weiss Memories/Box 13',
#                 '_score': None,
#                 '_source': {
#                     'parent': 'Weiss Memories',
#                     'name': 'Box 13',
#                     'type': 'container',
#                     'desc_md': {
#                         'title': 'Box 13'
#                     }
#                 },
#                 'sort': [9223372036854775807, 'Box ', 13]
#             }
#         ]
#     }
# }


# s.aggs.bucket('per_tag', 'terms', field='tags') \
#     .metric('max_lines', 'max', field='lines')

# response = s.execute()

# for hit in response:
#     print(hit.meta.score, hit.title)

# for tag in response.aggregations.per_tag.buckets:
#     print(tag.key, tag.max_lines.value)


# def update_index(archive_dir):
#     print("UPDATE INDEX (INSIDE)")
#     print("  -  CLIENT: " + str(client))

