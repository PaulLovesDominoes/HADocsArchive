import cv2 as cv

from operations import PipelineData
from operations.image import ImageFile

def init(pipeline_data:PipelineData):
    if not pipeline_data.contains("image"):
        pipeline_data.set("image", 
                          ImageFile(pipeline_data.item_id, 
                                    size=pipeline_data.size,
                                    source_version=pipeline_data.source_version,
                                    target_version=pipeline_data.target_version))

def can_undo():
    return True

def undo(op, pipeline_data:PipelineData):
    execute(op, pipeline_data, do_undo=True)

def execute(op, pipeline_data:PipelineData, do_undo=False):
    image_container:ImageFile = pipeline_data.get("image")

    # Rotate the image!
    degrees = int(op['degrees'])
    if degrees not in (90, -90, 180, -180):
        raise ValueError("degrees for rotate incorrect, must be +/- 90 or +/- 180", degrees)

    if do_undo:
        degrees = -degrees

    if degrees == 90:
        rotate_how = cv.ROTATE_90_CLOCKWISE
    elif degrees == -90:
        rotate_how = cv.ROTATE_90_COUNTERCLOCKWISE
    elif degrees in (-180, 180):
        rotate_how = cv.ROTATE_180
    else:
        raise ValueError("Degrees argument should be +/- 90 or +/- 180 degrees", degrees)

    image_container.set(cv.rotate(image_container.get(), rotate_how))

