"""Sends the live video to one browser.

Example:

    viewer = Viewer(websocket)  # a browser that opened /live
    sending = asyncio.create_task(viewer.send_frames())
    viewer.show(frame)  # for each frame from the edge device
    sending.cancel()  # when the page closes
"""

import asyncio

from fastapi import WebSocket, WebSocketDisconnect


class Viewer:
    """A browser with the dashboard open."""

    def __init__(self, websocket: WebSocket) -> None:
        self._websocket = websocket
        self._frame = b""
        self._new_frame = asyncio.Event()

    def show(self, frame: bytes) -> None:
        """Hand over a new frame, without waiting for the browser."""
        self._frame = frame  # Replaces a frame the browser hasn't got yet.
        self._new_frame.set()

    async def send_frames(self) -> None:
        """Send each new frame to the browser."""
        try:
            while True:
                await self._new_frame.wait()
                self._new_frame.clear()
                await self._websocket.send_bytes(self._frame)
        except WebSocketDisconnect:
            pass  # The browser closed the page while a frame was being sent.
