"""Archive package. High level archive management utilities, mostly around copying files
and making sure that inventories are kept up-to-date across multiple sources, the archive
and the backup.
""" 
import json
import os
from os import path
import shutil
import sys
import time
from datetime import datetime
from enum import Enum, auto

from archive import inventory
from archive.inventory import filetypes
from utils import dir_utils, file_utils, json_utils

# chose an implementation, depending on os
if os.name == 'nt': #sys.platform == 'win32':
    from archive.extensions_win32 import copy_remaining_file_attributes  # pylint: disable=C0412
elif os.name == 'posix':
    from archive.extensions_posix import copy_remaining_file_attributes  # pylint: disable=C0412
elif os.name == 'java':
    from archive.extensions_java import copy_remaining_file_attributes  # pylint: disable=C0412
else:
    raise Exception("Sorry: no implementation for your platform ('%s') available" % os.name)

###
### Thoughts & Design
###
#
# When copying from one directory to another, the number of changes required are determined and then the
# files are copied.
#
# The resulting updates are compared to make sure that all anticipated operations are, in fact, performed.
#
# The inventory of the destination is left un-touched. This forces the inventory of the destination to be
# recomputed from the destination files / directories for a future comparison.
#

###
### Patch to shutil to improve large file copies
###

def _copyfileobj_patched(fsrc, fdst, length=16*1024*1024):
    """Patches shutil method to hugely improve copy speed"""
    while 1:
        buf = fsrc.read(length)
        if not buf:
            break
        fdst.write(buf)

shutil.copyfileobj = _copyfileobj_patched


###
### UPDATING an ARCHIVE (OR BACKUP) while MAINTAINING METADATA
### 

def update_to_archive(from_path, archive_path, only_calculate=False, for_backup=False):
    """Copies from a source scanning location to the archive. Returns stats on the items copied.
    
    Keyword Arguments:
        only_calculate --- Only calculate how the archive would change, don't actually copy anything.
        for_backup     --- The "from_path" is an archive and the "archive_path" is a backup destination
    """
    change_stats = ArchiveStats(debug=for_backup)

    if not for_backup:
        fromname = " Source"
        toname = "Archive"
    else:
        fromname = "Archive"
        toname = " Backup"
    
    # Update the inventory for both directories
    print("\nBuild Inventory for " + fromname + ":  " + from_path)
    inventory.build(from_path, quick=True)
    print("\nBuild Inventory for " + toname + ":  " + archive_path)
    inventory.build(archive_path, quick=True)
    
    print("\nCopying Files and Directories")
    # Pair walk the common directories
    for (from_dir, archive_dir) in dir_utils.pairwalk(from_path, archive_path, both_exist=True):
        from_inventory = inventory.Inventory(from_dir)
        archive_inventory = inventory.Inventory(archive_dir)

        # Check that all children in the from are correctly moved to the archive or backup
        files_processed = set()
        for child in dir_utils.sorted_dir(from_dir):
            files_processed.add(child)
            if child == inventory.INVENTORY_FILE:
                continue
            if file_utils.is_hidden(child):
                continue
            
            (from_child_path, archive_child_path) = dir_utils.child_paths(from_dir, child, archive_dir, child)
            
            from_exists = path.exists(from_child_path)
            archive_exists = path.exists(archive_child_path)
            # print()
            # print("   From: %s %s" % (from_child_path, ['', '(exists)'][from_exists] ) )
            # print("Archive: %s %s" % (archive_child_path, ['', '(exists)'][archive_exists] ) )
            
            # If child is only on the from:  Copy file or directory and metadata
            if from_exists and not archive_exists:
                if path.isdir(from_child_path):
                    change_stats.addtree(from_child_path)
                    if not only_calculate:
                        print("DIR : " + from_child_path + " =>\n       " + archive_child_path)
                        shutil.copytree(from_child_path, archive_child_path, copy_function=copy_and_print_no_inventory)
                        # TO DO:  VALIDATE COPY ? (perhaps not, just check the from against the destination one last time)
                else:
                    change_stats.add(from_child_path)
                    if not only_calculate:
                        print("FILE: " + from_child_path + " =>\n       " + archive_child_path)
                        copy_and_print(from_child_path, archive_child_path)
                        
                        # Remove child from archive inventory so it will need to be regenerated
                        if child in archive_inventory:
                            del archive_inventory[child]
                        # archive_inventory.replace(from_inventory[child])

                        # # Validate the copy by checking the MD5 of the destination
                        # if not filetypes.check_signature(archive_child_path, from_inventory[child].signature()):
                            # print("ERROR:  MD5 of copy is wrong!! For file " + archive_child_path)
                            # print("We're deleting it.")
                            # os.remove(archive_child_path)
                        # else:
                            # print("MD5 of copy is correct, for file " + archive_child_path)
                            # change_stats.add(from_child_path)

            # If both exist, then copy it if appropriate
            elif from_exists and archive_exists:
                if path.isdir(from_child_path):
                    pass  # do nothing - this common directory will be caught by a later pair walk
                    
                # Check to see if the contents is changed, if so, then do a copy
                elif from_inventory[child].signature() != archive_inventory[child].signature():
                    change_stats.update(from_child_path, archive_child_path)
                    if for_backup:
                        if not only_calculate:
                            print("REPLACE FILE IN BACKUP: " + from_child_path + " =>\n       " + archive_child_path)
                            os.remove(archive_child_path)
                            #shutil.copy2(from_child_path, archive_child_path)
                            copy_and_print(from_child_path, archive_child_path)
                            
                            # Remove child from archive inventory so it will need to be regenerated
                            if child in archive_inventory:
                                del archive_inventory[child]
                            # archive_inventory.replace(from_inventory[child])
                    else:
                        print("****ERROR****  FILE CONFLICT - FILE CHANGED, NOTHING COPIED")
                        print(fromname + " FILE:  " + from_child_path)
                        print(toname + " FILE:  " + archive_child_path)

        # Delete files from the backup no longer in the archive
        # Should we do this?? (yes)
        if for_backup:
            for child in dir_utils.sorted_dir(archive_dir):
                if child in files_processed:
                    continue

                child_path = path.join(archive_dir, child)
                print("BACKKUP REMOVE: " + child_path)
                if path.isdir(child_path):
                    change_stats.remove_tree(child_path)
                    if not only_calculate:
                        shutil.rmtree(child_path)
                else:
                    change_stats.remove(child_path)
                    if not only_calculate:
                        os.remove(child_path)
                
                if (not only_calculate) and path.exists(child_path):
                    print("ERROR:  Unable to remove file from backup:  " + child_path)
                
                if not only_calculate:
                    del archive_inventory[child]
                    

        if not only_calculate:
            archive_inventory.write()

    return change_stats


