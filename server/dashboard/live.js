// The live video: draws the camera's frames from the server on the page,
// with a box around each area where the edge device found motion.

const RETRY_SECONDS = 1;
const BOX_COLOR = "#ffd60a"; // Yellow stands out on most scenes.
const BOX_WIDTH = 2; // In the video's pixels.

/** A canvas that shows the live video. */
class LiveView {
  #canvas;
  #context;
  #newest = null; // The newest frame that isn't drawn yet.
  #drawing = false;

  constructor(canvas) {
    this.#canvas = canvas;
    this.#context = canvas.getContext("2d");
  }

  /** Connects to the server, and connects again whenever the connection is lost. */
  connect() {
    const socket = new WebSocket("/live");
    socket.onmessage = (event) => {
      this.#newest = event.data;
      if (!this.#drawing) {
        this.#draw();
      }
    };
    socket.onclose = () => {
      setTimeout(() => this.connect(), RETRY_SECONDS * 1000);
    };
  }

  /**
   * Draws one frame at a time. Frames that arrive meanwhile replace each other,
   * so only the newest is drawn next, like on the server.
   */
  async #draw() {
    this.#drawing = true;
    try {
      while (this.#newest) {
        const message = this.#newest;
        this.#newest = null;
        const { jpeg, boxes } = await unpack(message);
        const image = await createImageBitmap(jpeg);
        if (this.#canvas.width !== image.width || this.#canvas.height !== image.height) {
          this.#canvas.width = image.width;
          this.#canvas.height = image.height;
          // style.css needs the video's shape to fit it in the window.
          this.#canvas.style.setProperty("--ratio", image.width / image.height);
        }
        this.#context.drawImage(image, 0, 0);
        image.close();
        this.#drawBoxes(boxes);
      }
    } finally {
      // Also after an error, so the next frame still gets drawn.
      this.#drawing = false;
    }
  }

  /** Draws a box around each area where motion was found. */
  #drawBoxes(boxes) {
    // Set every time, because resizing the canvas resets them.
    this.#context.strokeStyle = BOX_COLOR;
    this.#context.lineWidth = BOX_WIDTH;
    for (const [x, y, width, height] of boxes) {
      this.#context.strokeRect(x, y, width, height);
    }
  }
}

/**
 * Splits a message from the edge device into its JPEG and its boxes. The message
 * is the header's length (4 bytes), the header as JSON, then the JPEG, as packed
 * by to_message() in edge/main.py.
 */
async function unpack(message) {
  const length = new DataView(await message.slice(0, 4).arrayBuffer()).getUint32(0);
  const header = JSON.parse(await message.slice(4, 4 + length).text());
  return { jpeg: message.slice(4 + length), boxes: header.boxes };
}

new LiveView(document.getElementById("video")).connect();
