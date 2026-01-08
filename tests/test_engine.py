"""Tests for engine module."""

import json
import sys
from pathlib import Path

import numpy as np
import pytest
from PIL import Image

sys.path.insert(0, str(Path(__file__).parent.parent))

from config import (
    Background,
    Config,
    Format,
    LayerConfig,
    LayerConfiguration,
    LayerOptions,
)
from constants import Network
from engine import ArtEngine, Element, ImageBounds, Layer, LayerOpts, RenderObject


class TestElement:
    """Tests for Element dataclass."""

    def test_element_creation(self):
        """Test Element creation."""
        elem = Element(
            id=0,
            name="test",
            filename="test#10.png",
            path=Path("/tmp/test.png"),
            weight=10,
        )
        assert elem.id == 0
        assert elem.name == "test"
        assert elem.weight == 10


class TestLayer:
    """Tests for Layer dataclass."""

    def test_layer_creation(self):
        """Test Layer creation."""
        layer = Layer(
            id=0,
            name="Background",
            elements=[],
            blend="source-over",
            opacity=1.0,
        )
        assert layer.name == "Background"
        assert layer.opacity == 1.0
        assert layer.selected_element is None


class TestImageBounds:
    """Tests for ImageBounds dataclass."""

    def test_bounds_creation(self):
        """Test ImageBounds creation."""
        bounds = ImageBounds(
            min_x=10, min_y=20,
            max_x=100, max_y=200,
            width=90, height=180,
            center_x=55, center_y=110,
            top=20, bottom=200,
            left=10, right=100,
        )
        assert bounds.width == 90
        assert bounds.height == 180
        assert bounds.center_x == 55


