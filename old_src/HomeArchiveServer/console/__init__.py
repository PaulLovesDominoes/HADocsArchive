"""Archive package. High level archive management utilities, mostly around copying files
and making sure that inventories are kept up-to-date across multiple sources, the archive
and the backup.
""" 
import os
from os import path
import shutil
import image
import archive
from archive import inventory
import mdstore

from utils import dir_utils, file_utils, json_utils


###
### ARCHIVE MANAGEMENT - Manage backup and archive copies of the project
###

def main_menu(source_array, archive_path, backup_path, derived_path):
    source_path = source_array[0]
    while True:
        print("\n")
        print("-------------------------------------------")
        print("  Source: " + source_path)
        print("---------------- MAIN MENU ----------------")
        print(" 0. Show Settings")
        print(" 1. Choose Source")
        print(" 2. Statistics")
        print(" 3. Update Source -> Archive (with prompting)")
        print(" 4. Update Archive -> Backup (with prompting)")
        print(" 5. Update Source -> Archive -> Backup")
        print("    (all at once, no prompting)")
        print(" 6. Remove Hidden Files in the Archive")
        print(" 7. Check File Metadata")
        print(" 8. Remove Source Content")
        print("    (you will be prompted for directories to delete)")
        print(" 9. Create Large Renditions in Archive")
        print("10. Extract image list from Archive for Post Processing")
        print("11. Update the index with the latest Archive files")
        print("12. Count & Remove Renditions from archive")
        print("13. Create all renditions in derived storage")
        print("14. Search archive for files")
        print("-------------------------------------------")
        command = input("Enter Option ('Q' to quit) -> ")
        command = command.strip().upper()
        print("\n")
        if command == '0':
            i = 1
            print("SOURCES:")
            for source in source_array:
                print("    " + str(i) + ": " + source)
                i += 1
            print()
            print("CURRENT SOURCE: " + source_path)
            print("       ARCHIVE: " + archive_path)
            print("        BACKUP: " + backup_path)
            
        elif command == '1':
            source_path = choose_source_command(source_array, source_path)
            
        elif command == '2':
            print("\nSource:")
            stats = archive.ArchiveStats(source_path)
            stats.print()
            
            print("\nArchive:")
            stats = archive.ArchiveStats(archive_path)
            print()
            stats.print()
            
            print("\nBackup:")
            stats = archive.ArchiveStats(backup_path)
            print()
            stats.print()

        elif command == '3':
            source_to_archive_submenu(source_path, archive_path)

        elif command == '4':
            archive_to_backup_submenu(archive_path, backup_path)
    
        elif command == '5':
            # Update archive & Backup all at once
            source_to_archive_to_backup_submenu(source_path, archive_path, backup_path)
    
        elif command == '6':
            remove_hidden_files_submenu(archive_path)

        elif command == '7':
            check_storage_metadata_submenu(source_path, archive_path, backup_path)
    
        elif command == '8':
            archive.remove_from_source(source_path)
    
        elif command == '9':
            create_all_renditions(archive_path)
    
        elif command == '10':
            extract_from_archive(archive_path)
    
        elif command == '11':
            update_index(archive_path)
    
        elif command == '12':
            remove_rendition_directories(archive_path)
    
        elif command == '13':
            create_renditions_in_derived(archive_path, derived_path)
    
        elif command == '14':
            search_archive_for_files(archive_path)
    
        elif command == 'Q':
            return
        else:
            print('**INPUT ERROR**:  Enter a number from the menu or Q to quit')

###
### SUB MENUS - The Archive Manager Sub-Menus
###

def choose_source_command(source_array, source_path):
    if len(source_array) <= 1:
        print("Only one source, nothing to choose")
        print()
        return source_array[0]

    while True:
        print("Choose Source:")
        num_sources_str = str(len(source_array))
        i = 1
        for source in source_array:
            print("    " + str(i) + ": " + source)
            i += 1
        command = input("Choose Source ('Q' to quit) -> ")
        command = command.strip().upper()
        if command == 'Q':
            return source_path

        try:
            choice = int(command)
            if 1 <= choice <= len(source_array):
                return source_array[choice-1]
            else:
                print("Please specify a number from 1 to " + num_sources_str)
        except ValueError:
            print("Please enter a number from 1 to " + num_sources_str)


#####
##### SUB-MENUS FOR COPYING FROM SOURCE TO ARCHIVE / ARCHIVE TO BACKUP 
##### 

