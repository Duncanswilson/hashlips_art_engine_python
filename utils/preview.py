#!/usr/bin/env python3
"""
Preview image generator for HashLips Art Engine Python.
Creates a thumbnail grid collage of the generated collection.
"""

import json
import sys
from pathlib import Path

from PIL import Image

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from config import default_config


def create_preview(
    build_dir: Path | None = None,
    thumb_width: int | None = None,
    thumb_per_row: int | None = None,
    image_name: str | None = None,
    config=None,
) -> Path | None:
    """
    Generate thumbnail grid collage of entire collection.

    Args:
        build_dir: Path to build directory
        thumb_width: Width of each thumbnail in pixels
        thumb_per_row: Number of thumbnails per row
        image_name: Output filename for preview image
        config: Configuration object

    Returns:
        Path to generated preview image, or None if failed
    """
    cfg = config or default_config
    build_path = Path(build_dir) if build_dir else cfg.build_dir

    # Get preview settings from config or use defaults
    preview_cfg = cfg.preview
    thumb_w = thumb_width or preview_cfg.thumb_width
    thumbs_row = thumb_per_row or preview_cfg.thumb_per_row
    img_name = image_name or preview_cfg.image_name
    image_ratio = preview_cfg.image_ratio

    # Calculate thumb height
    thumb_h = int(thumb_w * image_ratio)

    # Read metadata
    metadata_path = build_path / "json" / "_metadata.json"
    if not metadata_path.exists():
        print(f"Metadata file not found: {metadata_path}")
        return None

    with open(metadata_path) as f:
        metadata_list = json.load(f)

    if not metadata_list:
        print("No metadata found")
        return None

    # Calculate preview canvas size
    num_images = len(metadata_list)
    preview_width = thumb_w * thumbs_row
    preview_height = thumb_h * ((num_images + thumbs_row - 1) // thumbs_row)

    print(f"Preparing a {preview_width}x{preview_height} project preview with {num_images} thumbnails.")

    # Create preview canvas
    preview = Image.new("RGBA", (preview_width, preview_height), (255, 255, 255, 255))

    # Load and paste thumbnails
    images_dir = build_path / "images"
    for idx, item in enumerate(metadata_list):
        edition = item.get("edition", idx + 1)
        image_path = images_dir / f"{edition}.png"

        if not image_path.exists():
            print(f"Warning: Image not found: {image_path}")
            continue

        try:
            img = Image.open(image_path)
            img = img.resize((thumb_w, thumb_h), Image.Resampling.LANCZOS)

            # Calculate position
            col = idx % thumbs_row
            row = idx // thumbs_row
            x = col * thumb_w
            y = row * thumb_h

            preview.paste(img, (x, y))
        except Exception as e:
            print(f"Error processing image {image_path}: {e}")

    # Save preview
    output_path = build_path / img_name
    preview.save(output_path, "PNG")
    print(f"Project preview image located at: {output_path}")

    return output_path


def main() -> int:
    """Main entry point for preview generation"""
    import argparse

    parser = argparse.ArgumentParser(description="Generate preview thumbnail grid")
    parser.add_argument(
        "--build-dir",
        type=Path,
        help="Path to build directory",
    )
    parser.add_argument(
        "--thumb-width",
        type=int,
        help="Width of each thumbnail in pixels",
    )
    parser.add_argument(
        "--thumb-per-row",
        type=int,
        help="Number of thumbnails per row",
    )
    parser.add_argument(
        "--output",
        type=str,
        help="Output filename",
    )

    args = parser.parse_args()

    result = create_preview(
        build_dir=args.build_dir,
        thumb_width=args.thumb_width,
        thumb_per_row=args.thumb_per_row,
        image_name=args.output,
    )

    return 0 if result else 1


if __name__ == "__main__":
    sys.exit(main())
