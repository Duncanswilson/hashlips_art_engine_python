"""
GIF encoder for HashLips Art Engine Python.
Creates animated GIFs from generated frames.
"""

from pathlib import Path

from PIL import Image


class HashLipsGiffer:
    """GIF encoder wrapper for creating animated GIFs"""

    def __init__(
        self,
        filename: str | Path,
        width: int,
        height: int,
        repeat: int = 0,
        quality: int = 100,
        delay: int = 500,
    ) -> None:
        """
        Initialize the GIF encoder.

        Args:
            filename: Output file path for the GIF
            width: Width of the GIF in pixels
            height: Height of the GIF in pixels
            repeat: Number of times to loop (0 = infinite)
            quality: Quality setting (1-100, higher = better)
            delay: Delay between frames in milliseconds
        """
        self.filename = Path(filename)
        self.width = width
        self.height = height
        self.repeat = repeat
        self.quality = quality
        self.delay = delay
        self.frames: list[Image.Image] = []

    def start(self) -> None:
        """Begin recording frames"""
        self.frames = []

    def add(self, frame: Image.Image) -> None:
        """
        Add a frame to the GIF.

        Args:
            frame: PIL Image to add as a frame
        """
        # Convert to palette mode for GIF
        if frame.mode != "P":
            # Resize if needed
            if frame.size != (self.width, self.height):
                frame = frame.resize((self.width, self.height), Image.Resampling.LANCZOS)

            # Convert RGBA to RGB with white background for GIF
            if frame.mode == "RGBA":
                background = Image.new("RGB", frame.size, (255, 255, 255))
                background.paste(frame, mask=frame.split()[3])
                frame = background
            elif frame.mode != "RGB":
                frame = frame.convert("RGB")

        self.frames.append(frame.copy())

    def add_from_canvas(self, canvas: Image.Image) -> None:
        """
        Add the current canvas state as a frame.

        Args:
            canvas: PIL Image representing the canvas
        """
        self.add(canvas)

    def stop(self) -> None:
        """Finish GIF and write to file"""
        if not self.frames:
            print("No frames to save")
            return

        # Ensure output directory exists
        self.filename.parent.mkdir(parents=True, exist_ok=True)

        # Calculate duration in milliseconds
        duration = self.delay

        # Save as GIF
        self.frames[0].save(
            self.filename,
            save_all=True,
            append_images=self.frames[1:],
            duration=duration,
            loop=self.repeat,
            optimize=True,
        )

        print(f"Created gif at {self.filename}")

    def __enter__(self) -> "HashLipsGiffer":
        """Context manager entry"""
        self.start()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        """Context manager exit"""
        self.stop()
