import os.path as path
import re
import shutil
import datetime

SOURCE_DIR = "C:\\Users\\pnelsonst\\Desktop\\ScanningProject"
BACKUP_DIR = "F:\\SourceCode"

if not path.exists(BACKUP_DIR):
    print("ERROR:  SOURCE BACKUP DIR DOES NOT EXIST: " + BACKUP_DIR)
    exit()

source_name = path.basename(SOURCE_DIR)
dest_path = path.join(BACKUP_DIR, source_name + "-" + datetime.date.today().isoformat())

if path.exists(dest_path):
    print("Removing existing backup for today: " + dest_path)
    shutil.rmtree(archive_path)

print("Copy backup")
print("    SOURCE:  " + SOURCE_DIR)
print("      DEST:  " + dest_path)
shutil.copytree(SOURCE_DIR, dest_path)
