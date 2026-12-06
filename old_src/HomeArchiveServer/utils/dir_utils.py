import os
from os import path

#
# Types of directories
#

def is_derived_dir(dir_path):
    if dir_path is None or not dir_path:
        return False
    
    base = path.basename(remove_trailing_sep(dir_path))
    return len(base) > 0 and base[0] == "_"



#
# Get sorted directories
#

def sorted_dir(dir_path, skip_derived=True):
    if path.exists(dir_path):
        items = os.listdir(dir_path)
        items.sort()
        if skip_derived:
            items = list(filter(lambda x: not is_derived_dir(x), items))
        return items
    else:
        return []


#
# Walk directory tree
#

def walk_dirs(tree_path, skip_derived=True):
    """Walks all of the directories in the specified tree path."""
    yield tree_path
    
    for entry in sorted_dir(tree_path, skip_derived=skip_derived):
        entry_path = path.join(tree_path, entry)
        if(path.isdir(entry_path)):
            yield from walk_dirs(entry_path, skip_derived=skip_derived)


#
# Walk archive folders
#

def walk_archive_folders(base_path, folder, skip_derived=True):
    """Walks all of the directories in the specified tree path."""
    yield folder
    folder_path = path.join(base_path, folder)

    for entry in sorted_dir(folder_path, skip_derived=skip_derived):
        entry_path = path.join(folder_path, entry)
        if(path.isdir(entry_path)):
            yield from walk_archive_folders(base_path, path.join(folder, entry), skip_derived=skip_derived)


#
# Walk hidden files
#

def walk_hidden_files(tree_path):
    for dir_path in walk_dirs(tree_path):
        for child in sorted_dir(dir_path):
            child_path = path.join(dir_path, child)
            if not path.isdir(child_path) and child[0] == '.':
                yield child_path


#
# Trailing Directory - Used when it is known that the last item is always a directory
#

def remove_trailing_sep(dir_path):
    """Remove the trailing directory separator from the specified path.
    """
    l = len(dir_path)
    while l > 0 and (dir_path[l-1] in ('\\', '/' )):
        l -= 1

    return dir_path[:l]


def split_trailing_directory(dir_path):
    """Assumes the last item in the path is a directory (even if it is followed by a separator). Returns a tuple
    of (parent_directory, trailing_directory). 
    """
    cleansed_path = remove_trailing_sep(dir_path)
    dir_name = path.basename(cleansed_path)
    if not dir_name:
        return (dir_path, "")
    else:
        return (cleansed_path[:-len(dir_name)], dir_name)


#
# Normalize parent - Normalize the folder name to be stored in the index
#

def folder_to_parent(folder):
    """Normalizes a directory path to be a parent ID suitable for indexing. Basically, removes trailing separator
    and changes all back-slashes to forward-slashes.
    """
    return remove_trailing_sep(folder).replace("\\","/")

###
### WALKING PAIRS of DIRECTORIES for ARCHIVING or BACKUP (possibly)
### 

def pairwalk(dir1_path, dir2_path, both_exist=False, left_only=False):
    """Walks a pair of directories. Returns a series of tuple of (path1-subdir, path2-subdir).
    A None 
    """
    dir1_iter = iter(sorted_dir(dir1_path))
    dir2_iter = iter(sorted_dir(dir2_path))
    
    yield (dir1_path, dir2_path)

    child1 = next_child(dir1_path, dir1_iter)
    child2 = next_child(dir2_path, dir2_iter)
    while True:
        #print("CHECKING PAIR:  %s = %s" % (child1, child2))
        if child1 == child2:
            if child1 is None:
                return None
            else:
                (child1_path, child2_path) = child_paths(dir1_path, child1, dir2_path, child2)
                if path.isdir(child1_path) and path.isdir(child2_path):
                    yield from pairwalk(child1_path, child2_path, both_exist=both_exist, left_only=left_only)
                else:
                    yield (child1_path, child2_path)

                child1 = next_child(dir1_path, dir1_iter)
                child2 = next_child(dir2_path, dir2_iter)
        elif child2 is None:
            if not both_exist:
                yield child_paths(dir1_path, child1, dir2_path, None)
            child1 = next_child(dir1_path, dir1_iter)
        elif child1 is None:
            if (not both_exist) and (not left_only):
                yield child_paths(dir1_path, None, dir2_path, child2)
            child2 = next_child(dir2_path, dir2_iter)
        elif child1 < child2:
            if not both_exist:
                yield child_paths(dir1_path, child1, dir2_path, None)
            child1 = next_child(dir1_path, dir1_iter)
        else:  # child2 > child1
            if (not both_exist) and (not left_only):
                yield child_paths(dir1_path, None, dir2_path, child2)
            child2 = next_child(dir2_path, dir2_iter)


def child_paths(dir1_path, child1, dir2_path, child2):
    child1_path = None
    child2_path = None
    
    if child1 is not None:
        child1_path = path.join(dir1_path, child1)
    else:
        child1_path = path.join(dir1_path, child2)
    
    if child2 is not None:
        child2_path = path.join(dir2_path, child2)
    else:
        child2_path = path.join(dir2_path, child1)
    
    return (child1_path, child2_path)

    
def next_child(parent_path, child_iter):
    while True:
        next_item = next(child_iter, None)
        if next_item is None:
            return next_item
        else:
            child_path = path.join(parent_path, next_item)
            if path.isdir(child_path):
                return next_item



