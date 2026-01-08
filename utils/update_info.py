#!/usr/bin/env python3
"""
Metadata update utility for HashLips Art Engine Python.
Updates baseUri, description, and other fields in generated metadata.
"""

import json
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from config import default_config
from constants import Network


def update_metadata_info(
    build_dir: Path | None = None,
    base_uri: str | None = None,
    description: str | None = None,
    name_prefix: str | None = None,
    config=None,
) -> bool:
    """
    Update metadata files with new information.

    Args:
        build_dir: Path to build directory
        base_uri: New base URI for images (ETH only)
        description: New description
        name_prefix: New name prefix
        config: Configuration object

    Returns:
        True if successful, False otherwise
    """
    cfg = config or default_config
    build_path = Path(build_dir) if build_dir else cfg.build_dir

    # Use config values as defaults
    new_base_uri = base_uri or cfg.base_uri
    new_description = description or cfg.description
    new_name_prefix = name_prefix or cfg.name_prefix
    network = cfg.network

    # Read metadata
    metadata_path = build_path / "json" / "_metadata.json"
    if not metadata_path.exists():
        print(f"Metadata file not found: {metadata_path}")
        return False

    with open(metadata_path) as f:
        metadata_list = json.load(f)

    # Update each item
    for item in metadata_list:
        edition = item.get("edition", 0)

        if network == Network.SOL:
            item["name"] = f"{new_name_prefix} #{edition}"
            item["description"] = new_description
            if "creators" in item:
                item["creators"] = [
                    {"address": c.address, "share": c.share}
                    for c in cfg.solana_metadata.creators
                ]
        else:
            item["name"] = f"{new_name_prefix} #{edition}"
            item["description"] = new_description
            item["image"] = f"{new_base_uri}/{edition}.png"

        # Save individual file
        individual_path = build_path / "json" / f"{edition}.json"
        with open(individual_path, "w") as f:
            json.dump(item, f, indent=2)

    # Save combined metadata
    with open(metadata_path, "w") as f:
        json.dump(metadata_list, f, indent=2)

    # Print summary
    if network == Network.SOL:
        print(f"Updated description for images to ===> {new_description}")
        print(f"Updated name prefix for images to ===> {new_name_prefix}")
        print(f"Updated creators for images to ===> {json.dumps([{'address': c.address, 'share': c.share} for c in cfg.solana_metadata.creators])}")
    else:
        print(f"Updated baseUri for images to ===> {new_base_uri}")
        print(f"Updated description for images to ===> {new_description}")
        print(f"Updated name prefix for images to ===> {new_name_prefix}")

    return True


def main() -> int:
    """Main entry point for metadata update"""
    import argparse

    parser = argparse.ArgumentParser(description="Update metadata information")
    parser.add_argument(
        "--build-dir",
        type=Path,
        help="Path to build directory",
    )
    parser.add_argument(
        "--base-uri",
        type=str,
        help="New base URI for images",
    )
    parser.add_argument(
        "--description",
        type=str,
        help="New description",
    )
    parser.add_argument(
        "--name-prefix",
        type=str,
        help="New name prefix",
    )

    args = parser.parse_args()

    result = update_metadata_info(
        build_dir=args.build_dir,
        base_uri=args.base_uri,
        description=args.description,
        name_prefix=args.name_prefix,
    )

    return 0 if result else 1


if __name__ == "__main__":
    sys.exit(main())
