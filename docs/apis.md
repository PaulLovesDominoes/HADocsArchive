# APIs Supported

#### GET /api/test

Simple test to see if the API is up and running.

#### GET /api/status

Returns basic statistics about the metadata store.

#### GET /api/item/&lt;path:item_id&gt;

Get the item from the metadata store. If the item is a folder, then return a list of its children.

#### GET /api/operations/fetch/&lt;path:item_id&gt;

Fetch the list of operations already applied to the specified item. 

#### POST /api/operations/execute

Execute the specified composite operation. Details of the operation are specified in the POST body, as a JSON document.

Note that every operation returns a "undo_data" which are, basically, instructions on how to undo the specified operation. This undo_data can be sent to the "undo" api (see below) to undo the operation.

Returns a JSON record:

    {
       "timestamps":[
           {
                "item_id":"<itemid-path>",
                "timestamp":"YYYY-MM-DDTHH:MM:SS"
            },
            .
            .
            .
       ],
       "undo_data":{
           . . . Data needed to undo the operation is stored here . . .
       }
    }

The timestamps show the last-modified timestamp applied to each of the specified items. This should be used to update client-side time-stamps for the cached items to indicate that the images need to be refreshed by the client.

#### POST /api/operations/undo

Process the specified undo instructions. This returns the archive to the prior state before the operation which created the undo command.

The POST body should be a JSON string and must be the undo_data from a prior operation.

#### The structure of the undo data

The structure of the undo data is as follows:

    {
        "type":"<type>;",     // Can be "set" or "op"

        // Only one of "compound_op" or "item_ops" will be included, depending on "type":

        "compound_op": { ... an operator object (see [Operations](operations.md)) ... }  // for type = "op"
        
        "item_ops": [                                                                    // for type = "set"
            {
                "item_id":"<item-id>",
                "operations":[ {... an operator object ... }, ... ]
            }
        ]
    }

Note:  It's possible that the undo structure is empty (an empty java object), which means that there is nothing to undo.

**type** - Specifies the method for processing the undo. For different values of "type":

* type = "op" --> execute an operator (operator specified in the "data")
  * Only for type = "op" will the "op" field will be present, which contains the JSON of the operator to use to undo the action.
  * See [Operations](operations.md) for more information on the operation structure.

* type = "set" --> A list of items each with a list of operations to be restored to the item
  * For "set" the "item_ops" will exist and contain a JSON List, where each element of the list is a JSON object, with the following fields:
    * *item_id* - The Item ID of the item to be set.
    * *operations* - The saved list of operations for the item. To undo the operation for the specified item, replace all of the operations on the item with the specified list.


#### GET /file/&lt;path:item_id&gt;/&lt;size&gt;/&lt;version&gt;

Fetch a specified file from the archive.

* &lt;size&gt; - The size of the file to fetch, either "sm" (small) or "lg" (large). If missing, automatically fetches the small version.
* &lt;version&gt; - The file version to fetch, a number from 0 (original version) to -N- (the version after the specified number of operations). If missing, automatically fetches the latest version of the file

Example (fetch a specified version):

    GET /file/Weiss%20Memories/Box%2013/Assorted%20Newspapers/IMG_0001.jpg/lg/1

or (to fetch the latest version):

    GET /file/Weiss%20Memories/Box%2013/Assorted%20Newspapers/IMG_0001.jpg/lg