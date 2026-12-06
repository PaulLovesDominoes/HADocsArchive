from PIL import Image
from PIL import JpegImagePlugin
JpegImagePlugin._getmp = lambda x: None
Image.MAX_IMAGE_PIXELS = 1000000000

def analyze(digitalFilePath):
    imageJson = {}
    try:
        image = Image.open(digitalFilePath)
    except IOError as e:
        return (False, "Unable to open image file {0}. Error = {1}".format(digitalFilePath, e))
    else:
        imageInfo = image.info
        imageJson['dpi'] = imageInfo['dpi']
        imageJson['size'] = image.size
        imageJson['_module_type'] = "PIL:" + image.format
        image.close()
        return (True, imageJson)
        
    return (False, "Unable to open image file %s (unknown error)" % digitalFilePath)
