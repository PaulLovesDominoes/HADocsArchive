# Operations

## Executing Operations on Items

A "composite operation" is basically a list of identifiers and the operation to be performed on them.

COMPOSITE OPERATION ARGUMENTS:
* **ids** - The list of item IDs upon which the operation is to be performed
* **size** - The size of the image which will be needed to display
  * Can be blank if "size" is not required (e.g. for the 'reset' command)

A SAMPLE COMPOSITE OPERATION:

    {
        "ids":["Weiss Memories\Box 13\Assorted Newspapers/IMG_0000.jpg"],
        "size":"sm",
        "op":{
            "type":"simple-rotate",
            "degrees":90
        }
    }


# Available Operations

COMMON ARGUMENTS FOR ALL OPERATIONS:
* **type** - The operation to perform

LIST OF OPERATIONS ABOUT OPERATIONS:
* **revert** - Undo the last operation for an item.
* **revert-all** - Reset an item back to its original state, clearing all operations for the item.
* **rebuild** - Rebuild the image from the original file, applying all operations in sequence.

LIST OF IMAGE MANIPULATION OPERATIONS:
* **rotate** - Rotate an image by +/- 90 degrees.
* **flip** - Flip an image either vertically or horizontally.

---

## revert

Reverts (e.g. undoes) the last operation for an item. Returns the image to the state before the last operation and removes the operation from the operations list for the image.

Arguments:  None

Example:

    {
        "type":"revert"
    }

---

## revert-all

Reverts an item back to its original state, clearing all operations for the item.

Arguments:  None

Example:

    {
        "type":"revert-all"
    }

---

## rebuild

Rebuild the item from the first operation. Usually used when something goes wrong.

Arguments:  None

Example:

    {
        "type":"rebuild"
    }

## rotate

Rotate an image by +/- 90 degrees. No part of the image is lost (what was the height of the image now becomes the width, and vice versa).

Arguments:
* degrees - The number of degrees to rotate the image, must be either 90 or -90

Example:

    {
        "type":"simple-rotate",
        "degrees":90
    }

---

## flip

Flip an image by either horizontally or vertically. No part of the image is lost. Dimensions remain the same.

Arguments:
* direction - Either 'vertical' (top to bottom) or 'horizontal' (left to right).

Example:

    {
        "type":"flip",
        "direction":"vertical"
    }

---

