"""The server: hosts the dashboard and relays the edge device's live video to it."""

import asyncio
from pathlib import Path

from fastapi import FastAPI, WebSocket
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from viewer import Viewer

DASHBOARD_DIR = Path(__file__).parent / "dashboard"

app = FastAPI()
viewers: set[Viewer] = set()
# Serves the dashboard's files, like /dashboard/style.css.
app.mount("/dashboard", StaticFiles(directory=DASHBOARD_DIR))


@app.get("/")
async def dashboard() -> FileResponse:
    """Send the dashboard page to the browser."""
    return FileResponse(DASHBOARD_DIR / "index.html")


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
