#!/usr/bin/env python3
"""
Pixelation utility for HashLips Art Engine Python.
Converts generated images to pixelated versions.
"""

import shutil
import sys
from pathlib import Path

from PIL import Image

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from config import default_config


def pixelate_images(
    build_dir: Path | None = None,
    pixel_ratio: float | None = None,
    output_dir_name: str = "pixel_images",
    config=None,
) -> Path | None:
    """
    Convert generated images to pixelated versions.

    Args:
        build_dir: Path to build directory
        pixel_ratio: Ratio for pixelation (smaller = more pixelated)
        output_dir_name: Name of output directory within build
        config: Configuration object

    Returns:
        Path to pixelated images directory, or None if failed
    """
    cfg = config or default_config
    build_path = Path(build_dir) if build_dir else cfg.build_dir

    # Get pixel ratio from config
    ratio = pixel_ratio or cfg.pixel_format.ratio
    width = cfg.format.width
    height = cfg.format.height

    # Setup directories
    input_dir = build_path / "images"
    output_dir = build_path / output_dir_name

    if not input_dir.exists():
        print(f"Input directory not found: {input_dir}")
        return None

    # Clean and create output directory
    if output_dir.exists():
        shutil.rmtree(output_dir)
    output_dir.mkdir(parents=True)

    # Get all images
    image_files = list(input_dir.glob("*.png")) + list(input_dir.glob("*.jpg"))

    if not image_files:
        print("No images found to pixelate")
        return None

    # Process each image
    for image_path in image_files:
        try:
            img = Image.open(image_path)

            # Calculate small size
            small_w = max(1, int(width * ratio))
            small_h = max(1, int(height * ratio))

            # Downscale (nearest neighbor for pixel look)
            small = img.resize((small_w, small_h), Image.Resampling.NEAREST)

            # Upscale back to original size (nearest neighbor to preserve pixels)
            pixelated = small.resize((width, height), Image.Resampling.NEAREST)

            # Save
            output_path = output_dir / image_path.name
            pixelated.save(output_path, "PNG")
            print(f"Pixelated image: {image_path.name}")

        except Exception as e:
            print(f"Error processing {image_path}: {e}")

    print(f"\nPixelated images saved to: {output_dir}")
    return output_dir


def main() -> int:
    """Main entry point for pixelation"""
    import argparse

    parser = argparse.ArgumentParser(description="Pixelate generated images")
    parser.add_argument(
        "--build-dir",
        type=Path,
        help="Path to build directory",
    )
    parser.add_argument(
        "--ratio",
        type=float,
        help="Pixel ratio (smaller = more pixelated)",
    )
    parser.add_argument(
        "--output-dir",
        type=str,
        default="pixel_images",
        help="Name of output directory",
    )

    args = parser.parse_args()

    result = pixelate_images(
        build_dir=args.build_dir,
        pixel_ratio=args.ratio,
        output_dir_name=args.output_dir,
    )

    return 0 if result else 1


if __name__ == "__main__":
    sys.exit(main())
