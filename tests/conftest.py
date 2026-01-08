"""Pytest fixtures for HashLips Art Engine tests."""

import sys
import tempfile
from pathlib import Path

import numpy as np
import pytest
from PIL import Image

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))


@pytest.fixture
def temp_dir():
    """Create a temporary directory for test outputs."""
    with tempfile.TemporaryDirectory() as tmpdir:
        yield Path(tmpdir)


@pytest.fixture
def sample_rgba_image():
    """Create a sample RGBA numpy array."""
    # 10x10 red image with full opacity
    arr = np.zeros((10, 10, 4), dtype=np.uint8)
    arr[:, :, 0] = 255  # Red channel
    arr[:, :, 3] = 255  # Alpha channel
    return arr


@pytest.fixture
def sample_rgba_image_blue():
    """Create a sample blue RGBA numpy array."""
    arr = np.zeros((10, 10, 4), dtype=np.uint8)
    arr[:, :, 2] = 255  # Blue channel
    arr[:, :, 3] = 255  # Alpha channel
    return arr


@pytest.fixture
def sample_pil_image():
    """Create a sample PIL RGBA image."""
    img = Image.new("RGBA", (100, 100), (255, 0, 0, 255))
    return img


@pytest.fixture
def sample_layers_dir(temp_dir):
    """Create a temporary layers directory structure with test images."""
    layers_dir = temp_dir / "layers"
    layers_dir.mkdir()

    # Create Background layer with some elements
    bg_dir = layers_dir / "Background"
    bg_dir.mkdir()

    # Create test background images
    for i, color in enumerate([(255, 0, 0), (0, 255, 0), (0, 0, 255)]):
        img = Image.new("RGBA", (100, 100), (*color, 255))
        img.save(bg_dir / f"bg{i}#10.png")

    # Create a simple layer
    simple_dir = layers_dir / "Simple"
    simple_dir.mkdir()
    for i in range(3):
        img = Image.new("RGBA", (100, 100), (128, 128, 128, 200))
        img.save(simple_dir / f"simple{i}#5.png")

    return layers_dir


@pytest.fixture
def sample_build_dir(temp_dir):
    """Create a temporary build directory."""
    build_dir = temp_dir / "build"
    build_dir.mkdir()
    (build_dir / "images").mkdir()
    (build_dir / "json").mkdir()
    return build_dir
