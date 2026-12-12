"""Finds motion in the camera's live video.

Example:

    motion = MotionDetector()
    if motion.detect(frame):
        print("Something moved")
"""

import cv2

BLUR = 15  # Blur size in pixels (odd), so camera noise doesn't count as motion.
THRESHOLD = 25  # How much a pixel must change, from 0 to 255, to count as changed.
MIN_AREA_PERCENT = 0.03  # How much of the picture must change to count as motion.


class MotionDetector:
    """Finds motion by comparing each frame with the one before it."""

    def __init__(self):
        self._previous = None  # The previous frame: gray and blurred.

    def detect(self, frame) -> bool:
        """Return whether something moved since the previous frame."""
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        gray = cv2.GaussianBlur(gray, (BLUR, BLUR), 0)
        previous, self._previous = self._previous, gray
        if previous is None:
            return False  # The first frame has nothing to compare with.
        # Match the previous frame's brightness, so the camera adjusting its
        # exposure, or a light switching on, mostly doesn't count as motion.
        gray = cv2.convertScaleAbs(gray, alpha=previous.mean() / max(gray.mean(), 1))
        difference = cv2.absdiff(previous, gray)
        _, changed = cv2.threshold(difference, THRESHOLD, 255, cv2.THRESH_BINARY)
        return cv2.countNonZero(changed) >= MIN_AREA_PERCENT / 100 * changed.size
