"""
Configuration for HashLips Art Engine Python
Contains all dataclasses and settings for the art generation engine.
"""

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from constants import Network


@dataclass
class Format:
    """Output format configuration"""
    width: int = 1000
    height: int = 1000
    smoothing: bool = True


@dataclass
class LayerOptions:
    """Advanced options for layer rendering"""
    # Display name (different from folder name)
    display_name: str | None = None

    # Positioning
    x: int | None = None
    y: int | None = None
    width: int | None = None
    height: int | None = None

    # Dynamic positioning
    use_actual_dimensions: bool = False
    maintain_aspect_ratio: bool = False
    max_width: int | None = None
    max_height: int | None = None

    # Anchor-based positioning
    anchor_to: str | None = None
    anchor_point: str = "center"
    align: str = "center"
    offset_x: int = 0
    offset_y: int = 0
    use_bounds: bool = True
    constrain_to_bounds: str | None = None

    # Effects
    opacity: float = 1.0
    blend: str = "source-over"
    random_opacity: bool = False
    opacity_range: tuple[float, float] | None = None
    random_blend: bool = False

    # Rotation
    rotate: float = 0.0
    random_rotate: bool = False
    rotate_range: float = 0.08

    # Scale
    scale: float = 1.0
    random_scale: bool = False
    scale_range: tuple[float, float] | None = None

    # Position jitter
    jitter: int = 0
    random_position: bool = False
    position_jitter: int = 0
    baseline_jitter: int = 0

    # Visual effects
    rainbow_tint: bool = False
    tint_intensity: tuple[float, float] | None = None
    random_glow: bool = False
    glow_radius: tuple[float, float] | None = None
    random_shadow: bool = False
    shadow_blur: tuple[float, float] | None = None

    # Conditional appearance
    probability: float | None = None
    mutually_exclusive_with: str | None = None
    bypass_dna: bool = False

    # Alpha threshold for bounding box detection
    alpha_threshold: int = 1

    # Filename-based size multipliers
    filename_size_multipliers: dict[str, float] = field(default_factory=dict)

    # Original folder name (for duplicate filtering)
    original_folder_name: str | None = None


@dataclass
class LayerConfig:
    """Configuration for a single layer"""
    name: str
    options: LayerOptions = field(default_factory=LayerOptions)

    def __post_init__(self) -> None:
        if isinstance(self.options, dict):
            self.options = LayerOptions(**self._convert_options(self.options))

    @staticmethod
    def _convert_options(opts: dict[str, Any]) -> dict[str, Any]:
        """Convert JS-style option names to Python-style"""
        mapping = {
            "displayName": "display_name",
            "useActualDimensions": "use_actual_dimensions",
            "maintainAspectRatio": "maintain_aspect_ratio",
            "maxWidth": "max_width",
            "maxHeight": "max_height",
            "anchorTo": "anchor_to",
            "anchorPoint": "anchor_point",
            "offsetX": "offset_x",
            "offsetY": "offset_y",
            "useBounds": "use_bounds",
            "constrainToBounds": "constrain_to_bounds",
            "randomOpacity": "random_opacity",
            "opacityRange": "opacity_range",
            "randomBlend": "random_blend",
            "randomRotate": "random_rotate",
            "rotateRange": "rotate_range",
            "randomScale": "random_scale",
            "scaleRange": "scale_range",
            "randomPosition": "random_position",
            "positionJitter": "position_jitter",
            "baselineJitter": "baseline_jitter",
            "rainbowTint": "rainbow_tint",
            "tintIntensity": "tint_intensity",
            "randomGlow": "random_glow",
            "glowRadius": "glow_radius",
            "randomShadow": "random_shadow",
            "shadowBlur": "shadow_blur",
            "mutuallyExclusiveWith": "mutually_exclusive_with",
            "bypassDNA": "bypass_dna",
            "alphaThreshold": "alpha_threshold",
            "filenameSizeMultipliers": "filename_size_multipliers",
            "originalFolderName": "original_folder_name",
        }
        return {mapping.get(k, k): v for k, v in opts.items()}


