"""Finds people in the camera's live video.

Example:

    person = PersonDetector()
    boxes = person.detect(frame)  # a box around each person
    if boxes:
        print("Someone is there")
"""

from pathlib import Path

import cv2

from vision.box import Box

# YOLO26n, a small neural network by Ultralytics (AGPL-3.0), from
# https://github.com/ultralytics/assets/releases/tag/v8.4.0
MODEL_FILE = Path(__file__).parent.parent / "models" / "yolo26n.onnx"
MODEL_SIZE = 640  # The model looks at a square picture, this many pixels wide.
PERSON = 0  # The model knows 80 kinds of things. Number 0 is a person.
MIN_SCORE = 0.25  # How sure the model must be that it sees a person, from 0 to 1.
GRAY = (114, 114, 114)  # The model was trained with this gray around its pictures.


class PersonDetector:
    """Finds people by running a neural network on each frame."""

    def __init__(self):
        self._model = cv2.dnn.readNetFromONNX(str(MODEL_FILE))

    def detect(self, frame) -> list[Box]:
        """Return a box around each person in the frame.

        The list is empty when there's nobody.
        """
        height, width = frame.shape[:2]
        side = max(height, width)
        # Fill the frame up to a square, so the model doesn't see stretched people.
        square = cv2.copyMakeBorder(
            frame, 0, side - height, 0, side - width, cv2.BORDER_CONSTANT, value=GRAY
        )
        # The model wants colors from 0 to 1 in the order red, green, blue.
        # OpenCV has them from 0 to 255 in the order blue, green, red.
        picture = cv2.dnn.blobFromImage(
            square, 1 / 255, (MODEL_SIZE, MODEL_SIZE), swapRB=True
        )
        self._model.setInput(picture)
        # One row for each thing it found: left, top, right, bottom, score, kind.
        things = self._model.forward()[0]
        people = things[(things[:, 5] == PERSON) & (things[:, 4] >= MIN_SCORE)]
        # From the model's pixels to the frame's, and not past the frame's edges.
        corners = people[:, :4] * (side / MODEL_SIZE)
        corners = corners.clip(0, (width, height, width, height)).round().astype(int)
        return [
            (left, top, right - left, bottom - top)
            for left, top, right, bottom in corners.tolist()
        ]