###
### UPDATING an ARCHIVE while MAINTAINING METADATA
### 

def copy_and_print_no_inventory(src, dst, *, follow_symlinks=True):
    # This version skips and does not copy the inventory.json file
    if path.basename(src) == inventory.INVENTORY_FILE:
        return

    retry = 0
    while True:
        try:
            copy_and_print(src, dst, follow_symlinks=follow_symlinks)
            break
        except:  #  all other exceptions - REMOVE THIS IF NOT NEEDED  # pylint: disable=W0702
            print(sys.exc_info()[1])
            if retry == 20:
                raise
            retry += 1
            print("Error copying file %s - Retry %d" % (src, retry))
            time.sleep(2)

def copy_and_print(src, dst, *, follow_symlinks=True):
    print("FILE COPY AND PRINT: " + src + " =>\n       " + dst)
    fcs = FileCopyStats(src)
    shutil.copy2(src, dst, follow_symlinks=follow_symlinks)
    copy_remaining_file_attributes(src, dst)
    fcs.print_elapsed("      ")


def copy_file_metadata(src, dst):
    shutil.copystat(src, dst, follow_symlinks=True)
    copy_remaining_file_attributes(src, dst)


###
### STORAGE METADATA CHECK
### 

def check_storage_metadata(from_path, to_path, only_calculate=False):
    """Checkes storage metadata from one directory against a second direcotry. Identifies date and time
    stamps which are off by more than a second, and file sizes which different at all.
    """

    print("\nStorage Metadata Check")
    print("From:  " + from_path)
    print("  To:  " + to_path)
    
    missing_files = 0
    missing_dirs = 0
    metadata_mismatch = 0
    bad_dirs = 0

    bad_metadata_files = []
    
    # Pair walk the common directories
    for (from_dir, to_dir) in dir_utils.pairwalk(from_path, to_path, both_exist=True):
        for child in dir_utils.sorted_dir(from_dir):
            if child == inventory.INVENTORY_FILE:  # Skip the inventory file
                continue
            if child[0] == '.':                    # Skip hidden files
                continue
            
            (from_child_path, to_child_path) = dir_utils.child_paths(from_dir, child, to_dir, child)

            from_exists = path.exists(from_child_path)
            to_exists = path.exists(to_child_path)
            
            # If child is only on the from:  Copy file or directory and metadata
            if from_exists and not to_exists:
                print("MISSING IN TO:  " + child)
                print("   From:  " + from_child_path)
                print("     To:  " + to_child_path)
                if path.isdir(from_child_path):
                    missing_dirs += 1
                else:
                    missing_files += 1

            # If both exist, then check metadata
            elif from_exists and to_exists:
                if path.isdir(from_child_path):
                    if not path.isdir(to_child_path):
                        print("Directory is a file:  " + child)
                        print("   From:  " + from_child_path)
                        print("     To:  " + to_child_path)
                        bad_dirs += 1
                    # do nothing more - this common directory will be caught by a later pair walk
                    
                # check storage metadata
                else:
                    # Get strorage metadata for both
                    from_storage_md = file_utils.get_storage_md(from_child_path)
                    to_storage_md = file_utils.get_storage_md(to_child_path)
                    if not json_utils.contained_within(from_storage_md, to_storage_md, value_filter=inventory.value_filter):
                        metadata_mismatch += 1
                        print("Metadata Mismatch: ")
                        print("   From:  " + from_child_path)
                        print("          " + json.dumps(from_storage_md))
                        print("     To:  " + to_child_path)
                        print("          " + json.dumps(to_storage_md))
                        bad_metadata_files.append( (from_child_path, to_child_path) )

    print("Validation Check Statistics:")
    print("               Missing files: " + str(missing_files))
    print("                Missing dirs: " + str(missing_dirs))
    print("Files with metadata mismatch: " + str(metadata_mismatch))

    if only_calculate:
        if (metadata_mismatch > 0) or (missing_files > 0) or (missing_dirs > 0):
            return False
        else:
            return True
    
    if metadata_mismatch > 0:
        print("\n")
        print("------ Correct Metadata? ------")
        print("Correct metadata for %d metadata files?" % len(bad_metadata_files) )
        command = input("'Y' or 'N' or 'Q' to quit -> ")
        command = command.strip().upper()
        print("\n")
        if command == 'Y':
            print("Copying metadata", end='', flush=True)
            num_copied = 0
            for pair in bad_metadata_files:
                copy_file_metadata(pair[0], pair[1])
                num_copied += 1
                if (num_copied % 100) == 0:
                    print("|", end='', flush=True)
                elif (num_copied % 25) == 0:
                    print(".", end='', flush=True)
        print()
        print("Completed.")