@dataclass
class LayerConfiguration:
    """Configuration for a layer generation pass"""
    grow_edition_size_to: int
    layers_order: list[LayerConfig]
    scramble_layers: bool | None = None
    scramble_layer_names: list[str] | None = None
    respect_anchor_dependencies: bool | None = None

    def __post_init__(self) -> None:
        # Convert dict layer configs to LayerConfig objects
        converted = []
        for layer in self.layers_order:
            if isinstance(layer, dict):
                name = layer.get("name", "")
                options = layer.get("options", {})
                converted.append(LayerConfig(name=name, options=options))
            elif isinstance(layer, LayerConfig):
                converted.append(layer)
            else:
                converted.append(layer)
        self.layers_order = converted


@dataclass
class Background:
    """Background generation settings"""
    generate: bool = True
    brightness: str = "80%"
    static: bool = True
    default: str = "#ffffff"


@dataclass
class GifConfig:
    """GIF export configuration"""
    export: bool = False
    repeat: int = 0
    quality: int = 100
    delay: int = 500


@dataclass
class SolanaCreator:
    """Solana creator configuration"""
    address: str
    share: int


@dataclass
class SolanaMetadata:
    """Solana-specific metadata configuration"""
    symbol: str = "NFT"
    seller_fee_basis_points: int = 1000
    external_url: str = ""
    creators: list[SolanaCreator] = field(default_factory=list)

    def __post_init__(self) -> None:
        # Convert dict creators to SolanaCreator objects
        converted = []
        for creator in self.creators:
            if isinstance(creator, dict):
                converted.append(SolanaCreator(**creator))
            else:
                converted.append(creator)
        self.creators = converted


@dataclass
class TextConfig:
    """Text overlay configuration"""
    only: bool = False
    color: str = "#ffffff"
    size: int = 20
    x_gap: int = 40
    y_gap: int = 40
    align: str = "left"
    baseline: str = "top"
    weight: str = "regular"
    family: str = "Courier"
    spacer: str = " => "


@dataclass
class PixelFormat:
    """Pixelation settings"""
    ratio: float = 2 / 128


@dataclass
class Preview:
    """Preview image settings"""
    thumb_per_row: int = 5
    thumb_width: int = 50
    image_ratio: float = 1.0
    image_name: str = "preview.png"


@dataclass
class PreviewGif:
    """Preview GIF settings"""
    number_of_images: int = 5
    order: str = "ASC"  # ASC, DESC, MIXED
    repeat: int = 0
    quality: int = 100
    delay: int = 500
    image_name: str = "preview.gif"