class TestArtEngine:
    """Tests for ArtEngine class."""

    def test_engine_creation_default_config(self):
        """Test ArtEngine creation with default config."""
        engine = ArtEngine()
        assert engine.config is not None
        assert len(engine.metadata_list) == 0
        assert len(engine.dna_list) == 0

    def test_engine_creation_custom_config(self, temp_dir):
        """Test ArtEngine creation with custom config."""
        config = Config(
            layers_dir=temp_dir / "layers",
            build_dir=temp_dir / "build",
            network=Network.ETH,
        )
        engine = ArtEngine(config)
        assert engine.config.network == Network.ETH

    def test_get_rarity_weight_with_weight(self):
        """Test extracting weight from filename."""
        engine = ArtEngine()
        assert engine.get_rarity_weight("element#70.png") == 70
        assert engine.get_rarity_weight("test#100.png") == 100

    def test_get_rarity_weight_without_weight(self):
        """Test default weight when not specified."""
        engine = ArtEngine()
        assert engine.get_rarity_weight("element.png") == 1

    def test_get_rarity_weight_invalid_weight(self):
        """Test fallback when weight is not a number."""
        engine = ArtEngine()
        assert engine.get_rarity_weight("element#abc.png") == 1

    def test_clean_name(self):
        """Test clean_name removes weight and extension."""
        engine = ArtEngine()
        assert engine.clean_name("element#70.png") == "element"
        assert engine.clean_name("test.png") == "test"
        assert engine.clean_name("my_layer#50.png") == "my_layer"

    def test_hsl_to_rgb(self):
        """Test HSL to RGB conversion."""
        engine = ArtEngine()

        # Red (hue=0)
        r, g, b, a = engine.hsl_to_rgb(0, 100, 50)
        assert r == 255
        assert g == 0
        assert b == 0
        assert a == 255

        # Green (hue=120)
        r, g, b, a = engine.hsl_to_rgb(120, 100, 50)
        assert r == 0
        assert g == 255
        assert b == 0

        # Blue (hue=240)
        r, g, b, a = engine.hsl_to_rgb(240, 100, 50)
        assert r == 0
        assert g == 0
        assert b == 255

    def test_hsl_to_rgb_with_alpha(self):
        """Test HSL to RGB with custom alpha."""
        engine = ArtEngine()
        r, g, b, a = engine.hsl_to_rgb(0, 100, 50, 0.5)
        assert a == 128  # 0.5 * 255 rounded

    def test_get_image_bounds(self, sample_pil_image):
        """Test get_image_bounds returns correct bounds."""
        engine = ArtEngine()
        bounds = engine.get_image_bounds(sample_pil_image)
        assert bounds is not None
        assert bounds.width == 100
        assert bounds.height == 100

    def test_get_image_bounds_transparent_image(self):
        """Test get_image_bounds with fully transparent image."""
        engine = ArtEngine()
        img = Image.new("RGBA", (50, 50), (0, 0, 0, 0))
        bounds = engine.get_image_bounds(img)
        # Should return full image bounds when all transparent
        assert bounds is not None
        assert bounds.width == 50

    def test_calculate_coverage_percentage(self, sample_pil_image):
        """Test coverage percentage calculation."""
        engine = ArtEngine()
        # Fully opaque image should have 100% coverage
        coverage = engine.calculate_coverage_percentage(sample_pil_image)
        assert coverage == 1.0

    def test_calculate_coverage_percentage_transparent(self):
        """Test coverage percentage for transparent image."""
        engine = ArtEngine()
        img = Image.new("RGBA", (100, 100), (0, 0, 0, 0))
        coverage = engine.calculate_coverage_percentage(img)
        assert coverage == 0.0

    def test_calculate_coverage_percentage_partial(self):
        """Test coverage percentage for partially transparent image."""
        engine = ArtEngine()
        img = Image.new("RGBA", (100, 100), (0, 0, 0, 0))
        # Fill half the image
        for x in range(50):
            for y in range(100):
                img.putpixel((x, y), (255, 0, 0, 255))
        coverage = engine.calculate_coverage_percentage(img)
        assert 0.49 < coverage < 0.51

    def test_is_dna_unique_empty(self):
        """Test DNA uniqueness with empty list."""
        engine = ArtEngine()
        assert engine.is_dna_unique("test-dna-123") is True

    def test_is_dna_unique_duplicate(self):
        """Test DNA uniqueness with duplicate."""
        engine = ArtEngine()
        engine.dna_list.add("test-dna-123")
        assert engine.is_dna_unique("test-dna-123") is False

    def test_filter_dna_options(self):
        """Test filtering DNA options."""
        engine = ArtEngine()
        dna = "0:bg.png?bypassDNA=true-1:layer.png"
        filtered = engine.filter_dna_options(dna)
        # bypassDNA items should be removed
        assert "bypassDNA" not in filtered

    def test_weighted_random_select_single_item(self):
        """Test weighted selection with single item."""
        engine = ArtEngine()
        items = [{"name": "only", "weight": 10}]
        result = engine.weighted_random_select(items, lambda x: x["weight"])
        assert result["name"] == "only"

    def test_weighted_random_select_empty(self):
        """Test weighted selection with empty list."""
        engine = ArtEngine()
        result = engine.weighted_random_select([], lambda x: x)
        assert result is None

    def test_build_setup(self, temp_dir):
        """Test build_setup creates directories."""
        config = Config(
            build_dir=temp_dir / "build",
            layers_dir=temp_dir / "layers",
        )
        engine = ArtEngine(config)
        engine.build_setup()

        assert (temp_dir / "build").exists()
        assert (temp_dir / "build" / "images").exists()
        assert (temp_dir / "build" / "json").exists()

    def test_build_setup_cleans_existing(self, temp_dir):
        """Test build_setup cleans existing directory."""
        build_dir = temp_dir / "build"
        build_dir.mkdir()
        (build_dir / "old_file.txt").write_text("old content")

        config = Config(
            build_dir=build_dir,
            layers_dir=temp_dir / "layers",
        )
        engine = ArtEngine(config)
        engine.build_setup()

        assert not (build_dir / "old_file.txt").exists()

    def test_get_elements(self, sample_layers_dir):
        """Test get_elements reads layer folder."""
        config = Config(layers_dir=sample_layers_dir)
        engine = ArtEngine(config)

        elements = engine.get_elements(sample_layers_dir / "Background")
        assert len(elements) == 3
        assert all(isinstance(e, Element) for e in elements)
        assert all(e.weight == 10 for e in elements)

    def test_get_elements_empty_dir(self, temp_dir):
        """Test get_elements with empty directory."""
        empty_dir = temp_dir / "empty"
        empty_dir.mkdir()

        engine = ArtEngine()
        elements = engine.get_elements(empty_dir)
        assert len(elements) == 0

    def test_get_elements_nonexistent_dir(self, temp_dir):
        """Test get_elements with nonexistent directory."""
        engine = ArtEngine()
        elements = engine.get_elements(temp_dir / "nonexistent")
        assert len(elements) == 0

    def test_layers_setup(self, sample_layers_dir):
        """Test layers_setup initializes layers."""
        config = Config(layers_dir=sample_layers_dir)
        engine = ArtEngine(config)

        layers_order = [
            LayerConfig(name="Background"),
            LayerConfig(name="Simple"),
        ]
        layers = engine.layers_setup(layers_order)

        assert len(layers) == 2
        assert layers[0].name == "Background"
        assert len(layers[0].elements) == 3

    def test_gen_color(self):
        """Test gen_color generates valid RGBA tuple."""
        engine = ArtEngine()
        color = engine.gen_color()
        assert len(color) == 4
        assert all(0 <= c <= 255 for c in color)

    def test_draw_background_static(self, sample_pil_image):
        """Test draw_background with static color."""
        config = Config(
            background=Background(static=True, default="#ff0000"),
            format=Format(width=100, height=100),
        )
        engine = ArtEngine(config)
        canvas = Image.new("RGBA", (100, 100), (0, 0, 0, 0))
        engine.draw_background(canvas)

        # Check that canvas is now red
        pixel = canvas.getpixel((50, 50))
        assert pixel[0] == 255  # Red
        assert pixel[1] == 0    # Green
        assert pixel[2] == 0    # Blue

    def test_add_metadata_eth(self, temp_dir):
        """Test add_metadata for Ethereum network."""
        config = Config(
            network=Network.ETH,
            name_prefix="Test",
            description="Test Description",
            build_dir=temp_dir / "build",
        )
        engine = ArtEngine(config)
        engine.attributes_list = [{"trait_type": "Color", "value": "Red"}]

        engine.add_metadata("test-dna", 1)

        assert len(engine.metadata_list) == 1
        metadata = engine.metadata_list[0]
        assert metadata["name"] == "Test #1"
        assert metadata["description"] == "Test Description"
        assert metadata["edition"] == 1
        assert len(metadata["attributes"]) == 1

    def test_add_metadata_sol(self, temp_dir):
        """Test add_metadata for Solana network."""
        config = Config(
            network=Network.SOL,
            name_prefix="Test",
            build_dir=temp_dir / "build",
        )
        engine = ArtEngine(config)
        engine.attributes_list = []

        engine.add_metadata("test-dna", 0)

        assert len(engine.metadata_list) == 1
        metadata = engine.metadata_list[0]
        assert "symbol" in metadata
        assert "properties" in metadata
        assert "creators" in metadata["properties"]

    def test_save_image(self, temp_dir):
        """Test save_image writes PNG file."""
        build_dir = temp_dir / "build"
        build_dir.mkdir()
        (build_dir / "images").mkdir()

        config = Config(build_dir=build_dir)
        engine = ArtEngine(config)

        canvas = Image.new("RGBA", (100, 100), (255, 0, 0, 255))
        engine.save_image(canvas, 1)

        assert (build_dir / "images" / "1.png").exists()

    def test_save_metadata_single(self, temp_dir):
        """Test save_metadata_single writes JSON file."""
        build_dir = temp_dir / "build"
        build_dir.mkdir()
        (build_dir / "json").mkdir()

        config = Config(build_dir=build_dir, network=Network.ETH)
        engine = ArtEngine(config)
        engine.metadata_list = [{"edition": 1, "name": "Test #1"}]

        engine.save_metadata_single(1)

        json_path = build_dir / "json" / "1.json"
        assert json_path.exists()
        with open(json_path) as f:
            data = json.load(f)
        assert data["edition"] == 1

    def test_write_metadata(self, temp_dir):
        """Test write_metadata writes _metadata.json."""
        build_dir = temp_dir / "build"
        build_dir.mkdir()
        (build_dir / "json").mkdir()

        config = Config(build_dir=build_dir)
        engine = ArtEngine(config)
        engine.metadata_list = [
            {"edition": 1, "name": "Test #1"},
            {"edition": 2, "name": "Test #2"},
        ]

        engine.write_metadata()

        json_path = build_dir / "json" / "_metadata.json"
        assert json_path.exists()
        with open(json_path) as f:
            data = json.load(f)
        assert len(data) == 2

    def test_get_layer_opts(self):
        """Test get_layer_opts returns LayerOpts."""
        config = Config(format=Format(width=500, height=500))
        engine = ArtEngine(config)

        layer = Layer(
            id=0,
            name="Test",
            elements=[],
            options=LayerOptions(opacity=0.8, blend="multiply"),
        )

        opts = engine.get_layer_opts(layer)
        assert isinstance(opts, LayerOpts)
        assert opts.opacity == 0.8
        assert opts.blend == "multiply"

    def test_apply_xor_post_process(self):
        """Test XOR post-processing effect."""
        config = Config(
            apply_xor_post_process=True,
            xor_post_process_offset=5,
            xor_post_process_opacity=0.5,
        )
        engine = ArtEngine(config)

        canvas = Image.new("RGBA", (100, 100), (128, 128, 128, 255))
        result = engine.apply_xor_post_process(canvas)

        assert result.size == canvas.size
        assert result.mode == "RGBA"


