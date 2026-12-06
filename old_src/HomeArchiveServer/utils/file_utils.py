import hashlib
import os
import os.path as path
from datetime import datetime
import time

MD5_BUFFER_SIZE = 1024*128
MD5_BUFFER_FILL = 0

#
# Miscellaneous file utilities
#

def md5file(file_path):
    """Utility to (hopefully quickly) compute the MD5 of a file
    """
    ba = bytearray(MD5_BUFFER_SIZE)
    with open(file_path, "rb") as f:
        m = hashlib.md5()
        while True:
            num_bytes = f.readinto(ba)
            if num_bytes == 0: 
                break
            if num_bytes == MD5_BUFFER_SIZE :
                m.update(ba)
            else:
                m.update(ba[0:num_bytes])
          
        return m.hexdigest()


def is_hidden(file_path):
    """Test if a file or path would typically be considered 'hidden' (e.g. starts with period).
    """
    if not file_path:
        return False
    if file_path[0] == '.':
        return True
    base = path.basename(file_path)
    if not base:
        return False
    if base[0] == '.':
        return True

    return False


def get_storage_md(digitalfile_path):
    """Fetches key metadata about a file from the storage system.
    
    Returns a dictionary which includes:
        size -- Total bytes of the file
        modified -- ISO 8601 last modified date
        created -- ISO 8601 created date
    """
    
    retry = 0
    while True:
        try:
            s = os.stat(digitalfile_path)
            break
        except FileNotFoundError:
            if retry == 20:
                raise
            print("Error getting status for file %s - Retry %d" % (digitalfile_path, retry+1))
            retry += 1
            time.sleep(2)

    storage_md = {
        "size":s.st_size,
        "modified":datetime.utcfromtimestamp(s.st_mtime).isoformat(timespec='seconds'),
        "created":datetime.utcfromtimestamp(s.st_ctime).isoformat(timespec='seconds')
    }
    
    ext = path.splitext(digitalfile_path)[1][1:]
    if len(ext) >= 1:
        storage_md['ext'] = ext
    
    return storage_md

