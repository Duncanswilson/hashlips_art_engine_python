#!/usr/bin/env python3
"""
Rarity analysis utility for HashLips Art Engine Python.
Analyzes _metadata.json and reports trait occurrence statistics.
"""

import json
import sys
from pathlib import Path
from typing import Any

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from config import default_config
from engine import ArtEngine


def analyze_rarity(
    build_dir: Path | None = None,
    layers_dir: Path | None = None,
    config: Any | None = None,
) -> dict[str, list[dict[str, Any]]]:
    """
    Analyze trait rarity from generated metadata.

    Args:
        build_dir: Path to build directory (default: config.build_dir)
        layers_dir: Path to layers directory (default: config.layers_dir)
        config: Configuration object (default: default_config)

    Returns:
        Dictionary mapping trait types to lists of trait data
    """
    cfg = config or default_config
    build_path = Path(build_dir) if build_dir else cfg.build_dir
    layers_path = Path(layers_dir) if layers_dir else cfg.layers_dir

    # Read metadata
    metadata_path = build_path / "json" / "_metadata.json"
    if not metadata_path.exists():
        print(f"Metadata file not found: {metadata_path}")
        return {}

    with open(metadata_path) as f:
        metadata_list = json.load(f)

    edition_size = len(metadata_list)

    # Initialize rarity data from layer configurations
    rarity_data: dict[str, list[dict[str, Any]]] = {}
    engine = ArtEngine(cfg)

    for layer_config in cfg.layer_configurations:
        for layer_cfg in layer_config.layers_order:
            layer_path = layers_path / layer_cfg.name
            elements = engine.get_elements(layer_path)

            layer_name = layer_cfg.options.display_name or layer_cfg.name

            if layer_name not in rarity_data:
                rarity_data[layer_name] = []
                for element in elements:
                    rarity_data[layer_name].append({
                        "trait": element.name,
                        "weight": element.weight,
                        "occurrence": 0,
                    })

    # Count occurrences from metadata
    for item in metadata_list:
        attributes = item.get("attributes", [])
        for attr in attributes:
            trait_type = attr.get("trait_type", "")
            value = attr.get("value", "")

            if trait_type in rarity_data:
                for trait_data in rarity_data[trait_type]:
                    if trait_data["trait"] == value:
                        trait_data["occurrence"] += 1

    # Convert occurrences to formatted strings
    result: dict[str, list[dict[str, Any]]] = {}
    for layer_name, traits in rarity_data.items():
        result[layer_name] = []
        for trait in traits:
            occurrence = trait["occurrence"]
            chance = (occurrence / edition_size * 100) if edition_size > 0 else 0
            result[layer_name].append({
                "trait": trait["trait"],
                "weight": trait["weight"],
                "occurrence": f"{occurrence} in {edition_size} editions ({chance:.2f}%)",
                "count": occurrence,
                "percentage": chance,
            })

    return result


def print_rarity_report(rarity_data: dict[str, list[dict[str, Any]]]) -> None:
    """Print formatted rarity report to console"""
    for layer_name, traits in rarity_data.items():
        print(f"\nTrait type: {layer_name}")
        print("-" * 40)
        for trait in traits:
            print(f"  {trait['trait']}")
            print(f"    Weight: {trait['weight']}")
            print(f"    Occurrence: {trait['occurrence']}")
        print()


def main() -> int:
    """Main entry point for rarity analysis"""
    import argparse

    parser = argparse.ArgumentParser(description="Analyze trait rarity in generated collection")
    parser.add_argument(
        "--build-dir",
        type=Path,
        help="Path to build directory",
    )
    parser.add_argument(
        "--layers-dir",
        type=Path,
        help="Path to layers directory",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Output as JSON instead of formatted text",
    )

    args = parser.parse_args()

    rarity_data = analyze_rarity(
        build_dir=args.build_dir,
        layers_dir=args.layers_dir,
    )

    if args.json:
        print(json.dumps(rarity_data, indent=2))
    else:
        print_rarity_report(rarity_data)

    return 0


if __name__ == "__main__":
    sys.exit(main())
