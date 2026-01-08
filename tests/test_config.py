"""Tests for config module."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent))

from config import (
    Background,
    Config,
    Format,
    GifConfig,
    LayerConfig,
    LayerConfiguration,
    LayerOptions,
    PixelFormat,
    Preview,
    PreviewGif,
    SolanaCreator,
    SolanaMetadata,
    TextConfig,
    default_config,
)
from constants import Network


class TestFormat:
    """Tests for Format dataclass."""

    def test_default_values(self):
        """Test Format default values."""
        fmt = Format()
        assert fmt.width == 1000
        assert fmt.height == 1000
        assert fmt.smoothing is True

    def test_custom_values(self):
        """Test Format with custom values."""
        fmt = Format(width=512, height=512, smoothing=False)
        assert fmt.width == 512
        assert fmt.height == 512
        assert fmt.smoothing is False


class TestLayerOptions:
    """Tests for LayerOptions dataclass."""

    def test_default_values(self):
        """Test LayerOptions default values."""
        opts = LayerOptions()
        assert opts.display_name is None
        assert opts.opacity == 1.0
        assert opts.blend == "source-over"
        assert opts.rotate == 0.0
        assert opts.scale == 1.0
        assert opts.probability is None

    def test_custom_values(self):
        """Test LayerOptions with custom values."""
        opts = LayerOptions(
            display_name="Test Layer",
            opacity=0.5,
            blend="multiply",
            probability=0.8,
        )
        assert opts.display_name == "Test Layer"
        assert opts.opacity == 0.5
        assert opts.blend == "multiply"
        assert opts.probability == 0.8


class TestLayerConfig:
    """Tests for LayerConfig dataclass."""

    def test_basic_creation(self):
        """Test basic LayerConfig creation."""
        config = LayerConfig(name="Background")
        assert config.name == "Background"
        assert isinstance(config.options, LayerOptions)

    def test_with_options(self):
        """Test LayerConfig with custom options."""
        opts = LayerOptions(opacity=0.5)
        config = LayerConfig(name="Test", options=opts)
        assert config.name == "Test"
        assert config.options.opacity == 0.5

    def test_dict_options_conversion(self):
        """Test LayerConfig converts dict options."""
        config = LayerConfig(name="Test", options={"opacity": 0.7, "blend": "screen"})
        assert config.options.opacity == 0.7
        assert config.options.blend == "screen"

    def test_js_style_option_names(self):
        """Test LayerConfig converts JS-style option names."""
        config = LayerConfig(name="Test", options={
            "displayName": "My Display Name",
            "randomOpacity": True,
            "opacityRange": (0.5, 1.0),
        })
        assert config.options.display_name == "My Display Name"
        assert config.options.random_opacity is True
        assert config.options.opacity_range == (0.5, 1.0)


class TestLayerConfiguration:
    """Tests for LayerConfiguration dataclass."""

    def test_basic_creation(self):
        """Test basic LayerConfiguration creation."""
        layers = [LayerConfig(name="Background"), LayerConfig(name="Foreground")]
        config = LayerConfiguration(grow_edition_size_to=10, layers_order=layers)
        assert config.grow_edition_size_to == 10
        assert len(config.layers_order) == 2

    def test_dict_layer_conversion(self):
        """Test LayerConfiguration converts dict layers."""
        config = LayerConfiguration(
            grow_edition_size_to=5,
            layers_order=[
                {"name": "Background", "options": {"opacity": 1.0}},
                {"name": "Foreground", "options": {"opacity": 0.5}},
            ],
        )
        assert len(config.layers_order) == 2
        assert config.layers_order[0].name == "Background"
        assert config.layers_order[1].options.opacity == 0.5


class TestBackground:
    """Tests for Background dataclass."""

    def test_default_values(self):
        """Test Background default values."""
        bg = Background()
        assert bg.generate is True
        assert bg.brightness == "80%"
        assert bg.static is True
        assert bg.default == "#ffffff"


class TestGifConfig:
    """Tests for GifConfig dataclass."""

    def test_default_values(self):
        """Test GifConfig default values."""
        gif = GifConfig()
        assert gif.export is False
        assert gif.repeat == 0
        assert gif.quality == 100
        assert gif.delay == 500


class TestSolanaMetadata:
    """Tests for SolanaMetadata dataclass."""

    def test_default_values(self):
        """Test SolanaMetadata default values."""
        meta = SolanaMetadata()
        assert meta.symbol == "NFT"
        assert meta.seller_fee_basis_points == 1000
        assert meta.external_url == ""

    def test_with_creators(self):
        """Test SolanaMetadata with creators."""
        meta = SolanaMetadata(
            symbol="TEST",
            creators=[SolanaCreator(address="abc123", share=100)],
        )
        assert meta.symbol == "TEST"
        assert len(meta.creators) == 1
        assert meta.creators[0].address == "abc123"

    def test_dict_creators_conversion(self):
        """Test SolanaMetadata converts dict creators."""
        meta = SolanaMetadata(
            creators=[{"address": "def456", "share": 50}],
        )
        assert len(meta.creators) == 1
        assert isinstance(meta.creators[0], SolanaCreator)
        assert meta.creators[0].share == 50


class TestTextConfig:
    """Tests for TextConfig dataclass."""

    def test_default_values(self):
        """Test TextConfig default values."""
        text = TextConfig()
        assert text.only is False
        assert text.color == "#ffffff"
        assert text.size == 20
        assert text.family == "Courier"


class TestPixelFormat:
    """Tests for PixelFormat dataclass."""

    def test_default_ratio(self):
        """Test PixelFormat default ratio."""
        pf = PixelFormat()
        assert pf.ratio == 2 / 128


class TestPreview:
    """Tests for Preview dataclass."""

    def test_default_values(self):
        """Test Preview default values."""
        preview = Preview()
        assert preview.thumb_per_row == 5
        assert preview.thumb_width == 50
        assert preview.image_name == "preview.png"


class TestPreviewGif:
    """Tests for PreviewGif dataclass."""

    def test_default_values(self):
        """Test PreviewGif default values."""
        preview = PreviewGif()
        assert preview.number_of_images == 5
        assert preview.order == "ASC"
        assert preview.image_name == "preview.gif"


class TestConfig:
    """Tests for main Config dataclass."""

    def test_default_values(self):
        """Test Config default values."""
        config = Config()
        assert config.network == Network.SOL
        assert config.name_prefix == "Pareidolia"
        assert config.description == "Faces"
        assert config.scramble_layers is True
        assert config.debug_logs is False

    def test_path_conversion(self):
        """Test Config converts string paths to Path objects."""
        config = Config(
            layers_dir="/tmp/layers",
            build_dir="/tmp/build",
        )
        assert isinstance(config.layers_dir, Path)
        assert isinstance(config.build_dir, Path)

    def test_format_default(self):
        """Test Config has default Format."""
        config = Config()
        assert isinstance(config.format, Format)
        assert config.format.width == 1000

    def test_background_default(self):
        """Test Config has default Background."""
        config = Config()
        assert isinstance(config.background, Background)
        assert config.background.generate is True

    def test_layer_configurations_conversion(self):
        """Test Config converts dict layer configurations."""
        config = Config(
            layer_configurations=[{
                "growEditionSizeTo": 10,
                "layersOrder": [{"name": "Test"}],
            }],
        )
        assert len(config.layer_configurations) == 1
        assert config.layer_configurations[0].grow_edition_size_to == 10


class TestDefaultConfig:
    """Tests for the default_config instance."""

    def test_default_config_exists(self):
        """Test default_config is properly defined."""
        assert default_config is not None
        assert isinstance(default_config, Config)

    def test_default_config_network(self):
        """Test default_config network is SOL."""
        assert default_config.network == Network.SOL

    def test_default_config_has_layers(self):
        """Test default_config has layer configurations."""
        assert len(default_config.layer_configurations) > 0

    def test_default_config_format(self):
        """Test default_config format is 1000x1000."""
        assert default_config.format.width == 1000
        assert default_config.format.height == 1000

    def test_default_config_solana_metadata(self):
        """Test default_config has Solana metadata."""
        assert default_config.solana_metadata.symbol == "FACE"
        assert len(default_config.solana_metadata.creators) > 0

    def test_default_config_scramble_settings(self):
        """Test default_config scramble settings."""
        assert default_config.scramble_layers is True
        assert len(default_config.scramble_layer_names) > 0
