# APIs Supported

#### GET /api/test

Simple test to see if the API is up and running.

```
C:\dev\HomeArchiveUI>curl http://localhost:5000/api/test
{"status_msg":"ok","test":"completed"}
```

#### GET /api/status

Returns basic statistics about the metadata store.

```
C:\dev\HomeArchiveUI>curl http://localhost:5000/api/status
{"server_time":"2026-12-06T14:21:59","status_msg":"ok","total_files":15587,"total_folders":327,"total_records":10000}
```

#### GET /api/item/&lt;path:item_id&gt;

Get the item from the metadata store. If the item is a folder, then return a list of its children.

```
C:\dev\HomeArchiveUI>curl "http://localhost:5000/api/item/Weiss%20Memories"
{"_id":"Weiss Memories","children":[{"_id":"Weiss Memories/Box 10","desc_md":{"title":"Box 10"},"name":"Box 10","parent":"Weiss Memories","type":"container"},{"_id":"Weiss Memories/Box 11","desc_md":{"title":"Box 11"},"name":"Box 11","parent":"Weiss Memories","type":"container"},{"_id":"Weiss Memories/Box 12","desc_md":{"title":"Box 12"},"name":"Box 12","parent":"Weiss Memories","type":"container"},{"_id":"Weiss Memories/Box 13","desc_md":{"title":"Box 13"},"name":"Box 13","parent":"Weiss Memories","type":"container"},{"_id":"Weiss Memories/Box of Abacus Magazines","desc_md":{"title":"Box of Abacus Magazines"},"name":"Box of Abacus Magazines","parent":"Weiss Memories","type":"container"}],"desc_md":{"title":"Weiss Memories"},"name":"Weiss Memories","operations":[{"degrees":-90,"timestamp":"2020-07-04T15:49:39","type":"simple-rotate"}],"parent":"_root","status_msg":"ok","storage_parent":"_root","storage_path":"E:\\Weiss Memories","took":17,"type":"container"}


C:\dev\HomeArchiveUI>curl "http://localhost:5000/api/item/Weiss%20Memories/Box%2010"
{"_id":"Weiss Memories/Box 10","children":[{"_id":"Weiss Memories/Box 10/Addresses and Notes - PA - Late 60s","desc_md":{"title":"Addresses and Notes - PA - Late 60s"},"name":"Addresses and Notes - PA - Late 60s","parent":"Weiss Memories/Box 10","type":"container"},{"_id":"Weiss Memories/Box 10/Laniolu Letters","desc_md":{"title":"Laniolu Letters"},"name":"Laniolu Letters","parent":"Weiss Memories/Box 10","type":"container"},{"_id":"Weiss Memories/Box 10/Loose Photo - Carter - 1968","desc_md":{"title":"Loose Photo - Carter - 1968"},"name":"Loose Photo - Carter - 1968","parent":"Weiss Memories/Box 10","type":"container"},{"_id":"Weiss Memories/Box 10/Monthly - 1965","desc_md":{"title":"Monthly - 1965"},"name":"Monthly - 1965","parent":"Weiss Memories/Box 10","type":"container"},{"_id":"Weiss Memories/Box 10/Monthly - 1966","desc_md":{"title":"Monthly - 1966"},"name":"Monthly - 1966","parent":"Weiss Memories/Box 10","type":"container"},{"_id":"Weiss Memories/Box 10/Monthly - 1967","desc_md":{"title":"Monthly - 1967"},"name":"Monthly - 1967","parent":"Weiss Memories/Box 10","type":"container"},{"_id":"Weiss Memories/Box 10/Monthly - 1968","desc_md":{"title":"Monthly - 1968"},"name":"Monthly - 1968","parent":"Weiss Memories/Box 10","type":"container"},{"_id":"Weiss Memories/Box 10/Monthly - 1969","desc_md":{"title":"Monthly - 1969"},"name":"Monthly - 1969","parent":"Weiss Memories/Box 10","type":"container"},{"_id":"Weiss Memories/Box 10/Monthly - 1970","desc_md":{"title":"Monthly - 1970"},"name":"Monthly - 1970","parent":"Weiss Memories/Box 10","type":"container"},{"_id":"Weiss Memories/Box 10/Monthly - 1971","desc_md":{"title":"Monthly - 1971"},"name":"Monthly - 1971","parent":"Weiss Memories/Box 10","type":"container"},{"_id":"Weiss Memories/Box 10/Monthly - 1972","desc_md":{"title":"Monthly - 1972"},"name":"Monthly - 1972","parent":"Weiss Memories/Box 10","type":"container"},{"_id":"Weiss Memories/Box 10/Monthly - 1973","desc_md":{"title":"Monthly - 1973"},"name":"Monthly - 1973","parent":"Weiss Memories/Box 10","type":"container"},{"_id":"Weiss Memories/Box 10/Monthly - 1974","desc_md":{"title":"Monthly - 1974"},"name":"Monthly - 1974","parent":"Weiss Memories/Box 10","type":"container"},{"_id":"Weiss Memories/Box 10/Monthly - 1975","desc_md":{"title":"Monthly - 1975"},"name":"Monthly - 1975","parent":"Weiss Memories/Box 10","type":"container"},{"_id":"Weiss Memories/Box 10/Monthly - 1976","desc_md":{"title":"Monthly - 1976"},"name":"Monthly - 1976","parent":"Weiss Memories/Box 10","type":"container"},{"_id":"Weiss Memories/Box 10/Monthly - 1977","desc_md":{"title":"Monthly - 1977"},"name":"Monthly - 1977","parent":"Weiss Memories/Box 10","type":"container"},{"_id":"Weiss Memories/Box 10/Monthly - 1978","desc_md":{"title":"Monthly - 1978"},"name":"Monthly - 1978","parent":"Weiss Memories/Box 10","type":"container"},{"_id":"Weiss Memories/Box 10/Monthly - 1979","desc_md":{"title":"Monthly - 1979"},"name":"Monthly - 1979","parent":"Weiss Memories/Box 10","type":"container"},{"_id":"Weiss Memories/Box 10/Monthly - 1980","desc_md":{"title":"Monthly - 1980"},"name":"Monthly - 1980","parent":"Weiss Memories/Box 10","type":"container"},{"_id":"Weiss Memories/Box 10/Monthly - 1981","desc_md":{"title":"Monthly - 1981"},"name":"Monthly - 1981","parent":"Weiss Memories/Box 10","type":"container"},{"_id":"Weiss Memories/Box 10/Monthly - 1982","desc_md":{"title":"Monthly - 1982"},"name":"Monthly - 1982","parent":"Weiss Memories/Box 10","type":"container"},{"_id":"Weiss Memories/Box 10/Monthly - 2001","desc_md":{"title":"Monthly - 2001"},"name":"Monthly - 2001","parent":"Weiss Memories/Box 10","type":"container"},{"_id":"Weiss Memories/Box 10/Monthly - 1984-1986","desc_md":{"title":"Monthly - 1984-1986"},"name":"Monthly - 1984-1986","parent":"Weiss Memories/Box 10","type":"container"},{"_id":"Weiss Memories/Box 10/Monthly - 1987-1989","desc_md":{"title":"Monthly - 1987-1989"},"name":"Monthly - 1987-1989","parent":"Weiss Memories/Box 10","type":"container"},{"_id":"Weiss Memories/Box 10/Monthly - 1996-1997","desc_md":{"title":"Monthly - 1996-1997"},"name":"Monthly - 1996-1997","parent":"Weiss Memories/Box 10","type":"container"},{"_id":"Weiss Memories/Box 10/Monthly - 1998-2000","desc_md":{"title":"Monthly - 1998-2000"},"name":"Monthly - 1998-2000","parent":"Weiss Memories/Box 10","type":"container"},{"_id":"Weiss Memories/Box 10/Monthly - 2002-2004","desc_md":{"title":"Monthly - 2002-2004"},"name":"Monthly - 2002-2004","parent":"Weiss Memories/Box 10","type":"container"},{"_id":"Weiss Memories/Box 10/Monthly - 2005-2007","desc_md":{"title":"Monthly - 2005-2007"},"name":"Monthly - 2005-2007","parent":"Weiss Memories/Box 10","type":"container"},{"_id":"Weiss Memories/Box 10/Photo Album - 1996 - no 3","desc_md":{"title":"Photo Album - 1996 - no 3"},"name":"Photo Album - 1996 - no 3","parent":"Weiss Memories/Box 10","type":"container"},{"_id":"Weiss Memories/Box 10/Photo Album - 70s-80s","desc_md":{"title":"Photo Album - 70s-80s"},"name":"Photo Album - 70s-80s","parent":"Weiss Memories/Box 10","type":"container"},{"_id":"Weiss Memories/Box 10/Photo Album - Cards - 1999 - 5x7 - no 1","desc_md":{"title":"Photo Album - Cards - 1999 - 5x7 - no 1"},"name":"Photo Album - Cards - 1999 - 5x7 - no 1","parent":"Weiss Memories/Box 10","type":"container"},{"_id":"Weiss Memories/Box 10/Photo Album - Cards 2000-2001","desc_md":{"title":"Photo Album - Cards 2000-2001"},"name":"Photo Album - Cards 2000-2001","parent":"Weiss Memories/Box 10","type":"container"},{"_id":"Weiss Memories/Box 10/Photo Album - Eve and Tims Wedding","desc_md":{"title":"Photo Album - Eve and Tims Wedding"},"name":"Photo Album - Eve and Tims Wedding","parent":"Weiss Memories/Box 10","type":"container"},{"_id":"Weiss Memories/Box 10/Photo Album - New Zealand and Australia - no 3","desc_md":{"title":"Photo Album - New Zealand and Australia - no 3"},"name":"Photo Album - New Zealand and Australia - no 3","parent":"Weiss Memories/Box 10","type":"container"},{"_id":"Weiss Memories/Box 10/Photo Album - SW Cruise 2001 - v1","desc_md":{"title":"Photo Album - SW Cruise 2001 - v1"},"name":"Photo Album - SW Cruise 2001 - v1","parent":"Weiss Memories/Box 10","type":"container"},{"_id":"Weiss Memories/Box 10/Photo Album - SW Cruise 2001 - v2","desc_md":{"title":"Photo Album - SW Cruise 2001 - v2"},"name":"Photo Album - SW Cruise 2001 - v2","parent":"Weiss Memories/Box 10","type":"container"},{"_id":"Weiss Memories/Box 10/Photo Album - SW Cruise 2001 - v3","desc_md":{"title":"Photo Album - SW Cruise 2001 - v3"},"name":"Photo Album - SW Cruise 2001 - v3","parent":"Weiss Memories/Box 10","type":"container"},{"_id":"Weiss Memories/Box 10/Photo Album - SW Cruise 2001 - v4","desc_md":{"title":"Photo Album - SW Cruise 2001 - v4"},"name":"Photo Album - SW Cruise 2001 - v4","parent":"Weiss Memories/Box 10","type":"container"},{"_id":"Weiss Memories/Box 10/Photo Album - SW Cruise 2001 - v2 - Billie's Photos","desc_md":{"title":"Photo Album - SW Cruise 2001 - v2 - Billie's Photos"},"name":"Photo Album - SW Cruise 2001 - v2 - Billie's Photos","parent":"Weiss Memories/Box 10","type":"container"},{"_id":"Weiss Memories/Box 10/Photo Album - Vicki and Alan's Wedding - 1998 - vol2","desc_md":{"title":"Photo Album - Vicki and Alan's Wedding - 1998 - vol2"},"name":"Photo Album - Vicki and Alan's Wedding - 1998 - vol2","parent":"Weiss Memories/Box 10","type":"container"},{"_id":"Weiss Memories/Box 10/Photo Album - Weddings","desc_md":{"title":"Photo Album - Weddings"},"name":"Photo Album - Weddings","parent":"Weiss Memories/Box 10","type":"container"},{"_id":"Weiss Memories/Box 10/Photo Album - no 3 - 1998 - no 1 - 1999","desc_md":{"title":"Photo Album - no 3 - 1998 - no 1 - 1999"},"name":"Photo Album - no 3 - 1998 - no 1 - 1999","parent":"Weiss Memories/Box 10","type":"container"},{"_id":"Weiss Memories/Box 10/Photo Album - no 4 - 1996 - 1997","desc_md":{"title":"Photo Album - no 4 - 1996 - 1997"},"name":"Photo Album - no 4 - 1996 - 1997","parent":"Weiss Memories/Box 10","type":"container"},{"_id":"Weiss Memories/Box 10/Photo Book - 1963","desc_md":{"title":"Photo Book - 1963"},"name":"Photo Book - 1963","parent":"Weiss Memories/Box 10","type":"container"}],"desc_md":{"title":"Box 10"},"name":"Box 10","operations":[],"parent":"Weiss Memories","status_msg":"ok","storage_parent":"Weiss Memories","storage_path":"E:\\Weiss Memories\\Box 10","took":11,"type":"container"}

C:\dev\HomeArchiveUI>curl "http://localhost:5000/api/item/Weiss%20Memories/Box%2010/Monthly%20-%201976/IMG_0021.jpg"
{"_id":"Weiss Memories/Box 10/Monthly - 1976/IMG_0021.jpg","children":null,"desc_md":{"title":"IMG_0021.jpg"},"name":"IMG_0021.jpg","operations":[],"parent":"Weiss Memories/Box 10/Monthly - 1976","status_msg":"ok","storage_md":{"created":"2020-08-22T20:39:58","ext":"jpg","modified":"2020-08-22T20:39:58","size":7162946},"storage_parent":"Weiss Memories/Box 10/Monthly - 1976","storage_path":"E:\\Weiss Memories\\Box 10\\Monthly - 1976\\IMG_0021.jpg","tech_md":{"_module_type":"PIL:JPEG","dpi":[600,600],"mime":"image/jpeg","signature":"b078a8b4a199132499768a9789199f9c","size":[5100,7015]},"took":0,"type":"object"}
```



#### GET /api/operations/fetch/&lt;path:item_id&gt;

Fetch the list of operations already applied to the specified item. 

```
C:\dev\HomeArchiveUI>curl "http://localhost:5000/api/operations/fetch/Weiss%20Memories/Box%2010/Monthly%20-%201976/IMG_0021.jpg"
[]
```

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
