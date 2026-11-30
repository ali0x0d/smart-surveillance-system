// The live video: draws the camera's frames from the server on the page.

const RETRY_SECONDS = 1;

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
        const jpeg = this.#newest;
        this.#newest = null;
        const image = await createImageBitmap(jpeg);
        if (this.#canvas.width !== image.width || this.#canvas.height !== image.height) {
          this.#canvas.width = image.width;
          this.#canvas.height = image.height;
          // style.css needs the video's shape to fit it in the window.
          this.#canvas.style.setProperty("--ratio", image.width / image.height);
        }
        this.#context.drawImage(image, 0, 0);
        image.close();
      }
    } finally {
      // Also after an error, so the next frame still gets drawn.
      this.#drawing = false;
    }
  }
}

new LiveView(document.getElementById("video")).connect();