class TestArtEngineIntegration:
    """Integration tests for ArtEngine."""

    def test_create_dna(self, sample_layers_dir):
        """Test DNA creation."""
        config = Config(
            layers_dir=sample_layers_dir,
            layer_configurations=[
                LayerConfiguration(
                    grow_edition_size_to=1,
                    layers_order=[
                        LayerConfig(name="Background"),
                        LayerConfig(name="Simple"),
                    ],
                ),
            ],
        )
        engine = ArtEngine(config)
        layers = engine.layers_setup(config.layer_configurations[0].layers_order)

        dna = engine.create_dna(layers)
        assert dna is not None
        assert len(dna) > 0
        assert "-" in dna or ":" in dna

    def test_construct_layer_to_dna(self, sample_layers_dir):
        """Test constructing layers from DNA."""
        config = Config(layers_dir=sample_layers_dir)
        engine = ArtEngine(config)

        layers_order = [LayerConfig(name="Background")]
        layers = engine.layers_setup(layers_order)

        dna = engine.create_dna(layers)
        result_layers = engine.construct_layer_to_dna(dna, layers)

        assert len(result_layers) == len(layers)
        # At least one layer should have a selected element
        has_selection = any(l.selected_element is not None for l in result_layers)
        assert has_selection

    def test_full_generation_minimal(self, sample_layers_dir, temp_dir):
        """Test minimal full generation workflow."""
        build_dir = temp_dir / "build"

        # Note: For SOL network, editions go from 0 to grow_edition_size_to inclusive
        # So grow_edition_size_to=1 generates editions 0 and 1 (2 total)
        config = Config(
            layers_dir=sample_layers_dir,
            build_dir=build_dir,
            network=Network.SOL,
            format=Format(width=100, height=100),
            background=Background(static=True, default="#ffffff"),
            scramble_layers=False,
            layer_configurations=[
                LayerConfiguration(
                    grow_edition_size_to=1,
                    scramble_layers=False,
                    layers_order=[
                        LayerConfig(name="Background"),
                    ],
                ),
            ],
        )

        engine = ArtEngine(config)
        engine.build_setup()
        engine.start_creating()

        # Check outputs were created (SOL: editions 0 and 1)
        assert (build_dir / "images" / "0.png").exists()
        assert (build_dir / "json" / "0.json").exists()
        assert (build_dir / "json" / "_metadata.json").exists()

        # Check metadata - SOL generates from 0 to grow_edition_size_to inclusive
        with open(build_dir / "json" / "_metadata.json") as f:
            metadata = json.load(f)
        assert len(metadata) >= 1  # At least one edition created

    def test_generation_multiple_editions(self, sample_layers_dir, temp_dir):
        """Test generation of multiple editions."""
        build_dir = temp_dir / "build"

        # Note: For SOL network, editions go from 0 to grow_edition_size_to inclusive
        # So grow_edition_size_to=2 generates editions 0, 1, 2 (3 total)
        config = Config(
            layers_dir=sample_layers_dir,
            build_dir=build_dir,
            network=Network.SOL,
            format=Format(width=100, height=100),
            background=Background(static=True, default="#ffffff"),
            scramble_layers=False,
            layer_configurations=[
                LayerConfiguration(
                    grow_edition_size_to=2,
                    scramble_layers=False,
                    layers_order=[
                        LayerConfig(name="Background"),
                        LayerConfig(name="Simple"),
                    ],
                ),
            ],
        )

        engine = ArtEngine(config)
        engine.build_setup()
        engine.start_creating()

        # Check at least 3 editions were created (0, 1, 2)
        for i in range(3):
            assert (build_dir / "images" / f"{i}.png").exists()
            assert (build_dir / "json" / f"{i}.json").exists()

        with open(build_dir / "json" / "_metadata.json") as f:
            metadata = json.load(f)
        assert len(metadata) >= 3

        # Check DNA list is populated
        assert len(engine.dna_list) >= 3
