"""Package for processing images in various ways. Currently very embrionic.
"""
import os
from os import path
import datetime
import shutil
import re

import cv2 as cv
import numpy

import archive.inventory as inventory
from utils import dir_utils, file_utils, json_utils

RENDITIONS_FOLDER = "_renditions"
LARGE_RENDITION_SIZE = 1920
SMALL_RENDITION_SIZE = 480


###
### CONSTRUCTING INVENTORY JSON FILES FOR ALL DIRECTORIES
### 

def create_renditions_in_derived(archive_dir, derived_dir):
    """Creates a folder, '_renditions', which holds various renditions of images.
    Currently only creates a _large rendition with maximum 960 pixels on the largest side.
    """
    # Don't compute renditions for derived directories
    # (which are probably renditions already, so don't create renditions of renditions)
    if dir_utils.is_derived_dir(archive_dir):
        return

    # Check that the derived directory exists, if not, then create it
    if not path.exists(derived_dir):
        os.makedirs(derived_dir, exist_ok=True)
    if not path.exists(derived_dir):
        raise Exception("Unable to create directory: " + derived_dir)

    archive_dir_inventory = inventory.Inventory(archive_dir)
    for child in dir_utils.sorted_dir(archive_dir):
        child_path = path.join(archive_dir, child)
        
        # If not a file, then skip?
        if not path.exists(child_path):
            continue
        if path.isdir(child_path):
            continue

        # If a hidden file, then skip
        if file_utils.is_hidden(child):
            continue
        # Skip anything which is not in the inventory
        if child not in archive_dir_inventory:
            continue

        child_cleansed = child.replace(".","_")

        # Get the technical metadata for the file
        tech_md = archive_dir_inventory[child].tech_md()
        
        # Is the child an image I understand?
        if tech_md is None:
            print("NO TECH MD:  " + child_path)
            continue
        if "size" not in tech_md:
            continue
        size = tech_md.get("size")

        image = make_rendition(
            child_path, size, 
            path.join(derived_dir, child_cleansed + "_lg.jpg"), LARGE_RENDITION_SIZE, 
            image=None)

        make_rendition(
            child_path, size, 
            path.join(derived_dir, child_cleansed + "_sm.jpg"), SMALL_RENDITION_SIZE, 
            image=image)


def make_rendition(from_file, from_size, to_file, max_dimension, image=None):

    # If the rendition already exists, then skip it
    if path.exists(to_file):
        return None

    print(from_file + " ->  " + to_file)

    if image is None:
        # Read the image into memory
        image = cv.imread(from_file)
        
    # Get the child's coordinates, determine amount of shrinkage required
        # LARGE:  (960,540)  <<- only large for now
        # SMALL:  (480,270)
    size_x = from_size[0]
    size_y = from_size[1]
    
    # Is it already small enough?
    shrink = 1.0
    if size_x > size_y:
        if size_x > max_dimension:
            shrink = max_dimension / size_x
    else:
        if size_y > max_dimension:
            shrink = max_dimension / size_y
    
    # Create or copy the file to renditions
    if shrink < 0.95:
        image_resized = cv.resize(image, None, fx=shrink, fy=shrink, interpolation=cv.INTER_AREA)
    else:
        image_resized = image
    
    # Need to compute to path with ".jpg" suffix!
    cv.imwrite(to_file, image_resized)

    return image


###
### CONSTRUCTING INVENTORY JSON FILES FOR ALL DIRECTORIES
### OLD OLD OLD - CREATES RENDITIONS DIRECTLY IN ARCHIVE - NO LONGER USED
### 

def create_renditions(image_dir):
    """Creates a folder, '_renditions', which holds various renditions of images.
    Currently only creates a _large rendition with maximum 960 pixels on the largest side.
    """
    # Don't compute renditions for derived directories
    # (which are probably renditions already, so don't create renditions of renditions)
    if dir_utils.is_derived_dir(image_dir):
        return

    image_dir_inventory = inventory.Inventory(image_dir)
    for child in dir_utils.sorted_dir(image_dir):
        child_path = path.join(image_dir, child)
        
        # If not a file, then skip?
        if not path.exists(child_path):
            continue
        if path.isdir(child_path):
            continue

        # If a hidden file, then skip
        if file_utils.is_hidden(child):
            continue
        
        # Skip anything which is not in the inventory
        if child not in image_dir_inventory:
            continue

        # Check that the renditions directory exists, if not, then create it
        rendition_dir = path.join(image_dir, RENDITIONS_FOLDER)
        if not path.exists(rendition_dir):
            os.makedirs(rendition_dir, exist_ok=True)

        path_parts = path.splitext(child)
        child_minus_extension = child
        if len(path_parts) >= 2:
            child_minus_extension = path_parts[0]

        # If the rendition already exists, then skip it
        to_path = path.join(rendition_dir, child_minus_extension + "_large.jpg")
        if path.exists(to_path):
            continue
        
        print("->  " + to_path)
        # Get the inventory entry for the file
        image_inventory = image_dir_inventory[child]
        tech_md = image_inventory.tech_md()
        
        # Is the child an image I understand?
        if "size" not in tech_md:
            continue
        size = tech_md.get("size")

        # Get the child's coordinates, determine amount of shrinkage required
            # LARGE:  (960,540)  <<- only large for now
            # SMALL:  (480,270)
        size_x = size[0]
        size_y = size[1]
        
        # Is it already small enough?
        shrink = 1.0
        if size_x > size_y:
            if size_x > LARGE_RENDITION_SIZE:
                shrink = LARGE_RENDITION_SIZE / size_x
        else:
            if size_y > LARGE_RENDITION_SIZE:
                shrink = LARGE_RENDITION_SIZE / size_y
        
        # Create or copy the file to renditions
        image = cv.imread(child_path)
        if shrink < 0.95:
            image_resized = cv.resize(image, None, fx=shrink, fy=shrink)
        else:
            image_resized = image
        
        # Need to compute to path with ".jpg" suffix!
        cv.imwrite(to_path, image_resized)


