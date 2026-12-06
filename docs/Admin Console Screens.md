# Admin Console Screens:

A console-based admin tool was created (in python) to manage the archive.

Terminology:
-  Source - Where content is stored by ingestion (e.g. the scanners)
-  Archive - The archive directory
-  Backup - A backup of the archive directory

##Home

-------------------------------------------
  Source: D:\Weiss Memories
---------------- MAIN MENU ----------------
 0. Show Settings
 1. Choose Source
 2. Statistics
 3. Update Source -> Archive (with prompting)
 4. Update Archive -> Backup (with prompting)
 5. Update Source -> Archive -> Backup
    (all at once, no prompting)
 6. Remove Hidden Files in the Archive
 7. Check File Metadata
 8. Remove Source Content
    (you will be prompted for directories to delete)
 9. Create Large Renditions in Archive
10. Extract image list from Archive for Post Processing
11. Update the index with the latest Archive files
12. Count & Remove Renditions from archive
13. Create all renditions in derived storage
14. Search archive for files
-------------------------------------------
Enter Option ('Q' to quit) ->



##Show Settings

Shows the registered archives and backups.

Enter Option ('Q' to quit) -> 0


SOURCES:
    1: D:\Weiss Memories
    2: N:\
    3: O:\

CURRENT SOURCE: D:\Weiss Memories
       ARCHIVE: E:\Weiss Memories
        BACKUP: F:\Weiss Memories

Settings are currently hard-coded in python.


##Choose Source

Chooses an archive to work with.

Enter Option ('Q' to quit) -> 1

Choose Source:
    1: D:\Weiss Memories
    2: N:\
    3: O:\
    

##Statistics

Shows statistics on the registered archive.

Enter Option ('Q' to quit) -> 2

Source:
    Path: D:\Weiss Memories
ADDED:
    Dirs: 29
   Files: 1480 (0 hidden)
          322,891,988,775 total bytes
UPDATED:
   Files: 0
DELETED:
    Dirs: 0
   Files: 0
          0 total bytes

Archive:

    Path: E:\Weiss Memories
          <Directory does not exist>

Backup:

    Path: F:\Weiss Memories
          <Directory does not exist>


##Update Source -> Archive (with prompting)

Copies files from the source folders into the archive and builds the inventory.json metadata.

##Update Archive -> Backup (with prompting)

Updates the backup with any updates to the archive made since the last update

##Update Source -> Archive -> Backup
    (all at once, no prompting)

Updates the archive from the source, then updates the backup all in one step.

##Remove Hidden Files in the Archive

Removes hidden files (e.g. files which start with ".") from the archive, such as Macintosh thumbnail files.

##Check File Metadata

Checks the file metadata against the inventory for any that are missing.

##Remove Source Content
    (you will be prompted for directories to delete)

Removes the content from the source directories. This should be done *after* the files have been copied into the archive.

##Create Large Renditions in Archive

Creates smaller image renditions for faster browsing in an "_renditions" directory.

##Extract image list from Archive for Post Processing

Extracts a complete list of all images into a file

##Update the index with the latest Archive files

Updates the search engine index based on archive updates

##Count & Remove Renditions from archive

Removes all renditions from the archive

##Create all renditions in derived storage

Creates all renditions in a separate derived storage location

##Search archive for files

Takes a folder of files and searches for those files by MD5 digital signature in the archive. (for determining if a source has been ingested yet or not).





