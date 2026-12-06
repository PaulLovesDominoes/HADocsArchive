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

def execute(op, pipeline_data:PipelineData, do_undo=False):   ## pylint: disable=unused-argument
    image_container:ImageFile = pipeline_data.get("image")

    # Rotate the image!
    if op['direction'] not in ('vertical', 'horizontal'):
        raise ValueError("direction parameter for flip operation is incorrect, must be either 'vertical' or 'horizontal'", op['direction'])

    flip_code = 1  # 1 for Horizontal
    if op['direction'] == 'vertical':
        flip_code = 0 # 0 for vertical

    # if do_undo: --> Nothing to do. A flip is its own UNDO.

    image_container.set(cv.flip(image_container.get(), flip_code))

