import pywintypes, win32file, win32con
import time
import os

def copy_remaining_file_attributes(from_file, to_file):
    from_stats = os.stat(from_file)
    wintime = pywintypes.Time(time.localtime(from_stats.st_ctime))
    winfile = win32file.CreateFile(to_file, win32con.GENERIC_WRITE, 
        win32con.FILE_SHARE_READ | win32con.FILE_SHARE_WRITE | win32con.FILE_SHARE_DELETE,
        None, win32con.OPEN_EXISTING,
        win32con.FILE_ATTRIBUTE_NORMAL, None)
    win32file.SetFileTime(winfile, wintime, None, None)
    winfile.close()

