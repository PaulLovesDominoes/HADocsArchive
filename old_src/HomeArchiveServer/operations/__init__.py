import os
import sys
import importlib
import json
import werkzeug

import api

FILES_DIR = api.CONFIG['files_root']
ALL_OPS = set(["revert", "revert-all", "rebuild", "rotate", "flip"])

#
## Managing Pipeline Data
#

class PipelineData:
    def __init__(self, item_id:str, size:str, source_version:int, target_version:int):
        self.source_version = source_version
        self.target_version = target_version
        self.size = size
        self.item_id = item_id
        self.data_dict = {}
    
    def get(self, key):
        return self.data_dict.get(key)

    def set(self, key, data):
        self.data_dict[key] = data

    def contains(self,key):
        return key in self.data_dict

    def close(self):
        for key in self.data_dict:
            data = self.data_dict[key]
            if "close" in dir(data):
                data.close()


#
## Managing python modules which contain operator functions
#

MODULE_CACHE = {}

def get_module(op_type):
    if op_type in MODULE_CACHE:
        return MODULE_CACHE[op_type]

    module = None
    if '.' in op_type:
        raise ValueError("Operation name is malformed")

    module = importlib.import_module('.image.' + op_type, "operations")

    MODULE_CACHE[op_type] = module
    return module

def supports_undo(op_type):
    module = get_module(op_type)
    return module.can_undo()

def execute_undo(op, pipeline_data:PipelineData):
    module = get_module(op['type'])
    module.init(pipeline_data)
    module.undo(op, pipeline_data)
    pipeline_data.close()
    
def execute_whole(op, pipeline_data:PipelineData):
    module = get_module(op['type'])
    module.init(pipeline_data)
    module.execute(op, pipeline_data)
    pipeline_data.close()

def execute_for_rebuild(op, pipeline_data:PipelineData):
    module = get_module(op['type'])
    module.init(pipeline_data)
    module.execute(op, pipeline_data)

#
# Execute a compound operator, which is a JSON dictionary with a list of IDs and an operator to apply to all of them
#
def execute_compound_op(compound_op, only_timestamps=False):
    item_ids = compound_op.get('ids')
    if item_ids is None or not isinstance(item_ids, list):
        raise ValueError("List of identifiers in the 'ids' field must exist and be a list", item_ids)

    size = compound_op.get('size')
    op = compound_op.get('op')
    if (op is None) or not isinstance(op, dict) or ("type" not in op) or (op['type'] not in ALL_OPS):
        raise ValueError("Operator is missing or not recognized", compound_op)

    op_type = op['type']

    timestamps = []
    undo_list = []

    for item_id in item_ids:
        timestamp = None
        undo_entry = None

        # Handle the built-in commands:  revert, revert-all, rebuild
        if op_type == 'revert':
            (timestamp, undo_entry) = revert(item_id, size)
        elif op_type == 'revert-all':
            (timestamp, undo_entry) = revert_all(item_id)
        elif op_type == 'rebuild':    ## Return a timestamp for rebuild?
            rebuild(item_id, size, version=api.LATEST_VERSION)
        
        # Handle standard operators
        else:
            try:
                timestamp = execute_standard_op(item_id, op, size)
            except:
                e, v = sys.exc_info()[:2]
                raise(ValueError("Error processing operation | op = %s | type = %s | msg = %s" % (json.dumps(op), str(e.__name__), str(v))))

        if timestamp is not None:
            timestamps.append({"item_id":item_id, "timestamp":timestamp})

        if undo_entry is not None:
            undo_list.append(undo_entry)

    if only_timestamps:
        return {"status_msg":"ok", "timestamps":timestamps}

    if len(timestamps) == 0:   ## There was nothing actually executed (e.g. all reverts were on nothing)
        undo_data = {}
    elif len(undo_list) > 0:
        undo_data = {
            "type":"set",
            "item_ops":undo_list
        }
    else:
        undo_data = {
            "type":"op",
            "compound_op":{
                "ids":item_ids,
                "size":size,
                "op":{
                    "type":"revert"
                }
            }
        }

    return {"status_msg":"ok", "timestamps":timestamps, "undo_data":undo_data}


def undo(undo_data):
    timestamps = None

    # Nothing to undo, so do nothing
    if len(undo_data) == 0:
        return {"status_msg":"ok", "timestamps":[]}

    undo_type = undo_data['type']
    if undo_type == 'set':
        timestamps = []
        for undo_entry in undo_data['item_ops']:
            item_id = undo_entry['item_id']
            timestamp = api.MD_STORE.set_operations(item_id, undo_entry['operations'])
            timestamps.append({"item_id":item_id, "timestamp":timestamp})
        return {"status_msg":"ok", "timestamps":timestamps}

    elif undo_type == 'op':
        return execute_compound_op(undo_data['compound_op'], only_timestamps=True)

    else:
        raise ValueError("Undo data incorrect, does not contain an accepted undo type", undo_type)


