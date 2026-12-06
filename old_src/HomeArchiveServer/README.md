# Micro Archive Server

This is an API server for managing content archives, typically scanned images from archival projects.

## Some Terminology

* "Item" - Is an item in the archive. Can be an image, a folder, a video, or something else.

    Items can have metadata and operations associated with them.
    Items are typically associated with a physical place in the archive (e.g. a storage folder), but not always.

* "Operation" - Is some manipulation of an item.

    This can be a manipulation of the item itself (e.g. rotate an image) or of the metadata.

* Composite Operations - Is an operation which is performed on a list of items


# For More Information

[APIs](doc/apis.md) - Detailed information on operations which can be performed on items

[Operations](doc/operations.md) - Detailed information on operations which can be performed on items

[Metadata Format](doc/metadata_format.md) - Description of indexed metadata format

