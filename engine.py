"""
Core generation engine for HashLips Art Engine Python.
Handles layer composition, DNA generation, and image creation.
"""

import hashlib
import json
import random
import re
import shutil
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from blend_modes import apply_blend
from config import Config, LayerConfig, LayerOptions, default_config
from constants import DNA_DELIMITER, Network


@dataclass
class Element:
    """Represents a single element within a layer"""
    id: int
    name: str
    filename: str
    path: Path
    weight: int


@dataclass
class Layer:
    """Represents a layer with its elements and options"""
    id: int
    name: str
    elements: list[Element]
    blend: str = "source-over"
    opacity: float = 1.0
    bypass_dna: bool = False
    options: LayerOptions = field(default_factory=LayerOptions)
    selected_element: Element | None = None


@dataclass
class ImageBounds:
    """Bounding box of non-transparent pixels"""
    min_x: int
    min_y: int
    max_x: int
    max_y: int
    width: int
    height: int
    center_x: float
    center_y: float
    top: int
    bottom: int
    left: int
    right: int


@dataclass
class LayerOpts:
    """Pre-calculated rendering options for a layer"""
    x: float = 0
    y: float = 0
    width: int = 1000
    height: int = 1000
    opacity: float = 1.0
    blend: str = "source-over"
    jitter: int = 0
    rotate: float = 0
    random_rotate: bool = False
    rotate_range: float = 0.08
    scale: float = 1.0
    rainbow_tint: bool = False
    tint_color: tuple[int, int, int, int] | None = None
    tint_intensity: float = 0
    glow_radius: float = 0
    glow_color: tuple[int, int, int, int] | None = None
    shadow_blur: float = 0
    shadow_offset_x: float = 0
    shadow_offset_y: float = 0
    shadow_color: tuple[int, int, int, int] | None = None


@dataclass
class RenderObject:
    """Object containing layer data ready for rendering"""
    layer: Layer
    loaded_image: Image.Image | None = None
    layer_opts: LayerOpts | None = None
    jitter_x: float = 0
    jitter_y: float = 0
    coverage_percentage: float = 0.5
    difference_blend_layers: set[str] | None = None


@dataclass
class RenderedLayerInfo:
    """Information about a rendered layer's position"""
    x: float
    y: float
    width: float
    height: float
    original_width: int
    original_height: int
    center_x: float
    center_y: float
    bottom: float
    right: float
    bounds: ImageBounds | None