@dataclass
class Config:
    """Main configuration class"""
    # Paths
    base_path: Path = field(default_factory=Path.cwd)
    layers_dir: Path = field(default_factory=lambda: Path.cwd() / "layers")
    build_dir: Path = field(default_factory=lambda: Path.cwd() / "build")

    # Network and metadata
    network: Network = Network.SOL
    name_prefix: str = "Pareidolia"
    description: str = "Faces"
    base_uri: str = "ipfs://NewUriToReplace"

    # Format
    format: Format = field(default_factory=Format)

    # Layer configurations
    layer_configurations: list[LayerConfiguration] = field(default_factory=list)

    # Layer scrambling
    scramble_layers: bool = True
    scramble_layer_names: list[str] = field(default_factory=list)
    respect_anchor_dependencies: bool = False

    # Background
    background: Background = field(default_factory=Background)

    # GIF
    gif: GifConfig = field(default_factory=GifConfig)

    # Solana metadata
    solana_metadata: SolanaMetadata = field(default_factory=SolanaMetadata)

    # Text
    text: TextConfig = field(default_factory=TextConfig)

    # Pixel format
    pixel_format: PixelFormat = field(default_factory=PixelFormat)

    # Preview
    preview: Preview = field(default_factory=Preview)
    preview_gif: PreviewGif = field(default_factory=PreviewGif)

    # Generation settings
    rarity_delimiter: str = "#"
    unique_dna_tolerance: int = 10000
    shuffle_layer_configurations: bool = False
    debug_logs: bool = False

    # Extra metadata
    extra_metadata: dict[str, Any] = field(default_factory=dict)

    # Post-processing
    apply_difference_to_all_layers: bool = False
    apply_xor_post_process: bool = False
    xor_post_process_opacity: float = 0.5
    xor_post_process_offset: int = 10

    def __post_init__(self) -> None:
        # Ensure paths are Path objects
        if isinstance(self.base_path, str):
            self.base_path = Path(self.base_path)
        if isinstance(self.layers_dir, str):
            self.layers_dir = Path(self.layers_dir)
        if isinstance(self.build_dir, str):
            self.build_dir = Path(self.build_dir)

        # Update preview image ratio based on format
        if hasattr(self, "format") and self.format:
            self.preview.image_ratio = self.format.height / self.format.width

        # Convert layer configurations if they're dicts
        converted = []
        for config in self.layer_configurations:
            if isinstance(config, dict):
                # Convert JS-style names
                grow_size = config.get("growEditionSizeTo", config.get("grow_edition_size_to", 10))
                layers = config.get("layersOrder", config.get("layers_order", []))
                scramble = config.get("scrambleLayers", config.get("scramble_layers"))
                scramble_names = config.get("scrambleLayerNames", config.get("scramble_layer_names"))
                respect_deps = config.get("respectAnchorDependencies", config.get("respect_anchor_dependencies"))
                converted.append(LayerConfiguration(
                    grow_edition_size_to=grow_size,
                    layers_order=layers,
                    scramble_layers=scramble,
                    scramble_layer_names=scramble_names,
                    respect_anchor_dependencies=respect_deps,
                ))
            else:
                converted.append(config)
        self.layer_configurations = converted