def remove_all_sizes_of_version(item_id, version):
    if version <= 0:  # Never remove the original!
        return

    for size in api.SIZES:
        file_to_remove = api.id_to_file2(item_id, size, version)
        if os.path.exists(file_to_remove):
            os.remove(file_to_remove)


def execute_standard_op(item_id, op, size):
    operations = api.get_and_check_operations(item_id)

    from_version = len(operations)
    from_file = api.id_to_file2(item_id, size, from_version)

    to_version = from_version+1
    remove_all_sizes_of_version(item_id, to_version)
    
    # If the from_file exists
    if os.path.exists(from_file):
        pipeline_data = PipelineData(item_id, size, source_version=from_version, target_version=to_version)
        execute_whole(op, pipeline_data)
        timestamp_data = api.MD_STORE.add_operation(item_id, op)

        # Only keep two versions around, the current one and one prior
        if (from_version-1) > 0:
            remove_all_sizes_of_version(item_id, from_version-1)

    # If the from_file does not exist, we need to re-build
    else:
        # First, add the new operation
        timestamp_data = api.MD_STORE.add_operation(item_id, op)

        # Now, rebuild to latest
        rebuild(item_id, size, version=api.LATEST_VERSION)

    return timestamp_data


#
## Implement the built-in commands:  revert, revert-all, rebuild
#

def revert_all(item_id:str):
    operations = api.get_and_check_operations(item_id)
    target_version = len(operations)+1  # Go one beyond the maximum number, just to be safe

    # Remove all sizes of all modified files
    for v in range(1, target_version+1):
        remove_all_sizes_of_version(item_id, v)
    
    # Remove all operations from the item
    return api.MD_STORE.revert_all_operations(item_id)


def revert(item_id:str, size:str):
    operations = api.get_and_check_operations(item_id)
    if len(operations) < 1:
        return  (None, None) ## Nothing to revert

    op_to_revert = operations[-1]
    op_type = op_to_revert['type']

    to_version = len(operations)-1
    to_file = api.id_to_file2(item_id, size, to_version)      #   TO = the target, what we want to get to 
    from_file = api.id_to_file2(item_id, size, to_version+1)  # FROM = the file which needs to be reverted

    # OPTION 1: The to_file already exists -> just use it
    if to_version == 0 or os.path.exists(to_file):
        pass

    # OPTION 2:  The from_file exists and the op supports "revert" -> Execute the revert
    elif supports_undo(op_type) and os.path.exists(from_file):
        pipeline_data = PipelineData(item_id, size, source_version=to_version+1, target_version=to_version)
        execute_undo(op_to_revert, pipeline_data)

    # OPTION 3:  The prior file exists -> Execute the OP from prior_version -> to_version
    elif os.path.exists(api.id_to_file2(item_id, size, to_version-1)):
        pipeline_data = PipelineData(item_id, size, source_version=to_version-1, target_version=to_version)
        execute_whole(operations[-2], pipeline_data)

    # OPTION 4:  There is no useful file -> Rebuild from scratch
    else:
        rebuild(item_id, size, version=to_version)

    # Clean up the file which was reverted, which is now no longer valid
    remove_all_sizes_of_version(item_id, to_version+1)

    return api.MD_STORE.revert_operation(item_id)


def rebuild(item_id, size, version=api.LATEST_VERSION):
    if version == 0:  ## Nothing to do, this version always exists
        file_to_return = api.id_to_file2(item_id, size, version)
        if not os.path.exists(file_to_return):
            raise werkzeug.exceptions.NotFound("Requested file does not exist" + str((item_id, size, version)) )
        return file_to_return

    operations = api.get_and_check_operations(item_id)

    if version == api.LATEST_VERSION:
        version = len(operations)
    if version > len(operations):
        raise ValueError("Version number is too large, there is no version with that number", item_id, size, version)

    file_to_return = api.id_to_file2(item_id, size, version)

    if os.path.exists(file_to_return):
        return file_to_return

    pipeline_data = PipelineData(item_id, size, 0, version)
    for i, op in enumerate(operations):
        execute_for_rebuild(op, pipeline_data)
        if i+1 == version:
            break

    pipeline_data.close()

    if not os.path.exists(file_to_return):
        raise werkzeug.exceptions.InternalServerError("Tried to create file, but for some reason it was not created" + str((item_id, size, version)) )


    return file_to_return

