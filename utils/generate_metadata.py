#!/usr/bin/env python3
"""
Metadata generation utility for HashLips Art Engine Python.
Generates metadata from existing images based on color analysis.
"""

import json
import random
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from config import default_config


def is_neighbor_color(
    color1: dict[str, int],
    color2: dict[str, int],
    tolerance: int,
) -> bool:
    """Check if two colors are within tolerance of each other"""
    return (
        abs(color1["r"] - color2["r"]) <= tolerance
        and abs(color1["g"] - color2["g"]) <= tolerance
        and abs(color1["b"] - color2["b"]) <= tolerance
    )


def analyze_image_colors(image: Image.Image) -> dict[str, int]:
    """Calculate average RGB color of an image"""
    if image.mode != "RGB":
        if image.mode == "RGBA":
            # Convert RGBA to RGB with white background
            background = Image.new("RGB", image.size, (255, 255, 255))
            background.paste(image, mask=image.split()[3])
            image = background
        else:
            image = image.convert("RGB")

    arr = np.array(image)

    # Sample every 10th pixel for efficiency
    sampled = arr[::10, ::10]
    avg_r = int(np.mean(sampled[:, :, 0]))
    avg_g = int(np.mean(sampled[:, :, 1]))
    avg_b = int(np.mean(sampled[:, :, 2]))

    return {"r": avg_r, "g": avg_g, "b": avg_b}


def add_rarity_attributes(image: Image.Image) -> list[dict[str, str]]:
    """Generate rarity attributes based on image color analysis"""
    avg_color = analyze_image_colors(image)
    tolerance = 15

    # Define rare colors
    rare_color_base = "NOT a Hot Dog"
    rare_colors = [
        {"name": "Hot Dog", "rgb": {"r": 192, "g": 158, "b": 131}},
        {"name": "Hot Dog", "rgb": {"r": 128, "g": 134, "b": 90}},
        {"name": "Hot Dog", "rgb": {"r": 113, "g": 65, "b": 179}},
        {"name": "Hot Dog", "rgb": {"r": 162, "g": 108, "b": 67}},
    ]

    rarity = rare_color_base
    for color in rare_colors:
        if is_neighbor_color(avg_color, color["rgb"], tolerance):
            rarity = color["name"]
            break

    return [
        {
            "trait_type": "average color",
            "value": f"rgb({avg_color['r']},{avg_color['g']},{avg_color['b']})",
        },
        {
            "trait_type": "What is this?",
            "value": rarity,
        },
        {
            "trait_type": "date",
            "value": str(random.randint(1500, 1900)),
        },
    ]


def generate_metadata_from_images(
    build_dir: Path | None = None,
    config=None,
) -> list[dict]:
    """
    Generate metadata from existing images.

    Args:
        build_dir: Path to build directory
        config: Configuration object

    Returns:
        List of generated metadata dictionaries
    """
    cfg = config or default_config
    build_path = Path(build_dir) if build_dir else cfg.build_dir

    # Setup directories
    input_dir = build_path / "images"
    output_dir = build_path / "json"

    if not input_dir.exists():
        print(f"Input directory not found: {input_dir}")
        return []

    # Clean and create output directory
    if output_dir.exists():
        shutil.rmtree(output_dir)
    output_dir.mkdir(parents=True)

    # Get all images
    image_files = sorted(
        list(input_dir.glob("*.png")) + list(input_dir.glob("*.jpg")),
        key=lambda x: int(x.stem) if x.stem.isdigit() else 0,
    )

    if not image_files:
        print("No images found to process")
        return []

    metadata_list = []

    for image_path in image_files:
        try:
            img = Image.open(image_path)
            short_name = image_path.stem

            # Generate attributes
            attributes = add_rarity_attributes(img)

            # Build metadata
            metadata = {
                "name": f"{cfg.name_prefix} #{short_name}",
                "description": cfg.description,
                "image": f"{cfg.base_uri}/{short_name}.png",
                "edition": int(short_name) if short_name.isdigit() else 0,
                "attributes": attributes,
                "compiler": "HashLips Art Engine (Python)",
            }

            # Save individual file
            individual_path = output_dir / f"{short_name}.json"
            with open(individual_path, "w") as f:
                json.dump(metadata, f, indent=2)

            metadata_list.append(metadata)
            print(f"Created metadata for image: {image_path.name}")

        except Exception as e:
            print(f"Error processing {image_path}: {e}")

    # Save combined metadata
    combined_path = output_dir / "_metadata.json"
    with open(combined_path, "w") as f:
        json.dump(metadata_list, f, indent=2)

    print(f"\nGenerated metadata for {len(metadata_list)} images")
    return metadata_list


def main() -> int:
    """Main entry point for metadata generation"""
    import argparse

    parser = argparse.ArgumentParser(description="Generate metadata from existing images")
    parser.add_argument(
        "--build-dir",
        type=Path,
        help="Path to build directory",
    )

    args = parser.parse_args()

    result = generate_metadata_from_images(build_dir=args.build_dir)

    return 0 if result else 1


if __name__ == "__main__":
    sys.exit(main())
