"""Finds motion in the camera's live video.

Example:

    motion = MotionDetector()
    boxes = motion.detect(frame)  # a box around each area that moved
    if boxes:
        print("Something moved")
"""

import cv2

BLUR = 15  # Blur size in pixels (odd), so camera noise doesn't count as motion.
THRESHOLD = 25  # How much a pixel must change, from 0 to 255, to count as changed.
MIN_AREA_PERCENT = 0.03  # How much of the picture must change to count as motion.

Box = tuple[int, int, int, int]  # x, y, width, height, in the frame's pixels


class MotionDetector:
    """Finds motion by comparing each frame with the one before it."""

    def __init__(self):
        self._previous = None  # The previous frame: gray and blurred.

    def detect(self, frame) -> list[Box]:
        """Return a box around each area that moved since the previous frame.

        The list is empty when nothing moved.
        """
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        gray = cv2.GaussianBlur(gray, (BLUR, BLUR), 0)
        previous, self._previous = self._previous, gray
        if previous is None:
            return []  # The first frame has nothing to compare with.
        # Match the previous frame's brightness, so the camera adjusting its
        # exposure, or a light switching on, mostly doesn't count as motion.
        gray = cv2.convertScaleAbs(gray, alpha=previous.mean() / max(gray.mean(), 1))
        difference = cv2.absdiff(previous, gray)
        _, changed = cv2.threshold(difference, THRESHOLD, 255, cv2.THRESH_BINARY)
        if cv2.countNonZero(changed) < MIN_AREA_PERCENT / 100 * changed.size:
            return []
        return self._boxes(changed)

    def _boxes(self, changed) -> list[Box]:
        """Return a box around each area of changed pixels."""
        # Grow the areas a little, so the parts of one moving thing join up.
        changed = cv2.dilate(changed, None, iterations=2)
        # Only the outline of each area: holes inside it don't need boxes.
        contours, _ = cv2.findContours(
            changed, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
        )
        return [cv2.boundingRect(contour) for contour in contours]
