/*** ERROR HANDLING and STATUS MESSAGES ***/

export interface MdErrorResponse {
    md_error: MdError;
}

export class MdError {
    status: number;
    status_text: string;
    message: string;
}

export class MdStatus implements MdErrorResponse {
    md_error: MdError;

    server_time: string;
    total_records: number;
    total_files: number;
    total_folders: number;
}

/*** NAVIGATION:  ITEMS, FOLDERS, OBJECTS ***/

export class MdItem implements MdErrorResponse {
    _id: string;
    md_error: MdError;
    status_msg: string;
    took: number;
    type: string;
    parent: string;
    name: string;
    timestamp: string;
    storage_parent: string;
    storage_path: string;

    hasError(): boolean {
        return ('md_error' in this) && (this.md_error != null);
    }
}

export class MdFolder extends MdItem {
    constructor(private data:object) {
      super();
      Object.assign(this, data);
    }

    position: [number, number];
    children: Array<MdFolderItem>;
}

export class MdFolderItem {
    _id: string;
    type: string;
    name: string;
    parent: string;
    timestamp: string;

    selected: boolean;
    displayNum: number;

    desc_md: any;
    tech_md: any;
}

export class MdObject extends MdItem {
    constructor(private data:object) {
        super();
        Object.assign(this, data);
    }

    desc_md: any;
    storage_md: any;
    tech_md: any;

    operations: Array<MdOperation>;
}


/*** OPERATIONS ***/

export class MdOperation {
    type: string;

    [x: string]: any;
}

export class MdCompoundOp {
    ids:Array<string>;
    size:string;
    op:MdOperation;
}

export class MdItemOp {
    item_id:string;
    operations:Array<MdOperation>;
}

export class MdUndoData {
    type:string;
    compound_op:MdCompoundOp;
    item_ops:Array<MdItemOp>;
}

export class MdItemTimestamp {
    item_id:string;
    timestamp:string;
}

export class MdExecuteStatus implements MdErrorResponse {
    constructor(private data:object, home_item:string) {
        Object.assign(this, data);
        this.home_item = home_item;
    }

    md_error: MdError;

    status_msg: string;
    home_item: string;
    timestamps:Array<MdItemTimestamp>;
    undo_data:any;

    hasError(): boolean {
        return ('md_error' in this) && (this.md_error != null);
    }
}

/*** UNDO and REDO ***/

export interface MdUndoSnapshot {
    [index:string]: MdItem;
}


export class MdUndoAction {
    // The page that was visited when the action took place
    home_id: string;
    size:string;

    // For standard operations, we save the operation performed and the affected IDs
    affected_ids: Array<string>;
    op: MdOperation;

    undo_data:any;
}


