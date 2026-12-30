"""Runs the edge device: streams the camera's live video to the server.

    python main.py

It also watches the video for motion, people and faces: it prints when motion
starts and stops, and sends each frame with a box around each area that moved,
each person and each face.
The settings are read from .env next to this file; .env.example lists them.
Without .env, it streams camera 0 to the server on this computer.
"""

import json
import os
from pathlib import Path

import cv2
from dotenv import load_dotenv

from camera import Camera
from stream import Stream
from vision.box import Box
from vision.motion import MotionDetector
from vision.person import PersonDetector
from vision.face import FaceDetector

ENV_FILE = Path(__file__).parent / ".env"
JPEG_QUALITY = 80  # Lower means less data to send, but a blurrier picture.
RETRY_SECONDS = 2  # How long to wait before connecting to the server again.


def to_jpeg(frame, quality: int) -> bytes:
    """Encode a frame as JPEG, with a quality from 0 to 100."""
    ok, buffer = cv2.imencode(".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, quality])
    if not ok:
        raise RuntimeError("Could not encode the frame as JPEG")
    return buffer.tobytes()


def to_message(
    jpeg: bytes, motion: list[Box], people: list[Box], faces: list[Box]
) -> bytes:
    """Pack a frame's JPEG and its boxes into one message for the server.

    The message is the header's length (4 bytes, big-endian), the header as JSON,
    like {"motion": [[x, y, width, height]], "people": [], "faces": []}, and then
    the JPEG. live.js unpacks it.
    """
    header = json.dumps({"motion": motion, "people": people, "faces": faces}).encode()
    return len(header).to_bytes(4, "big") + header + jpeg


def main() -> None:
    load_dotenv(ENV_FILE)
    address = os.environ.get("SERVER_ADDRESS", "localhost:8000")
    camera_source = os.environ.get("CAMERA", "0")

    camera = Camera(camera_source)
    motion = MotionDetector()
    person = PersonDetector()
    face = FaceDetector()
    # JPEG is already compressed, so compressing it again would only cost CPU time.
    stream = Stream(f"ws://{address}/edge", retry_seconds=RETRY_SECONDS, compress=False)
    was_moving = False
    try:
        while True:
            frame = camera.read()
            motion_boxes = motion.detect(frame)
            person_boxes = person.detect(frame)
            face_boxes = face.detect(frame)
            moving = len(motion_boxes) > 0
            if moving != was_moving:
                was_moving = moving
                print("Motion started" if moving else "Motion stopped")
            jpeg = to_jpeg(frame, JPEG_QUALITY)
            stream.send(to_message(jpeg, motion_boxes, person_boxes, face_boxes))
    except KeyboardInterrupt:
        pass  # Stop quietly on Ctrl+C.
    finally:
        stream.close()
        camera.close()


if __name__ == "__main__":
    main()