def source_to_archive_submenu(source_path, archive_path):
    print("Computing change between source & archive")
    change_stats = archive.update_to_archive(source_path, archive_path, only_calculate=True)
    change_stats.print()
    if change_stats == archive.ArchiveStats():
        print("Nothing to copy.")
        return

    command = input("Continue with copy? (y/n) -> ")
    command = command.strip().upper()
    print("\n")
    if command != 'Y':
        return

    source_to_archive_copy(source_path, archive_path)

def source_to_archive_copy(source_path, archive_path):
    print("Archive before the move:")
    archive_stats = archive.ArchiveStats(archive_path)
    archive_stats.print()

    print("Copying the files and directories")
    change_stats = archive.update_to_archive(source_path, archive_path, only_calculate=False)
    print("Files Copied")
    change_stats.print()

    print("Archive after the move:")
    archive_stats_after = archive.ArchiveStats(archive_path)
    archive_stats_after.print()
    
    if (archive_stats + change_stats) != archive_stats_after:
        print("ERROR:  STATS AFTER NOT EQUAL TO ADDITION")
        return False
    else:
        print("Copy Successful, statistics correlate.")
        return True


def archive_to_backup_submenu(archive_path, backup_path):
    if not path.exists(backup_path):
        print("Backup directory does not exist: " + backup_path)
        command = input("Create the backup directory? (y/n) -> ")
        command = command.strip().upper()
        print("\n")
        if command != 'Y':
            return
        os.makedirs(backup_path)
        
    print("Computing change from archive to backup")
    change_stats = archive.update_to_archive(archive_path, backup_path, only_calculate=True, for_backup=True)
    change_stats.print()
    if change_stats == archive.ArchiveStats():
        print("Nothing to back up.")
        return

    command = input("Continue with backup? (y/n) -> ")
    command = command.strip().upper()
    print("\n")
    if command != 'Y':
        return
    
    archive_to_backup_copy(archive_path, backup_path)


def archive_to_backup_copy(archive_path, backup_path):
    print("Backup before the move:")
    original_backup_stats = archive.ArchiveStats(backup_path)
    original_backup_stats.print()

    print("Backing up the archive")
    change_stats = archive.update_to_archive(archive_path, backup_path, only_calculate=False, for_backup=True)
    print("Backup Actions:")
    change_stats.print()

    print("Backup Stats after the move:")
    backup_stats_after = archive.ArchiveStats(backup_path)
    backup_stats_after.print()

    archive_stats = archive.ArchiveStats(archive_path)

    if backup_stats_after != archive_stats:
        print("ERROR:  BACKUP AND ARCHIVE STATS AFTER NOT EQUAL AFTER THE BACKUP")
        return False
    else:
        print("Copy Successful, statistics correlate.")
        return True


def source_to_archive_to_backup_submenu(source_path, archive_path, backup_path):
    print("***** COPY FROM SOURCE (%s) TO ARCHIVE (%s) *****" % (source_path, archive_path))
    success = source_to_archive_copy(source_path, archive_path)
    if not success:
        print("SOURCE -> ARCHIVE:  SOMETHING BAD HAPPENED, EXITING")
        exit()
    else:
        print("SOURCE -> ARCHIVE:  COPY:  PASSED")

    print("Check that everything was copied correctly from source to archive, forces re-computing MD5-s of the destination files")
    change_stats = archive.update_to_archive(source_path, archive_path, only_calculate=True)
    change_stats.print()
    if change_stats != archive.ArchiveStats():
        print("SOURCE -> ARCHIVE:  SOMETHING BAD HAPPENED, change stats should be ZERO, but they are NOT - EXITING")
        exit()
    else:
        print("SOURCE -> ARCHIVE:  CHECK OF DESTINATION:  PASSED")

    print("Do one file metadata check")
    metadata_check = archive.check_storage_metadata(source_path, archive_path, only_calculate=True)
    if not metadata_check:
        print("SOURCE -> ARCHIVE:  SOMETHING BAD HAPPENED, storage metadata check failed - EXITING")
        exit()
    else:
        print("SOURCE -> ARCHIVE:  FILE METADATA CHECK:  PASSED")

        
    print("***** COPY FROM ARCHIVE (%s) TO BACKUP (%s) *****" % (source_path, backup_path))
    success = archive_to_backup_copy(archive_path, backup_path)
    if not success:
        print("ARCHIVE->BACKUP:  SOMETHING BAD HAPPENED, EXITING")
        exit()
    else:
        print("ARCHIVE->BACKUP:  COPY:  PASSED")

    print("Check that everything was copied correctly from archive to backup, forces re-computing MD5-s of the destination files")
    change_stats = archive.update_to_archive(archive_path, backup_path, only_calculate=True, for_backup=True)
    change_stats.print()
    if change_stats != archive.ArchiveStats():
        print("ARCHIVE->BACKUP:  SOMETHING BAD HAPPENED, change stats should be ZERO, but they are NOT - EXITING")
        exit()
    else:
        print("ARCHIVE->BACKUP:  CHECK DESTINATION:  PASSED")
    
    print("Do one file metadata check")
    metadata_check = archive.check_storage_metadata(archive_path, backup_path, only_calculate=True)
    if not metadata_check:
        print("ARCHIVE->BACKUP:  SOMETHING BAD HAPPENED, storage metadata check failed - EXITING")
        exit()
    else:
        print("ARCHIVE->BACKUP:  METADATA CHECK:  PASSED")


