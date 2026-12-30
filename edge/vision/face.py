"""Finds faces in the camera's live video.

Example:

    face = FaceDetector()
    boxes = face.detect(frame)  # a box around each face
    if boxes:
        print("Someone's face is in view")
"""

from pathlib import Path

import cv2

from vision.box import Box

# YuNet, a very small neural network for faces (MIT license), from
# https://github.com/opencv/opencv_zoo/tree/main/models/face_detection_yunet
MODEL_FILE = (
    Path(__file__).parent.parent / "models" / "face_detection_yunet_2026may.onnx"
)
MIN_SCORE = 0.8  # How sure the model must be that it sees a face, from 0 to 1.


class FaceDetector:
    """Finds faces by running a neural network on each frame."""

    def __init__(self):
        size = (640, 480)  # Only to start with: detect() sets each frame's own size.
        self._model = cv2.FaceDetectorYN.create(str(MODEL_FILE), "", size, MIN_SCORE)

    def detect(self, frame) -> list[Box]:
        """Return a box around each face in the frame.

        The list is empty when there's no face.
        """
        height, width = frame.shape[:2]
        self._model.setInputSize((width, height))
        _, faces = self._model.detect(frame)
        if faces is None:
            return []
        # Each row starts with the face's box: left, top, width, height.
        corners = faces[:, :4]
        corners[:, 2:] += corners[:, :2]  # Now left, top, right, bottom.
        # Not past the frame's edges, for a face that's only partly in view.
        corners = corners.clip(0, (width, height, width, height)).round().astype(int)
        return [
            (left, top, right - left, bottom - top)
            for left, top, right, bottom in corners.tolist()
        ]