/* Example metadata from the API server:

FOR AN OBJECT:

{
    "_id": "Weiss Memories/Box 13/Assorted Newspapers/IMG_0003.jpg",
    "children": null,
    "content": {
        "desc_md": {
            "title": "IMG_0003.jpg"
        },
        "is_derived": false,
        "operations": [],
        "storage_md": {
            "created": "2018-03-10T20:57:08",
            "ext": "jpg",
            "modified": "2018-03-10T20:57:08",
            "size": 18718562
        },
        "subsumed": false,
        "tech_md": {
            "_module_type": "PIL:JPEG",
            "dpi": [600.0, 600.0],
            "mime": "image/jpeg",
            "signature": "e97968eb611ac788fb43f6b2c735ebf6",
            "size": [5100, 7015]
        }
    },
    "name": "IMG_0003.jpg",
    "parent": "Weiss Memories/Box 13/Assorted Newspapers",
    "status_msg": "ok",
    "storage_parent": "Weiss Memories/Box 13/Assorted Newspapers",
    "storage_path": "E:\\Weiss Memories\\Box 13\\Assorted Newspapers\\IMG_0003.jpg",
    "took": 0,
    "type": "object"
}


**** FOR A FOLDER ****

{
    "_id": "Weiss Memories/Box 13/Assorted Newspapers",
    "children": [{
            "_id": "Weiss Memories/Box 13/Assorted Newspapers/IMG_0000.jpg",
            "desc_md": {
                "title": "IMG_0000.jpg"
            },
            "name": "IMG_0000.jpg",
            "parent": "Weiss Memories/Box 13/Assorted Newspapers",
            "tech_md": {
                "mime": "image/jpeg"
            },
            "type": "object"
        }, {
            "_id": "Weiss Memories/Box 13/Assorted Newspapers/IMG_0001.jpg",
            "desc_md": {
                "title": "IMG_0001.jpg"
            },
            "name": "IMG_0001.jpg",
            "parent": "Weiss Memories/Box 13/Assorted Newspapers",
            "tech_md": {
                "mime": "image/jpeg"
            },
            "type": "object"
        }, {
            "_id": "Weiss Memories/Box 13/Assorted Newspapers/IMG_0002.jpg",
            "desc_md": {
                "title": "IMG_0002.jpg"
            },
            "name": "IMG_0002.jpg",
            "parent": "Weiss Memories/Box 13/Assorted Newspapers",
            "tech_md": {
                "mime": "image/jpeg"
            },
            "type": "object"
        }, {
            "_id": "Weiss Memories/Box 13/Assorted Newspapers/IMG.jpg",
            "desc_md": {
                "title": "IMG.jpg"
            },
            "name": "IMG.jpg",
            "parent": "Weiss Memories/Box 13/Assorted Newspapers",
            "tech_md": {
                "mime": "image/jpeg"
            },
            "type": "object"
        }, {
            "_id": "Weiss Memories/Box 13/Assorted Newspapers/IMG_0003.jpg",
            "desc_md": {
                "title": "IMG_0003.jpg"
            },
            "name": "IMG_0003.jpg",
            "parent": "Weiss Memories/Box 13/Assorted Newspapers",
            "tech_md": {
                "mime": "image/jpeg"
            },
            "type": "object"
        }
    ],
    "content": {
        "desc_md": {
            "title": "Assorted Newspapers"
        },
        "is_derived": false,
        "operations": [],
        "subsumed": false
    },
    "name": "Assorted Newspapers",
    "parent": "Weiss Memories/Box 13",
    "status_msg": "ok",
    "storage_parent": "Weiss Memories/Box 13",
    "storage_path": "E:\\Weiss Memories\\Box 13\\Assorted Newspapers",
    "took": 1,
    "type": "container"
}


*/


/*
      {
        "_index" : "archive",
        "_type" : "_doc",
        "_id" : "Weiss Memories/Box 11/Tied Bundle - Letters, 1974, Jan-July/IMG_0681.JPG",
        "_score" : 1.0,
        "_source" : {
          "storage_path" : """E:\Weiss Memories\Box 11\Tied Bundle - Letters, 1974, Jan-July\IMG_0681.JPG""",
          "parent" : "Weiss Memories/Box 11/Tied Bundle - Letters, 1974, Jan-July",
          "storage_parent" : "Weiss Memories/Box 11/Tied Bundle - Letters, 1974, Jan-July",
          "type" : "object",
          "name" : "IMG_0681.JPG",
          "name_sort1" : "IMG_0681.JPG",
          "name_sort2" : 0,
          "is_derived" : false,
          "subsumed" : false,
          "storage_md" : {
            "size" : 5015718,
            "modified" : "2018-11-03T20:18:40",
            "created" : "2018-11-03T20:40:59",
            "ext" : "JPG"
          },
          "tech_md" : {
            "signature" : "09ad61bba5fa4a43a1acdf13e3c5f72b",
            "dpi" : [
              180.0,
              180.0
            ],
            "size" : [
              5152,
              3864
            ],
            "_module_type" : "PIL:JPEG",
            "mime" : "image/jpeg"
          },
          "desc_md" : {
            "title" : "IMG_0681.JPG"
          },
          "operations" : [ ]
        }
      },
*/