#####
##### OTHER SUB-MENUS
#####

def remove_hidden_files_submenu(archive_path):
    #command = input("Remove hidden files in the archive (y/n)? ")
    #command = command.strip().upper()
    #print("\n")
    #if command != 'Y':
    #    return
    
    print("Searching for Hidden Files in Archive:")
    file_count = 0
    for hidden_file in dir_utils.walk_hidden_files(archive_path):
        print("    " + hidden_file)
        file_count += 1

    print(">> %d total files" % file_count)
    command = input("Remove the specified files (y/n)? ")
    command = command.strip().upper()
    print("\n")
    if command != 'Y':
        return
    
    file_count = 0
    for hidden_file in dir_utils.walk_hidden_files(archive_path):
        os.remove(hidden_file)
        print("    Remove: " + hidden_file)
        file_count += 1
    print(">> %d total files removed" % file_count)


def check_storage_metadata_submenu(source_path, archive_path, backup_path):
    while True:
        print("\n")
        print("------ CHECK METADATA MENU ------")
        print("1. Compare source -> archive")
        print("2. Compare archive -> backup")
        print("---------------------------------")
        command = input("Enter Option ('Q' to quit) -> ")
        command = command.strip().upper()
        print("\n")
        if command == '1':
            archive.check_storage_metadata(source_path, archive_path)
            
        elif command == '2':
            archive.check_storage_metadata(archive_path, backup_path)
    
        elif command == 'Q':
            return
        else:
            print('Enter a number from 1-2 or Q to quit')


def extract_from_archive(archive_path):
    print("\n")
    print("Extract image list from archive: " + archive_path)
    list_file = input("Enter image list file (q to quit)? -> ")
    command = list_file.strip().upper()
    if command == 'Q':
        return

    if list_file.startswith('"'):
        list_file = list_file[1:]
    if list_file.endswith('"'):
        list_file = list_file[:-1]

    image.extract_images_list_from_archive(list_file.strip(), archive_path, "extracted_images")



def remove_rendition_directories(archive_path):
    print("Searching for \"_rendition\" directories Files in Archive:")
    file_count = 0
    dir_count = 0
    inventory_json_count = 0
    dirs_to_remove = []
    for archive_dir_path in dir_utils.walk_dirs(archive_path, skip_derived=False):
        if path.exists(path.join(archive_dir_path, inventory.INVENTORY_FILE)):
            inventory_json_count += 1
    
        if not dir_utils.is_derived_dir(archive_dir_path):
            continue
        if path.basename(dir_utils.remove_trailing_sep(archive_dir_path)) != "_renditions":
            continue

        dir_count += 1
        print(archive_dir_path)
        dirs_to_remove.append(archive_dir_path)
        for child in dir_utils.sorted_dir(archive_dir_path):
            child_path = path.join(archive_dir_path, child)
            if path.isfile(child_path):
                file_count += 1

    if not dir_count:
        print("No rendition directories to remove.")
        return

    print(">> %d total rendition dirs - %d total rendition files - %d inventory.json files " % 
          (dir_count, file_count, inventory_json_count))
    command = input("Remove the specified directories (y/n)? ")
    command = command.strip().upper()
    print("\n")
    if command != 'Y':
        return

    remove_dir_count = 0    
    for archive_dir_path in dirs_to_remove:
        remove_dir_count += 1
        print("REMOVE: " + archive_dir_path)
        shutil.rmtree(archive_dir_path)

    print("Number of directories removed: " + str(remove_dir_count))
    if remove_dir_count == dir_count:
        print("All _rendition directories removed")
    else:
        print("Something tragic went wrong, remove directory count != original directory count")
        print("(sorry)")


