# Archive Directory Structure

Basic structural rules:

1. An archive is a simple set of nested directories in a storage system.

2. Archive folders represent *physical containers*
    -  For example:
        -  The physical box the pictures were shipped in
        -  A folder papers
        -  A set of pages stapled together
        -  An envelope and its contents
    -  There is no attempt to structure content logically at this stage

3.  Content may be grouped / structured for ease of scanning
    -  For example:
        -  Multiple images may be scanned at once in a single image file
        -  An envelope may be scanned followed by the pages inside that envelope
        -  Multiple envelopes and pages may be lumped into the same folder, organized only by scan order or barcode markers
        -  The front of an photo may be followed by a scan of the back
        -  A newspaper article which is too large to scan on a single machine may be cut into pieces and scanned separately
    -  It will be the software's responsibility to untangle the content and organize it into usefully browsable and connected content

4.  The description metadata for the content will be stored with the content.
    -  In practice, this means that every folder has an "inventory.json" file.

5.  How and where derived content is stored is TBD
    -  Possibilities:
        -  In the archive
        -  In a separate folder which parallels the archive
        -  In a database
    -  Image Manipulation:
        -  Separated images
        -  Grouped images
            -  Front and back of a picture
            -  The envelope and all its contents
            -  Pages from a notebook
        -  Color-corrected or cropped images
        -  Re-assembled images
        -  Redued images for fast browsing
    -  Metadata:
        -  Extracted names, dates, locations, etc.
        -  Facial reconition of people in photos
        -  Location recognition
        -  Transcription (by OCR) of text content


##Top Level

- The name of the archive:  "Weiss Memories"


```
 Directory of H:\482559\Root\Weiss Memories

10/11/2020  09:15 PM    <DIR>          .
02/26/2022  07:44 PM    <DIR>          ..
10/11/2020  10:57 PM    <DIR>          Box 10
10/27/2019  09:20 PM    <DIR>          Box 11
08/12/2020  12:01 AM    <DIR>          Box 12
10/27/2019  09:20 PM    <DIR>          Box 13
08/29/2020  02:47 PM    <DIR>          Box of Abacus Magazines
10/11/2020  09:15 PM                22 inventory.json
               1 File(s)             22 bytes
               7 Dir(s)  2,414,786,162,688 bytes free
```

##Folders

-  Every folder contains an inventory.json listing metadata for that folder.

```
H:\482559\Root\Weiss Memories\Box 11>dir
 Volume in drive H is Recovery
 Volume Serial Number is C48D-E757

 Directory of H:\482559\Root\Weiss Memories\Box 11

10/27/2019  09:20 PM    <DIR>          .
10/11/2020  09:15 PM    <DIR>          ..
10/27/2019  09:20 PM    <DIR>          Bag of Envelopes
10/27/2019  09:20 PM    <DIR>          Bound Letters - 1968
10/27/2019  09:20 PM    <DIR>          Bound Letters - 1969 July Thru December
10/27/2019  09:20 PM    <DIR>          Bound Letters - 1970 July thru December
10/27/2019  09:20 PM    <DIR>          Bound Letters - 1972 Feb. - August
10/27/2019  09:20 PM    <DIR>          Bound Letters - 1972 Sept. - December
10/27/2019  09:20 PM    <DIR>          Bound Letters - 1973 January - June
10/27/2019  09:20 PM    <DIR>          Bound Letters - 1973 July - December
10/27/2019  09:20 PM    <DIR>          Bound Letters - 1974 July - December
10/27/2019  09:20 PM    <DIR>          Bound Letters - 1975 January - July
10/27/2019  09:20 PM    <DIR>          Bound Letters - 1975 July - December
10/27/2019  09:20 PM    <DIR>          Folder - Germany - Austria 12-19-85 - 1-2-86
10/27/2019  09:20 PM    <DIR>          Folder - XMas Opera Tour - 1985
10/27/2019  09:20 PM    <DIR>          Granny Notebooks
10/27/2019  09:20 PM    <DIR>          HECO 1990 Video
10/27/2019  09:20 PM                22 inventory.json
10/27/2019  09:20 PM    <DIR>          Loose Letters - 1972, January Thru
10/27/2019  09:20 PM    <DIR>          Loose Letters 1
10/27/2019  09:20 PM    <DIR>          Mary and Paul Nelson Wedding - Peabody Library Bookmark
10/27/2019  09:20 PM    <DIR>          Michigan Commencement Notebook - 1940
10/27/2019  09:20 PM    <DIR>          Miscellaneous Envelopes of Pictures
10/27/2019  09:20 PM    <DIR>          Miscellaneous Loose Cards and Letters
10/27/2019  09:20 PM    <DIR>          Miscellaneous Loose Letters and Notes
10/27/2019  09:20 PM    <DIR>          Tied Bundle - Carter Letters from Overseas, 1970-1971
10/27/2019  09:20 PM    <DIR>          Tied Bundle - Letters, 1974, Jan-July
10/27/2019  09:20 PM    <DIR>          Tied Bundle - Letters, January through June 1971
10/27/2019  09:20 PM    <DIR>          Tied Bundle - Letters, July Through December 1971
10/27/2019  09:20 PM    <DIR>          Travel and Opera Documents
10/27/2019  09:20 PM    <DIR>          Trip Diaries in Small Notebooks
10/27/2019  09:20 PM    <DIR>          Xmas 1993 - Photos from Marjorie
10/27/2019  09:20 PM    <DIR>          Xmas Photos - 1993
               1 File(s)             22 bytes
              32 Dir(s)  2,414,786,162,688 bytes free
``` 
              
##inventory.json

Holds storage and technical metadata on the files within the folder:

```
{
  "contents": [
    {
      "name": "img841.jpg",
      "type": "digital-file",
      "storage_md": {
        "size": 3803679,
        "modified": "2018-11-25T20:36:49.548673",
        "created": "2018-11-25T20:36:49",
        "ext": "jpg"
      },
      "tech_md": {
        "signature": "4d865d2f17569895eab658edcc93ee8d",
        "dpi": [
          600,
          600
        ],
        "size": [
          5100,
          7019
        ],
        "_module_type": "PIL:JPEG",
        "mime": "image/jpeg"
      }
    },
    {
      "name": "img842.jpg",
      "type": "digital-file",
      "storage_md": {
        "size": 4710473,
        "modified": "2018-11-25T20:38:23.134993",
        "created": "2018-11-25T20:38:23",
        "ext": "jpg"
      },
      "tech_md": {
        "signature": "ee4b52554c21040a674d8b270a38b035",
        "dpi": [
          600,
          600
        ],
        "size": [
          5100,
          7019
        ],
        "_module_type": "PIL:JPEG",
        "mime": "image/jpeg"
      }
    }
  ]
}
```
