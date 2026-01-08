#!/usr/bin/env python3
"""
Preview GIF generator for HashLips Art Engine Python.
Creates an animated GIF preview of the generated collection.
"""

import random
import sys
from pathlib import Path

from PIL import Image

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from config import default_config
from giffer import HashLipsGiffer


def create_preview_gif(
    build_dir: Path | None = None,
    number_of_images: int | None = None,
    order: str | None = None,
    delay: int | None = None,
    repeat: int | None = None,
    quality: int | None = None,
    image_name: str | None = None,
    config=None,
) -> Path | None:
    """
    Create animated preview GIF of collection.

    Args:
        build_dir: Path to build directory
        number_of_images: Number of images to include in GIF
        order: Order of images - "ASC", "DESC", or "MIXED"
        delay: Delay between frames in milliseconds
        repeat: Number of loops (0 = infinite)
        quality: GIF quality setting
        image_name: Output filename
        config: Configuration object

    Returns:
        Path to generated preview GIF, or None if failed
    """
    cfg = config or default_config
    build_path = Path(build_dir) if build_dir else cfg.build_dir

    # Get settings from config or use defaults
    preview_gif_cfg = cfg.preview_gif
    num_images = number_of_images or preview_gif_cfg.number_of_images
    img_order = order or preview_gif_cfg.order
    frame_delay = delay or preview_gif_cfg.delay
    loop_count = repeat if repeat is not None else preview_gif_cfg.repeat
    gif_quality = quality or preview_gif_cfg.quality
    img_name = image_name or preview_gif_cfg.image_name

    # Get format dimensions
    width = cfg.format.width
    height = cfg.format.height

    # Find all images
    images_dir = build_path / "images"
    if not images_dir.exists():
        print(f"Images directory not found: {images_dir}")
        return None

    image_files = sorted(images_dir.glob("*.png"))

    if not image_files:
        print("No images found in build directory")
        return None

    if len(image_files) < num_images:
        print(f"Warning: Only {len(image_files)} images available, requested {num_images}")
        num_images = len(image_files)

    # Order images
    if img_order == "DESC":
        image_files = list(reversed(image_files))
    elif img_order == "MIXED":
        random.shuffle(image_files)

    # Limit to requested number
    image_files = image_files[:num_images]

    print(f"Preparing a {width}x{height} project preview with {len(image_files)} images.")

    # Create GIF
    output_path = build_path / img_name
    giffer = HashLipsGiffer(
        filename=output_path,
        width=width,
        height=height,
        repeat=loop_count,
        quality=gif_quality,
        delay=frame_delay,
    )

    giffer.start()

    for image_path in image_files:
        try:
            img = Image.open(image_path)
            giffer.add(img)
        except Exception as e:
            print(f"Error processing image {image_path}: {e}")

    giffer.stop()

    return output_path


def main() -> int:
    """Main entry point for preview GIF generation"""
    import argparse

    parser = argparse.ArgumentParser(description="Generate animated preview GIF")
    parser.add_argument(
        "--build-dir",
        type=Path,
        help="Path to build directory",
    )
    parser.add_argument(
        "--num-images",
        type=int,
        help="Number of images to include",
    )
    parser.add_argument(
        "--order",
        choices=["ASC", "DESC", "MIXED"],
        help="Image order",
    )
    parser.add_argument(
        "--delay",
        type=int,
        help="Delay between frames in milliseconds",
    )
    parser.add_argument(
        "--output",
        type=str,
        help="Output filename",
    )

    args = parser.parse_args()

    result = create_preview_gif(
        build_dir=args.build_dir,
        number_of_images=args.num_images,
        order=args.order,
        delay=args.delay,
        image_name=args.output,
    )

    return 0 if result else 1


if __name__ == "__main__":
    sys.exit(main())
