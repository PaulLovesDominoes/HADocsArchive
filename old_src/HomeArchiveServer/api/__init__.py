import os.path
from enum import Enum
import werkzeug
import mdstore

class WhichFile(Enum):
    ORIGINAL = 1
    MODIFIED = 2
    LATEST = 3
    TEMP = 4

CONFIG = {'files_root': "C:\\HADerived"}
MD_STORE = mdstore.MetadataStore()
SIZES = ["sm", "lg"]
LATEST_VERSION = -1

def abs_root():
    return os.path.abspath(CONFIG['files_root'])


def check_size(size:str):
    if size not in SIZES:
        raise werkzeug.exceptions.BadRequest("Illegal size specified")

def check_id(item_id:str):
    if not item_id or item_id == "" or type(item_id) != str:
        raise werkzeug.exceptions.BadRequest("Illegal item identifier specified - Item ID is insignificant")

    item_id_parts = item_id.split('/')

    # First test:  No weird characters?
    for item_part in item_id_parts:
        if not item_part or '\\' in item_part or item_part.startswith('.'):
            raise werkzeug.exceptions.BadRequest("Illegal item identifier specified - backslashes or leading periods detected in item part or item part missing (// is not allowed inside item ID, trailing / is not allowed)")

    # # Second test:  Valid extension?
    # _, ext = os.path.splitext(item_id)
    # if(ext == "" or not ext or len(ext) <= 1 ):
    #     raise werkzeug.exceptions.BadRequest("Illegal item identifier for object file in archive specified (they must all have extensions, no specified)")

    abs_path = os.path.abspath(os.path.join(abs_root(), item_id))

    # Third test:  Result path is inside of the specified file root?
    if(len(os.path.commonpath([abs_root(), abs_path])) < len(abs_root())):
        raise werkzeug.exceptions.BadRequest("Illegal item identifier specified - resulting absolute path outside of derived directory")


#
# New methods which use Version #
#

def id_to_file2(item_id: str, size: str, version: int):
    if version < 0:
        raise ValueError("Version is less than zero when checking for a file, it must be resolved to an actual number before this", item_id, size, version)

    item_id_parts = item_id.split('/')
    file = item_id_parts[-1]
    file_prefix = "/".join( item_id_parts[:-1] + [file.replace('.','_')] )

    # Return the original file for version = 0
    if version is None or version == 0:
        return os.path.abspath(os.path.join(abs_root(), file_prefix + "_" + size + ".jpg"))
    else:
        return os.path.abspath( os.path.join(abs_root(), "%s_%s_v%d.jpg" % (file_prefix, size, version)) )


def version_exists(item_id: str, size: str, version: int):
    return os.path.exists(id_to_file2(item_id, size, version))

#
# Getting and checking operations
#

def get_and_check_operations(item_id:str):
    operations = MD_STORE.operations(item_id)

    if (operations is None) or (not isinstance(operations, list)):
        raise ValueError("List of operations in the metadata store is not a list", item_id, size)

    return operations

