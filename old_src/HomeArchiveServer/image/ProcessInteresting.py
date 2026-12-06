# pylint: disable=C,W
import numpy
import matplotlib
import cv2 as cv
import os
# import dropbox
import datetime

imagesDir = "C:\\Users\\pnelsonst\\Desktop\\Interesting Images"
outputDir = "C:\\Users\\pnelsonst\\Dropbox\\Photos\\Weiss Scanning\\Interesting Images"

# Create a new imagesDbox Folder for today
imagesDboxFolder = '/Photos/Weiss Scanning/Interesting Images/' + str(datetime.date.today())

# print("Connecting to Dropbox...")
# dbox = dropbox.Dropbox('Pxudo7l5sEEAAAAAAAAONreGZhPU7XXHyvJgFdfzvHrEBi6Ak8kVVrg-i92UHTTP')

# print("Creating output folder...")
# try:
#   dbox.files_create_folder_v2(imagesDboxFolder, autorename=False)
# except dropbox.exceptions.ApiError as dboxError:
#   if dboxError.error._value.is_conflict():
#     print("Folder already exists, we assume that this is okay.")
#   else:
#     raise Exception('Unable to create drobox folder: ' + imagesDboxFolder)

# for entry in dbox.files_list_folder(imagesDboxFolder).entries:
#     print(entry.name)

exit()

def ConvertToJpeg600(fromPath, toPath):
  print("Reading image: " + fromPath)
  image = cv.imread(fromPath)
  print("Image Shape: ")
  print(image.shape)
  print("Image DType: ")
  print(image.dtype)
  print("Resizing...")
  imageResized = cv.resize(image, None, fx=0.5, fy=0.5)
  print("Resized Image Shape: ")
  print(imageResized.shape)
  print("Resized Image DType: ")
  print(imageResized.dtype)
  print("Writing to image: " + toPath)
  cv.imwrite(toPath, imageResized)

def UploadToDropbox(dbox, fromFile, toDest):
   dbox.files_alpha_upload(f, path, mode=WriteMode('add', None), autorename=False, client_modified=None, mute=False, property_groups=None)

#def GetDropboxLink(dbox, file):
#  sharing_create_shared_link(path, short_url=False, pending_upload=None)

#for item in os.listdir("/Users/pnelsonst/Desktop/Interesting Images"):
for root, dirs, files in os.walk(imagesDir):
  for file in files:
    #print file
    #print os.path.join(imagesDir, file)
    #print os.stat(os.path.join(imagesDir, file))
    lowerFile = file.lower()
    if(lowerFile.endswith(".tif") or lowerFile.endswith(".tiff")):
      print(file)
      (fileBase, fileExt) = os.path.splitext(file)
      print("File Base = '%s' | File Ext = '%s'" % (fileBase, fileExt))
      ConvertToJpeg600(os.path.join(imagesDir, file), 
                       os.path.join(outputDir, fileBase) + ".jpg")