###
### REMOVE FROM SOURCE - Once source is safely archived & backed up, we clear it out so it can be used for more scans
### 

class RemoveCommand(Enum):
    UNKNOWN = auto()
    DELETE = auto()
    SKIP = auto()
    DELETEALL = auto()
    QUIT = auto()

def remove_from_source(archive_path):
    print("Scanning directories to delete...")
    print("Source directory:  " + archive_path)
    # Gather up all directories with the oldest and youngest files in each
    #
    alen = len(archive_path)
    
    all_dirs = []
    for dir_path in dir_utils.walk_dirs(archive_path):
        oldest_modified = None
        youngest_modified = None
        oldest_created = None
        youngest_created = None

        if dir_path == archive_path:
            continue

        for child in dir_utils.sorted_dir(dir_path):
            if child[0] == '.' or child == inventory.INVENTORY_FILE:
                continue
            child_path = path.join(dir_path, child)
            
            # get the last modified & created dates
            storage_md = file_utils.get_storage_md(child_path)
            modified = storage_md['modified']
            created = storage_md['created']
            
            #print("CHILD: %s - %s - %s" % (child_path[alen:], modified[:19], created[:19]) )
            
            if (oldest_modified is None) or oldest_modified > modified:
                oldest_modified = modified
            if (youngest_modified is None) or youngest_modified < modified:
                youngest_modified = modified
            
            if (oldest_created is None) or oldest_created > created:
                oldest_created = created
            if (youngest_created is None) or youngest_created < created:
                youngest_created = created
        
        # if the directory has no files
        if youngest_modified is None:
            storage_md = file_utils.get_storage_md(dir_path)
            youngest_modified = storage_md['modified']
            oldest_modified = storage_md['modified']
            youngest_created = storage_md['created']
            oldest_created = storage_md['created']
            print(storage_md)
        
        all_dirs.append( 
            {
                "dir":dir_path,
                "youngest_modified":youngest_modified,
                "oldest_modified":oldest_modified,
                "youngest_created":youngest_created,
                "oldest_created":oldest_created,
            }
        )
    
    print("\n** FINAL **")
          #0123456789012345678901234567890123456789012345678901234567890123456789012345678901234567890123456789
          #0000000000111111111122222222223333333333444444444455555555556666666666777777777788888888889999999999
          #(nn/nn) 2018-02-03T20:55 - 2018-02-03T19:42 - 2018-02-03T20:55 - 2018-02-03T19:42: \Box 13\Green Record Book - Music Notes
    print(" Count  ========== Modified Range ========= - =========== Created Range =========  Directory")
    all_dirs = sorted(all_dirs, key=sort_dirs_for_remove, reverse=True)

    command = RemoveCommand.UNKNOWN
    total_dirs = len(all_dirs)
    cur_dir_count = 0
    for cur_dir in all_dirs:
        #print(dir)
        cur_dir_count += 1
        if command is not RemoveCommand.DELETEALL:
            command = remove_commandloop("(%2d/%2d) %s - %s - %s - %s: %s" % (
                cur_dir_count, total_dirs,
                cur_dir["youngest_modified"][:16].replace("T", " "),
                cur_dir["oldest_modified"][:16].replace("T", " "), 
                cur_dir["youngest_created"][:16].replace("T", " "), 
                cur_dir["oldest_created"][:16].replace("T", " "),
                cur_dir["dir"][alen:]
                ))

        if command is RemoveCommand.QUIT:
            return
        elif (command is RemoveCommand.DELETE) or (command is RemoveCommand.DELETEALL):
            dir_to_remove = cur_dir["dir"]
            print("Removing " + cur_dir["dir"])
            shutil.rmtree(dir_to_remove)
            for _ in range(4):
                if not path.exists(dir_to_remove):
                    break
                time.sleep(0.25)
                
            if not path.exists(dir_to_remove):
                print("Successfully Removed")
            else:
                print("ERROR:  NOT FULLY REMOVED")

        # elif skip, then do nothing