class ArtEngine:
    """Main art generation engine"""

    def __init__(self, config: Config | None = None) -> None:
        self.config = config or default_config
        self.metadata_list: list[dict[str, Any]] = []
        self.attributes_list: list[dict[str, str]] = []
        self.dna_list: set[str] = set()
        self.body_mask: np.ndarray | None = None
        self.rendered_layers: dict[str, RenderedLayerInfo] = {}
        self.baseline_jitter_map: dict[str, tuple[float, float]] = {}

    def build_setup(self) -> None:
        """Create/clean output directories"""
        build_dir = self.config.build_dir
        if build_dir.exists():
            shutil.rmtree(build_dir)
        build_dir.mkdir(parents=True)
        (build_dir / "json").mkdir()
        (build_dir / "images").mkdir()
        if self.config.gif.export:
            (build_dir / "gifs").mkdir()

    def get_rarity_weight(self, filename: str) -> int:
        """Extract weight from filename (e.g., 'element#70.png' -> 70)"""
        name_without_ext = Path(filename).stem
        parts = name_without_ext.split(self.config.rarity_delimiter)
        if len(parts) > 1:
            try:
                return int(parts[-1])
            except ValueError:
                pass
        return 1

    def clean_name(self, filename: str) -> str:
        """Remove extension and weight from filename"""
        name_without_ext = Path(filename).stem
        return name_without_ext.split(self.config.rarity_delimiter)[0]

    def get_elements(self, layer_path: Path) -> list[Element]:
        """Read layer folder and return elements with weights"""
        if not layer_path.exists():
            return []

        elements = []
        files = sorted([
            f for f in layer_path.iterdir()
            if f.is_file() and not f.name.startswith(".") and f.suffix.lower() in [".png", ".jpg", ".jpeg"]
        ])

        for idx, file_path in enumerate(files):
            elements.append(Element(
                id=idx,
                name=self.clean_name(file_path.name),
                filename=file_path.name,
                path=file_path,
                weight=self.get_rarity_weight(file_path.name),
            ))

        return elements

    def layers_setup(self, layers_order: list[LayerConfig]) -> list[Layer]:
        """Initialize all layers with their elements"""
        layers = []
        for idx, layer_config in enumerate(layers_order):
            layer_path = self.config.layers_dir / layer_config.name
            elements = self.get_elements(layer_path)

            opts = layer_config.options
            display_name = opts.display_name or layer_config.name

            # Store original folder name for duplicate filtering
            opts.original_folder_name = layer_config.name

            layers.append(Layer(
                id=idx,
                name=display_name,
                elements=elements,
                blend=opts.blend,
                opacity=opts.opacity,
                bypass_dna=opts.bypass_dna,
                options=opts,
            ))

        return layers

    def hsl_to_rgb(self, h: float, s: float, l: float, a: float = 1.0) -> tuple[int, int, int, int]:
        """Convert HSL to RGBA (0-255)"""
        h = (h % 360 + 360) % 360
        s = max(0, min(100, s)) / 100
        l = max(0, min(100, l)) / 100
        a = max(0, min(1, a))

        c = (1 - abs(2 * l - 1)) * s
        x = c * (1 - abs((h / 60) % 2 - 1))
        m = l - c / 2

        if h < 60:
            r_prime, g_prime, b_prime = c, x, 0
        elif h < 120:
            r_prime, g_prime, b_prime = x, c, 0
        elif h < 180:
            r_prime, g_prime, b_prime = 0, c, x
        elif h < 240:
            r_prime, g_prime, b_prime = 0, x, c
        elif h < 300:
            r_prime, g_prime, b_prime = x, 0, c
        else:
            r_prime, g_prime, b_prime = c, 0, x

        r = round((r_prime + m) * 255)
        g = round((g_prime + m) * 255)
        b = round((b_prime + m) * 255)

        return (r, g, b, round(a * 255))

    def gen_color(self) -> tuple[int, int, int, int]:
        """Generate random/static background color"""
        hue = random.randint(0, 359)
        brightness_str = self.config.background.brightness
        if isinstance(brightness_str, str) and brightness_str.endswith("%"):
            brightness = float(brightness_str.rstrip("%"))
        else:
            brightness = float(brightness_str) if brightness_str else 80
        return self.hsl_to_rgb(hue, 100, brightness)

    def draw_background(self, canvas: Image.Image) -> None:
        """Fill canvas with background color"""
        if self.config.background.static:
            color_hex = self.config.background.default
            if color_hex.startswith("#"):
                r = int(color_hex[1:3], 16)
                g = int(color_hex[3:5], 16)
                b = int(color_hex[5:7], 16)
                color = (r, g, b, 255)
            else:
                color = (255, 255, 255, 255)
        else:
            color = self.gen_color()

        draw = ImageDraw.Draw(canvas)
        draw.rectangle(
            [0, 0, self.config.format.width, self.config.format.height],
            fill=color,
        )

    def get_image_bounds(self, image: Image.Image, alpha_threshold: int = 1) -> ImageBounds | None:
        """Calculate bounding box of non-transparent pixels"""
        if image is None:
            return None

        # Convert to RGBA if needed
        if image.mode != "RGBA":
            image = image.convert("RGBA")

        arr = np.array(image)
        alpha = arr[:, :, 3]

        # Find non-transparent pixels
        mask = alpha > alpha_threshold
        if not mask.any():
            return ImageBounds(
                min_x=0, min_y=0,
                max_x=image.width, max_y=image.height,
                width=image.width, height=image.height,
                center_x=image.width / 2, center_y=image.height / 2,
                top=0, bottom=image.height,
                left=0, right=image.width,
            )

        rows = np.any(mask, axis=1)
        cols = np.any(mask, axis=0)
        min_y, max_y = np.where(rows)[0][[0, -1]]
        min_x, max_x = np.where(cols)[0][[0, -1]]

        width = max_x - min_x + 1
        height = max_y - min_y + 1

        return ImageBounds(
            min_x=int(min_x), min_y=int(min_y),
            max_x=int(max_x + 1), max_y=int(max_y + 1),
            width=int(width), height=int(height),
            center_x=min_x + width / 2, center_y=min_y + height / 2,
            top=int(min_y), bottom=int(max_y),
            left=int(min_x), right=int(max_x),
        )

    def calculate_coverage_percentage(self, image: Image.Image, alpha_threshold: int = 1) -> float:
        """Calculate percentage of non-transparent pixels (0.0 - 1.0)"""
        if image is None:
            return 0

        if image.mode != "RGBA":
            image = image.convert("RGBA")

        arr = np.array(image)
        alpha = arr[:, :, 3]
        non_transparent = np.sum(alpha > alpha_threshold)
        total = image.width * image.height

        return non_transparent / total if total > 0 else 0

    def check_overlap_with_body(
        self,
        x: float, y: float, width: float, height: float,
        angle: float, image: Image.Image
    ) -> bool:
        """Check if a position overlaps with Body pixels"""
        if self.body_mask is None or image is None:
            return False

        # Create temp image of the prop
        temp = Image.new("RGBA", (int(width), int(height)), (0, 0, 0, 0))
        if image.mode != "RGBA":
            image = image.convert("RGBA")

        resized = image.resize((int(width), int(height)), Image.Resampling.LANCZOS)

        if angle:
            resized = resized.rotate(
                -np.degrees(angle),
                expand=False,
                resample=Image.Resampling.BICUBIC,
            )

        temp.paste(resized, (0, 0), resized)
        prop_arr = np.array(temp)

        # Check overlap with body mask
        for py in range(int(height)):
            for px in range(int(width)):
                if prop_arr[py, px, 3] > 10:  # Non-transparent prop pixel
                    canvas_x = int(x + px)
                    canvas_y = int(y + py)

                    if 0 <= canvas_x < self.config.format.width and 0 <= canvas_y < self.config.format.height:
                        if self.body_mask[canvas_y, canvas_x, 3] > 10:
                            return True

        return False

    def get_layer_opts(
        self,
        layer: Layer,
        loaded_image: Image.Image | None = None,
    ) -> LayerOpts:
        """Calculate rendering options for a layer"""
        o = layer.options
        fmt = self.config.format

        # Determine dimensions
        if layer.name == "Background":
            actual_width = o.width or fmt.width
            actual_height = o.height or fmt.height
        else:
            actual_width = fmt.width
            actual_height = fmt.height

        # Position
        x = 0.0
        y = 0.0
        if layer.name == "Background" and o.x is not None and o.y is not None:
            x = float(o.x)
            y = float(o.y)

        # Handle random opacity
        opacity = o.opacity if o.opacity is not None else layer.opacity
        if o.random_opacity and o.opacity_range:
            min_op, max_op = o.opacity_range
            opacity = min_op + random.random() * (max_op - min_op)

        # Handle random blend
        blend = o.blend if o.blend else layer.blend
        if o.random_blend:
            blend_modes = [
                "source-over", "source-over", "source-over",
                "overlay", "soft-light", "multiply", "screen",
                "lighten", "darken", "color-burn", "hard-light", "luminosity",
            ]
            blend = random.choice(blend_modes)

        if self.config.apply_difference_to_all_layers:
            blend = "difference"

        # Rotation
        rotate_range = o.rotate_range if o.rotate_range else 0.08

        # Rainbow tint
        tint_color = None
        tint_intensity = 0.0
        if o.rainbow_tint and o.tint_intensity:
            min_int, max_int = o.tint_intensity
            tint_intensity = min_int + random.random() * (max_int - min_int)
            hue = random.randint(0, 359)
            tint_color = self.hsl_to_rgb(hue, 100, 50)

        # Glow
        glow_radius = 0.0
        glow_color = None
        if o.random_glow and o.glow_radius:
            min_r, max_r = o.glow_radius
            glow_radius = min_r + random.random() * (max_r - min_r)
            hue = random.randint(0, 359)
            glow_color = self.hsl_to_rgb(hue, 100, 60)

        # Shadow
        shadow_blur = 0.0
        shadow_offset_x = 0.0
        shadow_offset_y = 0.0
        shadow_color = None
        if o.random_shadow and o.shadow_blur:
            min_b, max_b = o.shadow_blur
            shadow_blur = min_b + random.random() * (max_b - min_b)
            shadow_offset_x = (random.random() - 0.5) * 20
            shadow_offset_y = (random.random() - 0.5) * 20
            hue = random.randint(0, 359)
            sat = random.randint(50, 100)
            shadow_color = self.hsl_to_rgb(hue, sat, 30, 0.8)

        return LayerOpts(
            x=x,
            y=y,
            width=actual_width,
            height=actual_height,
            opacity=opacity,
            blend=blend,
            jitter=o.jitter,
            rotate=o.rotate,
            random_rotate=o.random_rotate,
            rotate_range=rotate_range,
            scale=1.0,
            rainbow_tint=o.rainbow_tint,
            tint_color=tint_color,
            tint_intensity=tint_intensity,
            glow_radius=glow_radius,
            glow_color=glow_color,
            shadow_blur=shadow_blur,
            shadow_offset_x=shadow_offset_x,
            shadow_offset_y=shadow_offset_y,
            shadow_color=shadow_color,
        )

    def load_layer_image(self, layer: Layer) -> Image.Image | None:
        """Load image file for a layer element"""
        if layer.selected_element is None:
            return None

        try:
            image = Image.open(layer.selected_element.path)
            if image.mode != "RGBA":
                image = image.convert("RGBA")
            return image
        except Exception as e:
            print(f"Error loading image {layer.selected_element.path}: {e}")
            return None

    def draw_element(
        self,
        canvas: Image.Image,
        render_obj: RenderObject,
        index: int,
        total_layers: int,
    ) -> None:
        """Draw a single layer element onto canvas"""
        layer = render_obj.layer
        loaded_image = render_obj.loaded_image

        if loaded_image is None:
            return

        # Get or calculate layer opts
        if render_obj.layer_opts is None:
            render_obj.layer_opts = self.get_layer_opts(layer, loaded_image)

        opts = render_obj.layer_opts

        # Calculate jitter
        if opts.jitter and render_obj.jitter_x == 0 and render_obj.jitter_y == 0:
            render_obj.jitter_x = (random.random() - 0.5) * opts.jitter
            render_obj.jitter_y = (random.random() - 0.5) * opts.jitter

        jx = render_obj.jitter_x
        jy = render_obj.jitter_y

        # Calculate rotation
        rand_angle = 0.0
        if opts.random_rotate:
            rand_angle = (random.random() - 0.5) * 2 * opts.rotate_range
        angle = opts.rotate + rand_angle

        # Calculate scaled dimensions
        scaled_width = int(opts.width * opts.scale)
        scaled_height = int(opts.height * opts.scale)

        # Resize image if needed
        if loaded_image.size != (scaled_width, scaled_height):
            layer_img = loaded_image.resize(
                (scaled_width, scaled_height),
                Image.Resampling.LANCZOS,
            )
        else:
            layer_img = loaded_image.copy()

        # Apply rotation
        if angle != 0:
            layer_img = layer_img.rotate(
                -np.degrees(angle),
                expand=False,
                resample=Image.Resampling.BICUBIC,
            )

        # Apply glow effect
        if opts.glow_radius > 0 and opts.glow_color:
            glow_img = Image.new("RGBA", layer_img.size, opts.glow_color)
            glow_img.putalpha(layer_img.split()[3])
            glow_img = glow_img.filter(ImageFilter.GaussianBlur(opts.glow_radius))
            # Composite glow behind the layer
            temp = Image.new("RGBA", layer_img.size, (0, 0, 0, 0))
            temp = Image.alpha_composite(temp, glow_img)
            layer_img = Image.alpha_composite(temp, layer_img)

        # Apply shadow effect
        if opts.shadow_blur > 0 and opts.shadow_color:
            shadow_img = Image.new("RGBA", layer_img.size, opts.shadow_color)
            shadow_img.putalpha(layer_img.split()[3])
            shadow_img = shadow_img.filter(ImageFilter.GaussianBlur(opts.shadow_blur))

        # Calculate draw position
        draw_x = int(opts.x + jx)
        draw_y = int(opts.y + jy)

        # Apply rainbow tint
        if opts.rainbow_tint and opts.tint_intensity > 0:
            layer_img = self._apply_rainbow_tint(layer_img, opts.tint_intensity)

        # Apply opacity
        if opts.opacity < 1.0:
            # Adjust alpha channel
            r, g, b, a = layer_img.split()
            a = a.point(lambda x: int(x * opts.opacity))
            layer_img = Image.merge("RGBA", (r, g, b, a))

        # Composite onto canvas using blend mode
        canvas_arr = np.array(canvas)
        layer_arr = np.array(layer_img)

        # Create a full-canvas layer array at the draw position
        full_layer = np.zeros_like(canvas_arr)

        # Calculate bounds for pasting
        src_x_start = max(0, -draw_x)
        src_y_start = max(0, -draw_y)
        dst_x_start = max(0, draw_x)
        dst_y_start = max(0, draw_y)

        copy_width = min(layer_arr.shape[1] - src_x_start, canvas_arr.shape[1] - dst_x_start)
        copy_height = min(layer_arr.shape[0] - src_y_start, canvas_arr.shape[0] - dst_y_start)

        if copy_width > 0 and copy_height > 0:
            full_layer[
                dst_y_start:dst_y_start + copy_height,
                dst_x_start:dst_x_start + copy_width,
            ] = layer_arr[
                src_y_start:src_y_start + copy_height,
                src_x_start:src_x_start + copy_width,
            ]

        # Apply blend mode
        blended = apply_blend(canvas_arr, full_layer, opts.blend)
        result = Image.fromarray(blended, "RGBA")

        # Copy result back to canvas
        canvas.paste(result, (0, 0))

        # Add attributes
        self._add_attributes(render_obj)

    def _apply_rainbow_tint(self, image: Image.Image, intensity: float) -> Image.Image:
        """Apply rainbow gradient tint to image"""
        arr = np.array(image, dtype=np.float32)
        height, width = arr.shape[:2]

        hue_offset = random.random() * 360

        for y in range(height):
            for x in range(width):
                if arr[y, x, 3] > 0:
                    gradient_pos = (x / width + y / height) / 2
                    hue = (gradient_pos * 360 + hue_offset) % 360
                    rainbow = self.hsl_to_rgb(hue, 100, 50)

                    for c in range(3):
                        arr[y, x, c] = arr[y, x, c] * (1 - intensity) + rainbow[c] * intensity

        return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA")

    def _add_attributes(self, render_obj: RenderObject) -> None:
        """Add trait to attributes list"""
        if render_obj.layer.selected_element:
            self.attributes_list.append({
                "trait_type": render_obj.layer.name,
                "value": render_obj.layer.selected_element.name,
            })

    def weighted_random_select(
        self,
        items: list[Any],
        get_weight: callable,
    ) -> Any | None:
        """Weighted random selection from array"""
        if not items:
            return None
        if len(items) == 1:
            return items[0]

        weights = [max(0, get_weight(item)) for item in items]
        total_weight = sum(weights)

        if total_weight == 0:
            return random.choice(items)

        rand = random.random() * total_weight
        cumulative = 0

        for i, item in enumerate(items):
            cumulative += weights[i]
            if rand <= cumulative:
                return item

        return items[-1]

    def scramble_layer_order(
        self,
        render_objects: list[RenderObject],
        scramble_config: dict[str, Any],
    ) -> list[RenderObject]:
        """Scramble layer order based on coverage percentage"""
        if not scramble_config.get("scramble_layers", False):
            return render_objects

        scramble_names = scramble_config.get("scramble_layer_names", [])
        respect_deps = scramble_config.get("respect_anchor_dependencies", False)

        # Separate background layer
        bg_layer = None
        layers_to_scramble = []

        if self.config.background.generate:
            for i, obj in enumerate(render_objects):
                if obj.layer.name == "Background":
                    bg_layer = obj
                else:
                    layers_to_scramble.append(obj)
        else:
            layers_to_scramble = list(render_objects)

        # Determine which layers to scramble
        if not scramble_names:
            indices_to_scramble = list(range(len(layers_to_scramble)))
        else:
            indices_to_scramble = [
                i for i, obj in enumerate(layers_to_scramble)
                if obj.layer.name in scramble_names
            ]

        if not indices_to_scramble:
            return render_objects

        # Calculate coverage for layers being scrambled
        for obj in layers_to_scramble:
            if obj.loaded_image:
                alpha_thresh = obj.layer.options.alpha_threshold
                obj.coverage_percentage = self.calculate_coverage_percentage(
                    obj.loaded_image, alpha_thresh
                )

        # Sort by coverage (largest first, so smallest ends up rendered last/on top)
        if not scramble_names:
            sorted_layers = sorted(
                layers_to_scramble,
                key=lambda x: x.coverage_percentage,
                reverse=True,
            )
        else:
            # Only scramble specified layers
            scramble_set = set(indices_to_scramble)
            scrambled = [layers_to_scramble[i] for i in indices_to_scramble]
            scrambled.sort(key=lambda x: x.coverage_percentage, reverse=True)

            result = []
            scramble_idx = 0
            for i, obj in enumerate(layers_to_scramble):
                if i in scramble_set:
                    result.append(scrambled[scramble_idx])
                    scramble_idx += 1
                else:
                    result.append(obj)
            sorted_layers = result

        # Reconstruct with background first
        if bg_layer:
            return [bg_layer] + sorted_layers
        return sorted_layers

    def clean_dna(self, dna_part: str) -> int | None:
        """Extract element ID from DNA part"""
        if not dna_part:
            return None
        cleaned = self._remove_query_strings(dna_part)
        parts = cleaned.split(":")
        if parts and parts[0]:
            try:
                return int(parts[0])
            except ValueError:
                return None
        return None

    def _remove_query_strings(self, dna: str) -> str:
        """Remove query string options from DNA"""
        return re.sub(r"\?.*$", "", dna)

    def filter_dna_options(self, dna: str) -> str:
        """Remove query strings for uniqueness comparison"""
        # Split on "-" followed by digits and colon
        dna_items = re.split(r"-(?=\d+:)", dna)
        filtered = []
        for item in dna_items:
            match = re.search(r"\?.*$", item)
            if match:
                query = match.group(0)
                if "bypassDNA" in query:
                    continue
            filtered.append(item)
        return DNA_DELIMITER.join(filtered)

    def is_dna_unique(self, dna: str) -> bool:
        """Check if DNA hasn't been generated before"""
        filtered = self.filter_dna_options(dna)
        return filtered not in self.dna_list

    def create_dna(
        self,
        layers: list[Layer],
        background_usage_counts: dict[str, int] | None = None,
    ) -> str:
        """Generate unique DNA string by randomly selecting from each layer"""
        rand_num = []
        selected_prop_ids: set[int] = set()
        selected_head_ids: set[int] = set()
        selected_left_eye_ids: set[int] = set()
        selected_right_eye_ids: set[int] = set()
        selected_mouth_ids: set[int] = set()
        hair_selected = False

        for layer in layers:
            if not layer.elements:
                continue

            opts = layer.options

            # Check probability
            if opts.probability is not None:
                prob = max(0, min(1, opts.probability))
                if random.random() > prob:
                    continue

            # Check mutual exclusivity
            if opts.mutually_exclusive_with:
                if hair_selected and opts.mutually_exclusive_with == "hair":
                    continue

            # Get original folder name
            original_folder = opts.original_folder_name or layer.name

            # Filter available elements based on duplicates
            available = layer.elements

            if layer.name == "Prop":
                available = [e for e in available if e.id not in selected_prop_ids]
                if not available:
                    available = layer.elements
                    selected_prop_ids.clear()

            if original_folder == "head":
                available = [e for e in available if e.id not in selected_head_ids]
                if not available:
                    available = layer.elements
                    selected_head_ids.clear()

            if original_folder == "left eye":
                available = [e for e in available if e.id not in selected_left_eye_ids]
                if not available:
                    available = layer.elements
                    selected_left_eye_ids.clear()

            if original_folder == "right eye":
                available = [e for e in available if e.id not in selected_right_eye_ids]
                if not available:
                    available = layer.elements
                    selected_right_eye_ids.clear()

            if original_folder == "Mouth":
                available = [e for e in available if e.id not in selected_mouth_ids]
                if not available:
                    available = layer.elements
                    selected_mouth_ids.clear()

            # Adjust weights for background distribution
            if layer.name == "Background" and background_usage_counts is not None:
                min_usage = min(background_usage_counts.get(e.filename, 0) for e in available)
                weighted_elements = []
                for e in available:
                    usage = background_usage_counts.get(e.filename, 0)
                    usage_diff = usage - min_usage
                    base_weight = e.weight if e.weight > 0 else 1
                    bonus = 5
                    adjusted = base_weight * (1 + bonus / (usage_diff + 1))
                    weighted_elements.append((e, adjusted))
            else:
                weighted_elements = [(e, e.weight if e.weight > 0 else 1) for e in available]

            # Weighted random selection
            total_weight = sum(w for _, w in weighted_elements)
            if total_weight <= 0:
                continue

            rand = random.random() * total_weight
            cumulative = 0
            selected = None

            for element, weight in weighted_elements:
                cumulative += weight
                if rand < cumulative:
                    selected = element
                    break

            if selected is None:
                selected = weighted_elements[-1][0]

            # Track usage
            if layer.name == "Background" and background_usage_counts is not None:
                background_usage_counts[selected.filename] = background_usage_counts.get(selected.filename, 0) + 1

            # Build DNA part
            bypass = "?bypassDNA=true" if layer.bypass_dna else ""
            rand_num.append(f"{selected.id}:{selected.filename}{bypass}")

            # Track selected IDs
            if layer.name == "Prop":
                selected_prop_ids.add(selected.id)
            if original_folder == "head":
                selected_head_ids.add(selected.id)
            if original_folder == "left eye":
                selected_left_eye_ids.add(selected.id)
            if original_folder == "right eye":
                selected_right_eye_ids.add(selected.id)
            if original_folder == "Mouth":
                selected_mouth_ids.add(selected.id)
            if layer.name == "hair":
                hair_selected = True

        return DNA_DELIMITER.join(rand_num)

    def construct_layer_to_dna(self, dna: str, layers: list[Layer]) -> list[Layer]:
        """Parse DNA string and map to actual layer elements"""
        dna_parts = re.split(r"-(?=\d+:)", dna)
        dna_parts = [p.strip() for p in dna_parts if p.strip()]

        result_layers = []
        dna_idx = 0

        for layer in layers:
            # Create a copy of the layer
            new_layer = Layer(
                id=layer.id,
                name=layer.name,
                elements=layer.elements,
                blend=layer.blend,
                opacity=layer.opacity,
                bypass_dna=layer.bypass_dna,
                options=layer.options,
                selected_element=None,
            )

            if not layer.elements:
                result_layers.append(new_layer)
                continue

            # Check probability
            opts = layer.options
            if opts.probability is not None:
                prob = max(0, min(1, opts.probability))
                if prob == 0:
                    result_layers.append(new_layer)
                    continue

            # Try to match DNA part
            if dna_idx < len(dna_parts):
                dna_part = dna_parts[dna_idx]
                match = re.match(r"^\d+:([^?]+)", dna_part)
                if match:
                    filename = match.group(1)
                    element = next((e for e in layer.elements if e.filename == filename), None)
                    if element:
                        new_layer.selected_element = element
                        dna_idx += 1

            result_layers.append(new_layer)

        return result_layers

    def add_metadata(self, dna: str, edition: int) -> None:
        """Create metadata dict and add to list"""
        timestamp = int(__import__("time").time() * 1000)
        dna_hash = hashlib.sha1(dna.encode()).hexdigest()

        metadata: dict[str, Any] = {
            "name": f"{self.config.name_prefix} #{edition}",
            "description": self.config.description,
            "image": f"{self.config.base_uri}/{edition}.png",
            "dna": dna_hash,
            "edition": edition,
            "date": timestamp,
            **self.config.extra_metadata,
            "attributes": list(self.attributes_list),
            "compiler": "HashLips Art Engine (Python)",
        }

        if self.config.network == Network.SOL:
            sol_meta = self.config.solana_metadata
            metadata = {
                "name": metadata["name"],
                "symbol": sol_meta.symbol,
                "description": metadata["description"],
                "seller_fee_basis_points": sol_meta.seller_fee_basis_points,
                "image": f"{edition}.png",
                "external_url": sol_meta.external_url,
                "edition": edition,
                **self.config.extra_metadata,
                "attributes": metadata["attributes"],
                "properties": {
                    "files": [{"uri": f"{edition}.png", "type": "image/png"}],
                    "category": "image",
                    "creators": [{"address": c.address, "share": c.share} for c in sol_meta.creators],
                },
            }

        self.metadata_list.append(metadata)
        self.attributes_list = []

    def save_image(self, canvas: Image.Image, edition: int) -> None:
        """Write canvas to PNG file"""
        output_path = self.config.build_dir / "images" / f"{edition}.png"
        canvas.save(output_path, "PNG")

    def save_metadata_single(self, edition: int) -> None:
        """Write individual JSON metadata for one edition"""
        metadata = next((m for m in self.metadata_list if m.get("edition") == edition), None)
        if metadata:
            output_path = self.config.build_dir / "json" / f"{edition}.json"
            with open(output_path, "w") as f:
                json.dump(metadata, f, indent=2)

    def write_metadata(self) -> None:
        """Write _metadata.json (all editions)"""
        output_path = self.config.build_dir / "json" / "_metadata.json"
        with open(output_path, "w") as f:
            json.dump(self.metadata_list, f, indent=2)

    def apply_xor_post_process(self, canvas: Image.Image) -> Image.Image:
        """Apply XOR glitch effect to canvas"""
        arr = np.array(canvas)
        offset = self.config.xor_post_process_offset
        opacity = self.config.xor_post_process_opacity

        # Create shifted version
        shifted = np.roll(arr, offset, axis=1)

        # XOR the RGB channels
        xor_result = np.bitwise_xor(arr[:, :, :3], shifted[:, :, :3])

        # Blend with original based on opacity
        blended = (arr[:, :, :3] * (1 - opacity) + xor_result * opacity).astype(np.uint8)

        # Reconstruct with original alpha
        result = np.concatenate([blended, arr[:, :, 3:]], axis=2)

        return Image.fromarray(result, "RGBA")

    def start_creating(self) -> None:
        """Main generation workflow"""
        layer_config_idx = 0
        edition_count = 1 if self.config.network == Network.ETH else 0
        failed_count = 0

        # Build abstracted indexes
        total_editions = self.config.layer_configurations[-1].grow_edition_size_to
        start_idx = 0 if self.config.network == Network.SOL else 1
        abstracted_indexes = list(range(start_idx, total_editions + 1))

        if self.config.shuffle_layer_configurations:
            random.shuffle(abstracted_indexes)

        while layer_config_idx < len(self.config.layer_configurations):
            layer_config = self.config.layer_configurations[layer_config_idx]
            layers = self.layers_setup(layer_config.layers_order)

            # Track background usage
            background_usage: dict[str, int] = {}
            bg_layer = next((l for l in layers if l.name == "Background"), None)
            if bg_layer:
                for e in bg_layer.elements:
                    background_usage[e.filename] = 0

            while edition_count <= layer_config.grow_edition_size_to:
                new_dna = self.create_dna(layers, background_usage)

                if not self.is_dna_unique(new_dna):
                    print("DNA exists!")
                    failed_count += 1
                    if failed_count >= self.config.unique_dna_tolerance:
                        print(f"Need more layers/elements to reach edition {layer_config.grow_edition_size_to}")
                        return
                    continue

                # Construct layers from DNA
                result_layers = self.construct_layer_to_dna(new_dna, layers)

                # Create render objects
                render_objects: list[RenderObject] = []
                for layer in result_layers:
                    if layer.selected_element is not None:
                        image = self.load_layer_image(layer)
                        render_objects.append(RenderObject(
                            layer=layer,
                            loaded_image=image,
                        ))

                # Create canvas
                canvas = Image.new(
                    "RGBA",
                    (self.config.format.width, self.config.format.height),
                    (0, 0, 0, 0),
                )

                # Reset state
                self.body_mask = None
                self.rendered_layers = {}
                self.baseline_jitter_map = {}

                # Calculate coverage percentages
                for obj in render_objects:
                    if obj.loaded_image:
                        alpha_thresh = obj.layer.options.alpha_threshold
                        obj.coverage_percentage = self.calculate_coverage_percentage(
                            obj.loaded_image, alpha_thresh
                        )

                # Apply layer scrambling
                scramble_config = {
                    "scramble_layers": (
                        layer_config.scramble_layers
                        if layer_config.scramble_layers is not None
                        else self.config.scramble_layers
                    ),
                    "scramble_layer_names": (
                        layer_config.scramble_layer_names
                        if layer_config.scramble_layer_names is not None
                        else self.config.scramble_layer_names
                    ),
                    "respect_anchor_dependencies": (
                        layer_config.respect_anchor_dependencies
                        if layer_config.respect_anchor_dependencies is not None
                        else self.config.respect_anchor_dependencies
                    ),
                }

                scrambled_objects = self.scramble_layer_order(render_objects, scramble_config)

                # Draw background
                if self.config.background.generate:
                    self.draw_background(canvas)

                # Draw each layer
                for idx, render_obj in enumerate(scrambled_objects):
                    if render_obj.loaded_image is None:
                        continue

                    # Calculate layer opts
                    if render_obj.layer_opts is None:
                        render_obj.layer_opts = self.get_layer_opts(
                            render_obj.layer, render_obj.loaded_image
                        )

                    self.draw_element(canvas, render_obj, idx, len(scrambled_objects))

                    # Capture body mask for prop collision
                    if render_obj.layer.name == "Body":
                        self.body_mask = np.array(canvas)

                # Apply XOR post-processing
                if self.config.apply_xor_post_process:
                    canvas = self.apply_xor_post_process(canvas)

                # Save outputs
                current_edition = abstracted_indexes[0] if abstracted_indexes else edition_count
                self.save_image(canvas, current_edition)
                self.add_metadata(new_dna, current_edition)
                self.save_metadata_single(current_edition)

                dna_hash = hashlib.sha1(new_dna.encode()).hexdigest()
                print(f"Created edition: {current_edition}, DNA: {dna_hash}")

                # Track DNA
                self.dna_list.add(self.filter_dna_options(new_dna))
                edition_count += 1
                if abstracted_indexes:
                    abstracted_indexes.pop(0)

            layer_config_idx += 1

        # Write final metadata
        self.write_metadata()
