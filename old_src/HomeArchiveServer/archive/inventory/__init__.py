import os
import os.path as path
from datetime import datetime
import json
from archive.inventory import filetypes
from utils import dir_utils, file_utils, json_utils

INVENTORY_FILE = "inventory.json"
rebuild_file_count = 0              # pylint: disable=C0103
serious_warning_count = 0           # pylint: disable=C0103

class Inventory:
    def __init__(self, inventory_path):
        """Load the inventory specified by the path into the class. 
        If the file doesn't exist, then return an empty inventory.
        Note that the inventory only contains the files, not the sub-directories.
        
        Properties:
        path -- The location of the inventory file in the storage device
        json -- The JSON representation of the inventory loaded into memory
        contents -- The contents array (an entry for every file)
        map -- A map from item names of child items to their reference in inventory json
        name -- the name of this inventory item (e.g. the folder name)
        """
        global serious_warning_count    # pylint: disable=C0103, W0603
        
        #
        # Check that the "inventory.json" is at the end of the path, if not, add it
        self.path = inventory_path
        if path.basename(self.path).lower() != INVENTORY_FILE:
            self.name = path.basename(self.path)
            self.path = path.join(self.path, INVENTORY_FILE)
        else:
            self.name = path.basename(path.dirname(self.path))

        #
        # If the file doesn't exist, then create an empty inventory
        if not path.exists(self.path):
            self.json = {"contents":[]}
            self.contents = self.json['contents']
            self.item_map = {}
            return
            
        #
        # Load the JSON file
        with open(self.path, "r") as inventory_fp:
            loaded_inventory = json.load(inventory_fp)
            
            schema_results = json_utils.schema_check(
                { "contents":[ { "name":str, "type":str } ] }, 
                loaded_inventory)
            
            if not schema_results[0]:
                serious_warning_count += 1
                raise InventoryError(self, 
                                     "Error:  Inventory file %s has serious schema errors with field %s (message = %s). Can not continue." % 
                                     (self.path, schema_results[1], schema_results[2]) )
                
            self.json = loaded_inventory

        #
        # Create a map of the contents, based on each sub-item's name
        # Also, wrap all of the contents in InventoryItem() classes
        #
        self.contents = []
        self.item_map = {}
        for item_json in self.json.get("contents"):
            name = item_json.get("name") ## This must exist because it was schema checked above
            
            # Skip blank or idden names
            if not name or file_utils.is_hidden(name):
                continue

            item = InventoryItem(item_json)
            self.contents.append(item)
            self.item_map[item.name()] = item

        self.json['contents'] = self.contents


    def write(self):
        """ Write the inventory json back out to the inventory.json file
        """
        #
        # Sort the contents based on item name
        new_contents = sorted(self.contents, key=lambda item: item['name'])
        self.contents = new_contents
        self.json['contents'] = self.contents
        
        # 
        # Perhaps move this to a backup file instead?
        #
        if(path.exists(self.path)):
            os.remove(self.path)

        with open(self.path, "w") as inventory_fp:
            json.dump(self.json, inventory_fp, allow_nan=False, indent=2, sort_keys=False, cls=json_utils.JsonEncoder)


    def __getitem__(self, key):
        return self.item_map[key]

    def __iter__(self):
        return iter(self.contents)

    def exists(self):
        return path.exists(self.path)


    def __contains__(self, item_name):
        return item_name in self.item_map


    def __delitem__(self, key):
        # Is new_item already in the inventory? If so, remove it completely
        if key not in self.item_map:
            return
            
        #
        #  Delete from the map
        del self.item_map[key]
            
        #  There should be only a single entry in the contents array, but because I'm paranoid
        #  scan through the array and gather array indexes of everything with the same name
        indexes = []
        for i in range(0, len(self.contents)):
            item = self.contents[i]
            if item.name() == key:
                indexes.append(i)
                
        # And now delete them all from the contents
        for index in sorted(indexes, key=(lambda x: -x)):
            del self.contents[index]

    def __len__(self):
        return len(self.contents)

    # Anticipated future extension:  Intelligent merging of metadata
    def replace(self, item):
        """Adds an item to the contents. We assume that new_item is an ItemInventory item
        """
        if not isinstance(item,InventoryItem):
            raise ValueError(self, "Tried to add something to the Inventory which was not an InventoryItem (%s)" % str(type(item)))
        
        name = item.name()
        del self[name]

        # It's okay to just append to contents array, since contents will be sorted 
        # before being written out to a new file
        self.contents.append(item)
        self.item_map[name] = item