def remove_commandloop(msg):
    while True:
        print(msg)
 
        command = input("Remove? (y/n/all/q) -> ")
        command = command.strip().lower()

        if command == 'y':
            verify = input("Are you sure? (y/n) -> ")
            verify = verify.strip().lower()
            if verify == "y":
                return RemoveCommand.DELETE
        elif command == 'n':
            return RemoveCommand.SKIP
        elif command == 'all':
            print("This will remove all remaining directories.")
            verify = input("Are you sure? (y/n) -> ")
            verify = verify.strip().lower()
            if verify == "y":
                return RemoveCommand.DELETEALL
        elif command == 'q':
            return RemoveCommand.QUIT

    # should never reach this...
    return RemoveCommand.UNKNOWN

def sort_dirs_for_remove(dir_data):
    num_slashes = "%003d" % (999 - count_slashes(dir_data["dir"]))
    
    if "youngest_modified" in dir_data:
        if dir_data["youngest_modified"] is not None:
            return num_slashes + dir_data["youngest_modified"]

    return num_slashes + "x"

def count_slashes(s):
    count = 0
    for c in s:
        if c in ('/', '\\'):
            count += 1
    
    return count

###
### STATISTICS ON AN ARCHIVE, Number of files, directories, etc.
### 

class ArchiveStats:
    def __init__(self, copy_from=None, build=True, debug=False):
        self.debug = debug
        if isinstance(copy_from, ArchiveStats):
            self.archive_path = copy_from.archive_path
            self.total_dirs = copy_from.total_dirs
            self.total_files = copy_from.total_files
            self.total_bytes = copy_from.total_bytes
            self.hidden_files = copy_from.hidden_files
            
            # Items for backup copies only
            self.deleted_dirs  = copy_from.deleted_dirs
            self.deleted_files = copy_from.deleted_files
            self.updated_files = copy_from.updated_files
            self.deleted_bytes = copy_from.deleted_bytes
        else:
            self.archive_path = copy_from
            self.total_dirs = 0
            self.total_files = 0
            self.total_bytes = 0
            self.hidden_files = 0
            
            # Items for backup copies only
            self.deleted_dirs = 0
            self.deleted_files = 0
            self.updated_files = 0
            self.deleted_bytes = 0
            
            if build:
                self.addtree(copy_from)

    def addtree(self, tree_path):
        if tree_path is None:
            return
        if self.debug:
            print("ARCHIVE STATS - ADD TREE: " + tree_path)
        self.total_dirs += 1
        for dir_path in dir_utils.walk_dirs(tree_path):
            for child in dir_utils.sorted_dir(dir_path):
                child_path = path.join(dir_path, child)
                self.add(child_path)

    def add(self, child_path):
        if child_path is None:
            return
        file_name = path.basename(child_path)
        if file_name == inventory.INVENTORY_FILE:   #  Don't count inventory files
            return
        if self.debug:
            print("ARCHIVE STATS - ADD: " + child_path)
        # print(child_path)
        if path.isdir(child_path):
            self.total_dirs += 1
        else:
            if path.basename(child_path)[0] == '.':
                self.hidden_files += 1

            self.total_files += 1

            storage_md = file_utils.get_storage_md(child_path)
            # print(">>> +ADD BYTES: " + child_path + " -> " + str(storage_md['size']))
            self.total_bytes += storage_md['size']

    def remove_tree(self, tree_path):
        if tree_path is None:
            return
        if self.debug:
            print("ARCHIVE STATS - REMOVE TREE: " + tree_path)

        self.deleted_dirs += 1
        for dir_path in dir_utils.walk_dirs(tree_path):
            for child in dir_utils.sorted_dir(dir_path):
                child_path = path.join(dir_path, child)
                self.remove(child_path)


    def remove(self, child_path):
        file_name = path.basename(child_path)
        if file_name == inventory.INVENTORY_FILE:
            return  # don't count inventory files

        if self.debug:
            print("ARCHIVE STATS - REMOVE: " + child_path)

        # print(child_path)
        if path.isdir(child_path):
            self.deleted_dirs += 1
        else:
            self.deleted_files += 1

            storage_md = file_utils.get_storage_md(child_path)
            self.deleted_bytes += storage_md['size']

    def update(self, from_path, to_path):
        if self.debug:
            print("ARCHIVE STATS - UPDATE: " + from_path + " => " + to_path)
        # print(child_path)
        if path.isdir(from_path):
            print("ERROR:  Tried to update a directory. This is not allowed.")
        else:
            self.updated_files += 1

            storage_md = file_utils.get_storage_md(to_path)
            self.deleted_bytes += storage_md['size']

            storage_md = file_utils.get_storage_md(from_path)
            # print(">>> +UPDATE BYTES: " + from_path + " -> " + str(storage_md['size']))
            self.total_bytes += storage_md['size']


    def print(self):
        print("    Path: %s" % self.archive_path)
        if (self.archive_path is not None) and (not path.exists(self.archive_path)):
            print("          <Directory does not exist>")
            return
        print("ADDED:")
        print("    Dirs: %d" % self.total_dirs)
        print("   Files: %d (%d hidden)" % (self.total_files, self.hidden_files))
        print("          %s total bytes" % size2str(self.total_bytes))
        print("UPDATED:")
        print("   Files: %d" % self.updated_files)
        print("DELETED:")
        print("    Dirs: %d" % self.deleted_dirs)
        print("   Files: %d" % self.deleted_files)
        print("          %s total bytes" % size2str(self.deleted_bytes))


    def __add__(self, other):
        ret = ArchiveStats(other)
        ret.total_dirs += self.total_dirs
        ret.total_files += self.total_files
        ret.total_bytes += self.total_bytes

        ret.deleted_dirs += self.deleted_dirs
        ret.deleted_files += self.deleted_files
        ret.updated_files += self.updated_files
        ret.deleted_bytes += self.deleted_bytes
        
        # Note: We don't care about hidden files, whether or not they are copied or not
        # ret.hidden_files += self.hidden_files
        return ret

    def __eq__(self, other):
        return ( (other.total_dirs == self.total_dirs) and 
                 (other.total_files == self.total_files) and 
                 (other.total_bytes == self.total_bytes) and
                 
                 (other.deleted_dirs == self.deleted_dirs) and
                 (other.deleted_files == self.deleted_files) and
                 (other.updated_files == self.updated_files) and
                 (other.deleted_bytes == self.deleted_bytes)
               )

        # Note: We don't care about hidden files, whether or not they are copied or not
        # other.hidden_files == self.hidden_files

    def __ne__(self, other):
        return not (self == other)


class FileCopyStats:
    def __init__(self, copy_from):
        self.size = os.stat(copy_from).st_size
        self.start_time = time.time()
        self.stop_time = None

    def stop(self):
        self.stop_time = time.time()
    
    def print_elapsed(self, msg=""):
        if self.stop_time is None:
            self.stop()

        print("%sCopied %d bytes in %0.1f seconds" %
              (msg, self.size, self.stop_time - self.start_time ) )
        if (self.stop_time - self.start_time) > 0:
            print("        = %s bytes / second" %
                  size2str(int(self.size / (self.stop_time - self.start_time))) )

def size2str(s):
    return "{:,}".format(s)