def extract_images_list_from_archive(images_list, archive_dir, dest_dir):
    with open(images_list) as f:
        for image_path in f:
            print("INPUT FILE: |" + image_path + "|")
            image_path = image_path.strip()
            if len(image_path) <= 2:
                continue
            if image_path.startswith('"'):
                image_path = image_path[1:]
            if image_path.endswith('"'):
                image_path = image_path[:-1]
            image_path = image_path.replace("\\_renditions","")
            image_path = image_path.replace("_large","")

            print("Extracting image: " + image_path)
            extract_from_archive(image_path, archive_dir, dest_dir)


def extract_from_archive(image_path, archive_dir, dest_dir):
    """Extracts an image from the archive, converts it to JPEG (to make it smaller)
    and writes it to the destination directory.
    """

    # If not a file, then skip?
    if not path.exists(image_path):
        image_path = image_path.replace(".jpg",".tif")
        if not path.exists(image_path):
            return

    if path.isdir(image_path):
        return

    # If a hidden file, then skip
    if file_utils.is_hidden(image_path):
        return
    
    # Check that the destination directory exists, if not, then create it
    if not path.exists(dest_dir):
        os.makedirs(dest_dir, exist_ok=True)

    prefix = ""
    image_dir = path.dirname(image_path)
    if image_path.startswith(archive_dir):
        prefix = image_path[len(archive_dir):]
    else:
        prefix = image_dir

    if len(prefix) > 2 and prefix[1] == ':':
        prefix = prefix[2:]

    while prefix.startswith('/'):
        prefix = prefix[1:]
    while prefix.startswith('\\'):
        prefix = prefix[1:]
    while prefix.endswith('/'):
        prefix = prefix[:-1]
    while prefix.endswith('\\'):
        prefix = prefix[:-1]

    prefix = prefix.replace("\\","_")
    prefix = prefix.replace("/","_")
    prefix = prefix.replace(":","_")
    prefix = prefix.replace(".","_")

    print("PATH PREFIX: " + prefix)
    prefix += "_"

    image_basename = path.basename(image_path)
    path_parts = path.splitext(image_basename)
    file_minus_extension = image_basename
    if len(path_parts) >= 2:
        file_minus_extension = path_parts[0]

    # If the rendition already exists, then skip it
    to_path = path.join(dest_dir, prefix + file_minus_extension + ".jpg")
    i = 2
    while path.exists(to_path):
        to_path = path.join(dest_dir, prefix + file_minus_extension + "_" + str(i) + ".jpg")
    
    print("COPY IMAGE %s -> %s" % (image_path, to_path))
    # Get the inventory entry for the file

    
    # Create or copy the file to renditions
    image = cv.imread(image_path)
    
    # Need to compute to path with ".jpg" suffix!
    cv.imwrite(to_path, image)

# def _inventory_contents(item_path, quick):
#     global rebuild_file_count
#     needs_write = False
#     print('.', end='')
#     # print("Inventory the contents of: " + item_path)
    
#     dir_inventory = Inventory(item_path)

#     # Scan through the children    
#     for item_name in sorted_dir(item_path):
#         if(item_name == INVENTORY_FILE):
#             continue

#         entry_path = path.join(item_path, item_name)
        
#         # We don't store sub-directories in the contents (not anymore)
#         if path.isdir(entry_path):
#           continue
          
#         storage_md = get_storage_md(entry_path)
        
#         #
#         # Check to see if the file is the same so we don't need to reprocess it
#         if quick and (item_name in dir_inventory):
#             entry = dir_inventory[item_name]
            
#             sig = entry.signature()
#             if (sig is None) or len(sig) < 32:
#                 pass  #  Signature is invalid, re-build this file
    
#             elif contained_within(storage_md, entry.get("storage_md"), value_filter=value_filter):
#                 # If the quick values (last modified, created, size) are the same as in the current inventory, then nothing to do
#                 continue

#             else:
#                 print("Metadata different: ")
#                 print("   Source: " + json.dumps(storage_md))
#                 print("   Dest  : " + json.dumps(entry.get("storage_md")))

#         # 
#         # Rebuild the metadata
#         rebuild_file_count += 1
#         item = InventoryItem({
#             'name':item_name,
#             'type':"digital-file",
#             'storage_md':storage_md,
#             'tech_md':filetypes.analyze(entry_path)
#         })
            
#         dir_inventory.replace(item)
#         needs_write = True
    
#     if needs_write:
#         dir_inventory.write()


# def value_filter(key, value):
#     if key == "modified" or key == "created":
#         return value[:19]
#     else:
#         return value

# ###
# ### UTILITIES for MANAGING INVENTORY FILES
# ### 

# def removeall(tree_path):
#     """Remove all of the inventory.json files from the directory tree."""
#     for dir_path in walk_dirs(tree_path):
#         inventory_path = path.join(dir_path, INVENTORY_FILE)
#         if(path.exists(inventory_path)):
#             os.remove(inventory_path)


