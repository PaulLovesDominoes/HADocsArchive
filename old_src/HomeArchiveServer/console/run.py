import console

#SOURCE_DIR = "F:\\Weiss Memories - Temp Source"
#SOURCE_ARRAY = ["C:\\Users\\Paul Nelson\\Desktop\\Weiss Memories", "M:\\", "F:\\Weiss Memories - Fallback Source"]
SOURCE_ARRAY = ["D:\\Weiss Memories", "N:\\", "O:\\"]
ARCHIVE_DIR = "E:\\Weiss Memories"
BACKUP_DIR = "F:\\Weiss Memories"
DERIVED_DIR = "C:\\HADerived"

print("NAME = " + __name__ + "\n")

import logging

logging.basicConfig(filename='admin.log',level=logging.DEBUG)

try:
    console.main_menu(SOURCE_ARRAY, ARCHIVE_DIR, BACKUP_DIR, DERIVED_DIR) 
except Exception as e:
    logging.info("** ERROR NOT CAUGHT **")
    logging.info(e)
    print("** ERROR NOT CAUGHT **")
    print(e)
