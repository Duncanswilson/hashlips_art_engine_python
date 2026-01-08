# HashLips Art Engine - Python Edition

A Python port of the popular [HashLips Art Engine](https://github.com/HashLips/hashlips_art_engine) for generating unique NFT art collections by layering and combining PNG images.

## Example Output

<p align="center">
  <img src="examples/0.png" width="250" alt="Example 1">
  <img src="examples/1.png" width="250" alt="Example 2">
  <img src="examples/2.png" width="250" alt="Example 3">
</p>

*Bored Ape style demo collection generated with this engine*

## Features

- Generate unique digital art by compositing multiple layer images
- Deterministic DNA strings to track trait combinations
- Export images (PNG) and metadata (JSON) in Solana or Ethereum NFT formats
- 24 canvas blend modes (multiply, screen, overlay, difference, etc.)
- Advanced layer options: opacity, rotation, scaling, position jitter
- Weighted rarity system via filename conventions
- Layer scrambling based on coverage percentage
- Probability-based layer appearance
- Mutually exclusive traits
- GIF export support

## Requirements

- Python 3.10+
- [UV](https://docs.astral.sh/uv/) (recommended) or pip

## Installation

### Using UV (Recommended)

```bash
# Clone the repository
git clone <repository-url>
cd hashlips_art_engine_python

# Install dependencies
uv sync

# Install with dev dependencies (for testing)
uv sync --all-extras
```

### Using pip

```bash
# Clone the repository
git clone <repository-url>
cd hashlips_art_engine_python

# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Install dev dependencies (optional)
pip install pytest pytest-cov
```

## Usage

### Basic Usage

```bash
# Generate art with default configuration (3 editions)
uv run python main.py

# Or without UV
python main.py
```

### Command Line Options

```bash
# Specify number of editions
uv run python main.py --editions 100

# Custom layers directory
uv run python main.py --layers-dir /path/to/layers

# Custom output directory
uv run python main.py --build-dir /path/to/output

# Enable debug logging
uv run python main.py --debug

# Disable layer scrambling
uv run python main.py --no-scramble
```

### Output

Generated files are saved to the `build/` directory:

```
build/
├── images/          # Generated PNG images
│   ├── 0.png
│   ├── 1.png
│   └── ...
├── json/            # Metadata files
│   ├── 0.json
│   ├── 1.json
│   ├── ...
│   └── _metadata.json  # Combined metadata for all editions
└── gifs/            # (Optional) Animated GIFs
```

## Layer Structure

Organize your layer assets in the `layers/` directory:

```
layers/
├── Background/
│   ├── blue#50.png      # 50 weight (more common)
│   ├── red#30.png       # 30 weight
│   └── gold#5.png       # 5 weight (rare)
├── Body/
│   ├── body1#10.png
│   └── body2#10.png
├── Eyes/
│   ├── normal#40.png
│   └── laser#5.png
└── ...
```

### Rarity Weights

Append `#<weight>` to filenames to control rarity:
- Higher weight = more common
- `element#100.png` appears ~10x more often than `element#10.png`
- Files without weights default to weight of 1

## Configuration

Edit `config.py` to customize generation settings:

```python
from config import Config, LayerConfiguration, LayerConfig, LayerOptions

config = Config(
    network=Network.SOL,           # SOL or ETH
    name_prefix="My Collection",
    description="Unique NFT Art",
    format=Format(width=1000, height=1000),
    layer_configurations=[
        LayerConfiguration(
            grow_edition_size_to=100,
            layers_order=[
                LayerConfig(name="Background"),
                LayerConfig(name="Body"),
                LayerConfig(name="Eyes", options=LayerOptions(
                    opacity=0.9,
                    blend="multiply",
                )),
                LayerConfig(name="Accessories", options=LayerOptions(
                    probability=0.5,  # 50% chance to appear
                )),
            ],
        ),
    ],
)
```

### Layer Options

| Option | Type | Description |
|--------|------|-------------|
| `display_name` | str | Custom name for metadata |
| `opacity` | float | Layer opacity (0.0 - 1.0) |
| `blend` | str | Blend mode (source-over, multiply, screen, etc.) |
| `probability` | float | Chance of layer appearing (0.0 - 1.0) |
| `mutually_exclusive_with` | str | Layer name that can't appear together |
| `random_rotate` | bool | Enable random rotation |
| `rotate_range` | float | Max rotation in radians |
| `random_scale` | bool | Enable random scaling |
| `scale_range` | tuple | Min/max scale factors |

### Blend Modes

Supported blend modes:
- `source-over` (default)
- `multiply`, `screen`, `overlay`
- `darken`, `lighten`
- `color-dodge`, `color-burn`
- `hard-light`, `soft-light`
- `difference`, `exclusion`
- `hue`, `saturation`, `color`, `luminosity`
- `lighter`, `xor`

## Utilities

Additional utility scripts in `utils/`:

```bash
# Generate preview grid
uv run python utils/preview.py

# Generate animated preview GIF
uv run python utils/preview_gif.py

# Analyze trait rarity statistics
uv run python utils/rarity.py

# Pixelate generated images
uv run python utils/pixelate.py

# Update metadata fields
uv run python utils/update_info.py
```

## Testing

Run the test suite:

```bash
# Run all tests
uv run pytest

# Run with verbose output
uv run pytest -v

# Run with coverage report
uv run pytest --cov

# Run specific test file
uv run pytest tests/test_engine.py
```

## Project Structure

```
hashlips_art_engine_python/
├── main.py              # CLI entry point
├── engine.py            # Core generation engine
├── config.py            # Configuration dataclasses
├── constants.py         # Enums and constants
├── blend_modes.py       # NumPy blend mode implementations
├── giffer.py            # GIF export functionality
├── utils/               # Utility scripts
├── layers/              # Layer assets (PNG images)
├── build/               # Generated output
├── tests/               # Test suite
├── pyproject.toml       # Project configuration
└── requirements.txt     # Legacy dependency file
```

## License

This project is a Python port of the original [HashLips Art Engine](https://github.com/HashLips/hashlips_art_engine).

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Run tests: `uv run pytest`
5. Submit a pull request