class InventoryItem(dict):
    def __init__(self, init_val):
        if isinstance(init_val,dict):
            if 'name' not in init_val:
                raise InventoryError(self, "Inventory item missing name attribute", field="name")
            dict.__init__(self, init_val)
        elif isinstance(init_val,str):
            dict.__init__(self, name=init_val)
        else:
            raise ValueError(self, "Inventory item initialized with inappropriate argument %s" % str(init_val))

    def signature(self):
        tech_md = self.get("tech_md")
        if tech_md is None:
            return None
        return tech_md.get("signature")

    def name(self):
        return self['name']
    
    def tech_md(self):
        return self.get("tech_md")



class InventoryError(Exception):
    """Exception raised when the inventory file has a problem of some sort.

    Attributes:
        path -- the path of the inventory.json file which had the conflict
        field -- the metadata field which had the conflict. None if it was the entire item which collided and not a particular field.
        message -- explanation of the error
        item_name -- the item (within the inventory, e.g. the nested file or sub-direcotry) which had the problem
    """

    def __init__(self, inventory_obj, message, field=None, item_name=None):
        super().__init__(message)
        self.path = inventory_obj.path
        self.field = field
        self.item_name = item_name


###
### CONSTRUCTING INVENTORY JSON FILES FOR ALL DIRECTORIES
### 

def build(tree_path, quick=False):
    """Rebuild the inventor for an entire directory tree structure, including the parent and all
    descendents.
    
    Keyword arguments:
    quick -- Specify if a quick check against an existing inventory should be performed. 
    If true, checks last modified date and file size and if they are the same as in the inventory, 
    it doesn't do anything more.
    """
    for dir_path in dir_utils.walk_dirs(tree_path):
        _inventory_contents(dir_path, quick)    



def _inventory_contents(item_path, quick):
    global rebuild_file_count   # pylint: disable=C0103, W0603
    needs_write = False
    print('.', end='')
    # print("Inventory the contents of: " + item_path)
    
    dir_inventory = Inventory(item_path)

    # Scan through the children    
    for item_name in dir_utils.sorted_dir(item_path):
        if item_name == INVENTORY_FILE:
            continue
        if file_utils.is_hidden(item_name):
            continue

        entry_path = path.join(item_path, item_name)
        
        # We don't store sub-directories in the contents (not anymore)
        if path.isdir(entry_path):
            continue
          
        storage_md = file_utils.get_storage_md(entry_path)
        
        #
        # Check to see if the file is the same so we don't need to reprocess it
        if quick and (item_name in dir_inventory):
            entry = dir_inventory[item_name]
            
            sig = entry.signature()
            if (sig is None) or len(sig) < 32:
                pass  #  Signature is invalid, re-build this file
    
            elif json_utils.contained_within(storage_md, entry.get("storage_md"), value_filter=value_filter):
                # If the quick values (last modified, created, size) are the same as in the current inventory, then nothing to do
                continue

            else:
                print("Metadata different: ")
                print("   Source: " + json.dumps(storage_md))
                print("   Dest  : " + json.dumps(entry.get("storage_md")))

        # 
        # Rebuild the metadata
        rebuild_file_count += 1
        item = InventoryItem({
            'name':item_name,
            'type':"digital-file",
            'storage_md':storage_md,
            'tech_md':filetypes.analyze(entry_path)
        })
            
        dir_inventory.replace(item)
        needs_write = True
    
    if needs_write:
        dir_inventory.write()


def value_filter(key, value):
    if key in ("modified", "created"):
        return value[:19]
    else:
        return value


###
### UTILITIES for MANAGING INVENTORY FILES
### 

def removeall(tree_path):
    """Remove all of the inventory.json files from the directory tree."""
    for dir_path in dir_utils.walk_dirs(tree_path):
        inventory_path = path.join(dir_path, INVENTORY_FILE)
        if(path.exists(inventory_path)):
            os.remove(inventory_path)


