# Indexed Metadata Format Description:

"_id":
* Globally unique identifier
* Typically storage path + object name
* OR group path + object name

"type":
* Allowed values:  "object", "container"

"storage_path":
* Path to where the item is located

"name":
* Name of the file if a physical file
* This will be guaranteed to be unique within the storage_folder
* Perhaps this starts with "_" for all derived items

"parent":
* This is the "_id" of the parent
* Parents can be storage folders or groups
* Can change as items are grouped together

"storage_parent":
* The "_id" of the storage parent, never changes

"is_derived":  [IS THIS USED ANYWHERE?]
* true - this is a derived object which was created from one or more other physical objects
* false - this is a physical object on the disk

"subsumed" [IS THIS USED ANYWHERE?]
* true - This object has been subsumed into some other object and should no longer be displayed to the user by default
* false - this object is a primary object which should be displayed to the user

"storage_md":
* Holds metadata from the storage unit for the file
* Sub Fields:
    * "size":
        * Size of the file in bytes
    * "modified":
        * Date the file on disk was last modified
    * "created":
        * Date the file on disk was created
    * "ext":
        * File extension of the file on disk

"tech_md":
* Technical metadata on the contents of the file
* Sub Fields:
    * "signature":
        * MD5 digital signature of the contents of the file
    * "dpi":
        * Number of dots-per-inch for the image
        * An array of two values [x_dpi, y_dpi]
    * "size":
        * Size in pixels of the image
        * An array of two values [x_size, y_size]
    * "_module_type":
        * The module used to interpret the contents of the file
    * "mime":
        * The IANA mime type of the file

"desc_md":
* Descriptive (human created or AI created) metadata for the object
* Sub Fields:
    * "name":
        * The user-friendly name of the file, TBD whether this will ever be used
    * "user_type":
        * The user-friendly type of the file
        * Values:  Scanned File, Letter, Photo, Photo Set, Album, Page, Newspaper Article, Other Printed Material,
                        Receipt, Ticket
    * "description":
        * User entered or AI created description, unstructured text content.

"operations":
* An ordered array of file manipulation operations, not defined inside the index (therefore, not searchable)
* See below for a description of all operations
* Sub Field for each entry:
    * "op":
        * The type of the operation applied

