#!/usr/bin/env python3
"""
HashLips Art Engine - Python Edition
Main entry point for generating NFT art collections.

Usage:
    python main.py                  # Run with default config
    python main.py --editions 100   # Override edition count
    python main.py --debug          # Enable debug logging
"""

import argparse
import sys
from pathlib import Path

from config import Config, default_config
from engine import ArtEngine


def main() -> int:
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description="HashLips Art Engine - Generate unique NFT art collections",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )

    parser.add_argument(
        "--editions",
        type=int,
        help="Number of editions to generate (overrides config)",
    )
    parser.add_argument(
        "--layers-dir",
        type=Path,
        help="Path to layers directory",
    )
    parser.add_argument(
        "--build-dir",
        type=Path,
        help="Path to output build directory",
    )
    parser.add_argument(
        "--debug",
        action="store_true",
        help="Enable debug logging",
    )
    parser.add_argument(
        "--no-scramble",
        action="store_true",
        help="Disable layer scrambling",
    )

    args = parser.parse_args()

    # Start with default config
    config = default_config

    # Apply command line overrides
    if args.layers_dir:
        config.layers_dir = args.layers_dir
    if args.build_dir:
        config.build_dir = args.build_dir
    if args.debug:
        config.debug_logs = True
    if args.no_scramble:
        config.scramble_layers = False

    if args.editions:
        # Update all layer configurations to use the specified edition count
        for layer_config in config.layer_configurations:
            layer_config.grow_edition_size_to = args.editions

    # Create and run engine
    engine = ArtEngine(config)

    print("=" * 50)
    print("HashLips Art Engine - Python Edition")
    print("=" * 50)
    print(f"Layers directory: {config.layers_dir}")
    print(f"Build directory: {config.build_dir}")
    print(f"Output format: {config.format.width}x{config.format.height}")
    print(f"Network: {config.network.value}")
    print("=" * 50)

    # Setup build directory
    print("\nSetting up build directory...")
    engine.build_setup()

    # Start generation
    print("\nStarting art generation...")
    engine.start_creating()

    print("\n" + "=" * 50)
    print("Generation complete!")
    print(f"Output: {config.build_dir}")
    print("=" * 50)

    return 0


if __name__ == "__main__":
    sys.exit(main())
