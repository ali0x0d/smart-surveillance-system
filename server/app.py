"""The server: relays the live video from the edge device to the browsers."""

import asyncio

from fastapi import FastAPI, WebSocket

from viewer import Viewer

app = FastAPI()
viewers: set[Viewer] = set()


@app.websocket("/edge")
async def edge(websocket: WebSocket) -> None:
    """Receive JPEG frames from the edge device and pass them to the viewers."""
    await websocket.accept()
    # One message is one frame. The loop ends when the edge device disconnects.
    async for frame in websocket.iter_bytes():
        for viewer in viewers:
            viewer.show(frame)
    print("The edge device disconnected")


@app.websocket("/live")
async def live(websocket: WebSocket) -> None:
    """Send the live video to a browser until it closes the page."""
    await websocket.accept()
    viewer = Viewer(websocket)
    viewers.add(viewer)
    # Send the frames in the background, so this can notice when the page closes.
    sending = asyncio.create_task(viewer.send_frames())
    try:
        # The page never sends anything, so this only returns when it closes.
        await websocket.receive()
    finally:
        viewers.remove(viewer)
        sending.cancel()