def search_archive_for_files(archive_path):
    print("\n")
    print("Look for files in archive: " + archive_path)
    files_dir = input("Enter directory of files to scan (q to quit)? -> ")
    command = files_dir.strip().upper()
    if command == 'Q':
        return
    
    if not path.exists(files_dir):
        print("Files Directory does not exist: " + files_dir)
        return

    files_by_md5 = {}
    files_by_name = {}
    print("Computing MD5s for all files")
    for dir_path in dir_utils.walk_dirs(files_dir):
        print("Checking files for:  " + dir_path)

        for file_name in os.listdir(dir_path):
            full_file = path.join(dir_path, file_name)
            if path.isdir(full_file):
                continue
            
            file_md5 = file_utils.md5file(full_file)
            files_by_md5[file_md5] = full_file
            files_by_name[file_name] = (file_md5, full_file)
    
    #print("FILES TO FIND", files_by_md5)
    #print("FILES TO FIND", files_by_name)

    files_found = []
    for dir_path in dir_utils.walk_dirs(archive_path):
        #print("Checking Archive Directory:  " + dir_path)

        dir_inventory = inventory.Inventory(dir_path)
        if not dir_inventory:
            continue

        for file_inv in dir_inventory:
            file_name = file_inv['name']
            file_md5 = file_inv['tech_md']['signature']

            if file_md5 in files_by_md5:
                full_file = path.join(dir_path, file_name)
                print("FOUND MD5: ", files_by_md5[file_md5])
                print("    ", full_file)
                files_found.append((files_by_md5[file_md5], full_file))
                del files_by_md5[file_md5]

            #if file_name in files_by_name:
            #    print("FOUND NAME: ", files_by_name[file_name])
            #    print("    ", path.join(dir_path, file_name))

    print("** FILES NOT FOUND (%d): **" % len(files_by_md5))
    for md5 in files_by_md5:
        print("  ", files_by_md5[md5])




#
#  CREATING IMAGE RENDITIONS
#


def create_all_renditions(archive_path):
    print("\n")
    print("Update Renditions for all Directories inside of Archive:")
    print("    " + archive_path)
    command = input("Are you sure (y/n)? -> ")
    command = command.strip().upper()
    if command != 'Y':
        return

    for dir_path in dir_utils.walk_dirs(archive_path):
        print("Creating Renditions for:  " + dir_path)
        image.create_renditions(dir_path)



def create_renditions_in_derived(archive_path, derived_path):
    print("\n")
    print("Update Renditions for all images to Derived Root Storage:")
    print("    From: " + archive_path)
    print("      To: " + derived_path)
    command = input("Are you sure (y/n)? -> ")
    command = command.strip().upper()
    if command != 'Y':
        return

    base_dir, top_folder = dir_utils.split_trailing_directory(archive_path)

    for folder in dir_utils.walk_archive_folders(base_dir, top_folder):
        archive_folder_path = path.join(base_dir, folder)
        derived_folder_path = path.join(derived_path, folder)

        # print("FROM:" + archive_folder_path)
        # print("  TO:" + derived_folder_path)
        image.create_renditions_in_derived(archive_folder_path, derived_folder_path)



#
#  INDEX MAINTENANCE MENUS
#


def update_index(archive_path):
    md_store = mdstore.MetadataStore()
    # index.update_index(archive_path)

    dir_count = 0
    file_count = 0
    total_error_count = 0

    ## For now, the archive name = top folder name
    ## This may change in the future

    base_dir, top_folder = dir_utils.split_trailing_directory(archive_path)

    for folder in dir_utils.walk_archive_folders(base_dir, top_folder):
        #
        # INDEX THE FOLDER ITSELF
        #
        folder_path = path.join(base_dir, folder)
        print("Indexing:  " + folder_path)

        md_store.add_storage_folder(base_dir, folder)
        dir_count += 1

        dir_inventory = inventory.Inventory(folder_path)
        if not dir_inventory:
            continue

        parent_id = dir_utils.folder_to_parent(folder)
        success_count, error_count = md_store.add(
            map(lambda ii, f=folder_path, p=parent_id: md_store.make_doc_from_inventory(ii, f, p, op_type='create'), 
                iter(dir_inventory))
            )
        file_count += success_count
        total_error_count += error_count

        if success_count != len(dir_inventory):
            print("**** ERROR **** BAD SUCCESS COUNT")
            print("  Number of successful records written to index: " + str(success_count))
            print("  Number of records in inventory: " + str(len(dir_inventory)))

    print("Successfully indexed %d dirs and %d files with %d errors" % (dir_count, file_count, total_error_count))
