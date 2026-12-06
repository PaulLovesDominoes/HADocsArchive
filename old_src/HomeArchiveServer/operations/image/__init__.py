import os

from os import path
import cv2 as cv
import numpy

import api

#
# The Image file class:  This is used to hold in-memory images as they are being processed by a sequence of operations
#
class ImageFile():
    def __init__(self, item_id, size="sm", source_version=0, target_version=1):
        self.item_id = item_id
        self.size = size
        self.target_version = target_version
        self.from_version = source_version

        if target_version == 0:
            raise ValueError("Creating an image file where the target version is the original file - this is not allowed", item_id, size, target_version)

        if self.size is None or self.size not in api.SIZES:
            raise ValueError("Size specified for operation execution is not allowed", item_id, size)

        self.from_file = api.id_to_file2(self.item_id, size, source_version)
        self.to_file = api.id_to_file2(self.item_id, size, target_version)

        self.image = cv.imread(self.from_file)

    def close(self):
        cv.imwrite(self.to_file, self.image)

    def set(self, image):
        self.image = image

    def get(self):
        return self.image
