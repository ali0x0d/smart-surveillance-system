# Smart Surveillance System

A smart surveillance system that combines on-device video analysis with a web dashboard. An edge device next to the camera analyzes the video in real time, using image processing and deep learning for motion detection, human detection and face recognition. It sends the live video and detected events to a server, where the dashboard lets you watch the camera, review events and control the system from the browser.

## Features

- **Live view:** watch the camera in the browser, with detections marked on the video in real time.
- **Motion detection:** notices movement in the scene using image processing.
- **Human detection:** finds people with a deep-learning model, so shadows, pets or swaying trees don't raise alarms.
- **Face recognition:** tells known people apart from strangers.
- **Real-time alerts:** notifies you as soon as something is detected.
- **Event history:** saves detections as events you can review later.
- **Remote control:** configure and control the edge device from the dashboard.
- **Encrypted streams:** video is encrypted at the application layer, before it travels over the network.

## How it works

![How the camera, edge device, server and web dashboard connect](docs/architecture.svg)

- **Edge device:** captures the video and analyzes it on the device itself, then sends the live video and events to the server. Because the analysis happens next to the camera, the server doesn't have to analyze any video.
- **Server:** receives the video and events, keeps the event history, sends alerts and hosts the web dashboard.
- **Web dashboard:** shows the live video with detections, lists past events and sends your commands to the edge device through the server.

## Hardware

The edge software is designed to run on any computer that has Python and a camera. Detection speed depends on the device's processing power. The reference setup for this project is a **Raspberry Pi 5** with a **USB camera**.

## Getting started

The system runs as two parts, usually on two computers: the server and the edge device. Each needs Python 3.12 or newer and a copy of this repository:

```bash
git clone https://github.com/ali0x0d/smart-surveillance-system.git
cd smart-surveillance-system
```

To try it out, you can also run both parts on one computer with a webcam.

### 1. Start the server

On the computer that hosts the dashboard:

```bash
cd server
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app:app --host 0.0.0.0
```

The server listens on port 8000, and `--host 0.0.0.0` lets other devices on your network reach it, such as the edge device and your phone. The dashboard has no login, so only run the server on a network you trust.

### 2. Start the edge device

On the computer the camera is connected to:

```bash
cd edge
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Then set the edge device's settings in `.env`:

- **`SERVER_ADDRESS`:** the server's address and port, for example `192.168.1.10:8000`.
- **`CAMERA`:** the camera's number (`0`, `1`, ...) or, on Linux, its device path. A path from `/dev/v4l/by-id/` names the same camera even when the numbers change.

The defaults stream camera 0 to a server on the same computer, so a one-computer test needs no changes. Start the edge device:

```bash
python main.py
```

On Linux, the camera belongs to the `video` group. If `main.py` reports `Could not open camera` although `CAMERA` is right, add your user to that group and log in again:

```bash
sudo usermod -aG video $USER
```

### 3. Open the dashboard

In a browser, go to the server's address, for example `http://192.168.1.10:8000`, or `http://localhost:8000` on the server itself. The live video appears as soon as the edge device streams.

### Trying the camera

`camera.py` tries the camera without the server, which also helps to find the right `CAMERA` setting. Run it in `edge/`:

```bash
python camera.py --camera 1 picture   # save a picture from camera 1 to picture.jpg
python camera.py video 10             # record 10 seconds from camera 0 to video.mp4
python camera.py                      # show the live video in a window
```

The window needs a desktop and OpenCV's desktop build. On such a computer, install `requirements-desktop.txt` instead of `requirements.txt`. If the venv already has `requirements.txt`, uninstall `opencv-python-headless` first, because both builds install the same `cv2` package.