# Default configuration instance
# This matches the original JS config.js
default_config = Config(
    network=Network.SOL,
    name_prefix="Pareidolia",
    description="Faces",
    base_uri="ipfs://NewUriToReplace",
    format=Format(width=1000, height=1000, smoothing=True),
    background=Background(
        generate=True,
        brightness="80%",
        static=True,
        default="#ffffff",
    ),
    gif=GifConfig(export=False, repeat=0, quality=100, delay=500),
    solana_metadata=SolanaMetadata(
        symbol="FACE",
        seller_fee_basis_points=1000,
        creators=[SolanaCreator(address="HcLCLWDiwTktCa2XdYehnGtMTxW2WjEPaLKmXtXo1app", share=100)],
    ),
    scramble_layers=True,
    scramble_layer_names=["left eye", "right eye", "hat", "Mouth", "nose"],
    respect_anchor_dependencies=False,
    rarity_delimiter="#",
    unique_dna_tolerance=10000,
    shuffle_layer_configurations=False,
    debug_logs=False,
    apply_difference_to_all_layers=False,
    apply_xor_post_process=False,
    xor_post_process_opacity=0.5,
    xor_post_process_offset=10,
    layer_configurations=[
        LayerConfiguration(
            grow_edition_size_to=3,
            scramble_layers=True,
            scramble_layer_names=["left eye", "right eye", "hat", "Mouth", "nose"],
            respect_anchor_dependencies=False,
            layers_order=[
                LayerConfig(name="Background", options=LayerOptions(
                    x=0, y=0, width=1000, height=1000,
                    random_rotate=False, rotate_range=0.3,
                    random_scale=False, scale_range=(0.9, 1.3),
                )),
                LayerConfig(name="banner ads", options=LayerOptions(
                    maintain_aspect_ratio=True,
                    random_rotate=False, rotate_range=0,
                    random_scale=False, scale_range=(1.0, 1.0),
                    random_opacity=False, opacity=1.0,
                    random_blend=False,
                )),
                LayerConfig(name="head", options=LayerOptions(
                    display_name="head2",
                    maintain_aspect_ratio=True,
                    random_rotate=False, rotate_range=0.1,
                    random_scale=False, scale_range=(0.95, 1.05),
                    random_opacity=False, opacity=1.0,
                    random_blend=False,
                )),
                LayerConfig(name="head", options=LayerOptions(
                    display_name="head1",
                    maintain_aspect_ratio=True,
                    random_rotate=False, rotate_range=0.1,
                    random_scale=False, scale_range=(0.95, 1.05),
                    random_opacity=False, opacity=1.0,
                    random_blend=False,
                )),
                LayerConfig(name="left eye", options=LayerOptions(
                    use_actual_dimensions=True,
                    random_rotate=False, rotate_range=0.262,
                    random_scale=False, scale_range=(0.9, 1.1),
                    random_opacity=False, opacity=1.0,
                    random_blend=False,
                )),
                LayerConfig(name="left eye", options=LayerOptions(
                    use_actual_dimensions=True,
                    random_rotate=False, rotate_range=0.262,
                    random_scale=False, scale_range=(0.9, 1.1),
                    random_opacity=False, opacity=1.0,
                    random_blend=False,
                )),
                LayerConfig(name="right eye", options=LayerOptions(
                    use_actual_dimensions=True,
                    random_rotate=False, rotate_range=0.262,
                    random_scale=False, scale_range=(0.9, 1.1),
                    random_opacity=False, opacity=1.0,
                    random_blend=False,
                )),
                LayerConfig(name="right eye", options=LayerOptions(
                    use_actual_dimensions=True,
                    random_rotate=False, rotate_range=0.262,
                    random_scale=False, scale_range=(0.9, 1.1),
                    random_opacity=False, opacity=1.0,
                    random_blend=False,
                )),
                LayerConfig(name="hat", options=LayerOptions(
                    display_name="hat2",
                    mutually_exclusive_with="hair",
                    maintain_aspect_ratio=True,
                    random_rotate=False, rotate_range=0.08,
                    random_scale=False, scale_range=(0.95, 1.05),
                    random_opacity=False, opacity=1.0,
                    random_blend=False,
                )),
                LayerConfig(name="hat", options=LayerOptions(
                    display_name="hat1",
                    maintain_aspect_ratio=True,
                    random_rotate=False, rotate_range=0.08,
                    random_scale=False, scale_range=(0.95, 1.05),
                    random_opacity=False, opacity=1.0,
                    random_blend=False,
                )),
                LayerConfig(name="Mouth", options=LayerOptions(
                    use_actual_dimensions=True,
                    random_rotate=False, rotate_range=0.05,
                    random_scale=False, scale_range=(0.95, 1.05),
                    random_opacity=False, opacity=1.0,
                    random_blend=False,
                )),
                LayerConfig(name="Mouth", options=LayerOptions(
                    use_actual_dimensions=True,
                    random_rotate=False, rotate_range=0.05,
                    random_scale=False, scale_range=(0.95, 1.05),
                    random_opacity=False, opacity=1.0,
                    random_blend=False,
                )),
                LayerConfig(name="nose", options=LayerOptions(
                    use_actual_dimensions=True,
                    random_rotate=False, rotate_range=0.1,
                    random_scale=False, scale_range=(0.9, 1.1),
                    random_opacity=False, opacity=1.0,
                    random_blend=False,
                )),
                LayerConfig(name="nose", options=LayerOptions(
                    use_actual_dimensions=True,
                    random_rotate=False, rotate_range=0.1,
                    random_scale=False, scale_range=(0.9, 1.1),
                    random_opacity=False, opacity=1.0,
                    random_blend=False,
                )),
                LayerConfig(name="hoodie", options=LayerOptions(
                    probability=0.1,
                    use_actual_dimensions=True,
                    random_rotate=False, rotate_range=0.05,
                    random_scale=False, scale_range=(0.95, 1.05),
                    random_opacity=False, opacity=1.0,
                    random_blend=False,
                )),
            ],
        ),
    ],
)
