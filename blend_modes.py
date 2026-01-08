"""
NumPy-based implementations of canvas blend modes.
Each function takes two RGBA numpy arrays (base and blend) and returns the blended result.
"""

import numpy as np
from numpy.typing import NDArray


def _normalize(arr: NDArray[np.uint8]) -> NDArray[np.float64]:
    """Normalize uint8 array to 0-1 range"""
    return arr.astype(np.float64) / 255.0


def _denormalize(arr: NDArray[np.float64]) -> NDArray[np.uint8]:
    """Denormalize 0-1 array back to uint8"""
    return np.clip(arr * 255, 0, 255).astype(np.uint8)


def _separate_alpha(
    rgba: NDArray[np.uint8],
) -> tuple[NDArray[np.float64], NDArray[np.float64]]:
    """Separate RGB and alpha channels, normalized to 0-1"""
    rgb = _normalize(rgba[..., :3])
    alpha = _normalize(rgba[..., 3:4])
    return rgb, alpha


def _combine_alpha(
    rgb: NDArray[np.float64], alpha: NDArray[np.float64]
) -> NDArray[np.uint8]:
    """Combine RGB and alpha channels back to uint8 RGBA"""
    rgba = np.concatenate([rgb, alpha], axis=-1)
    return _denormalize(rgba)


def _blend_with_alpha(
    base: NDArray[np.uint8],
    blend: NDArray[np.uint8],
    blend_func: callable,
) -> NDArray[np.uint8]:
    """Apply blend function with proper alpha compositing"""
    base_rgb, base_a = _separate_alpha(base)
    blend_rgb, blend_a = _separate_alpha(blend)

    # Apply blend function to RGB
    blended_rgb = blend_func(base_rgb, blend_rgb)

    # Alpha compositing: out_a = blend_a + base_a * (1 - blend_a)
    out_a = blend_a + base_a * (1 - blend_a)

    # Avoid division by zero
    out_a_safe = np.where(out_a > 0, out_a, 1)

    # Porter-Duff over operator for color
    out_rgb = (blend_rgb * blend_a + base_rgb * base_a * (1 - blend_a)) / out_a_safe
    out_rgb = np.where(out_a > 0, out_rgb, 0)

    return _combine_alpha(out_rgb, out_a)


def source_over(base: NDArray[np.uint8], blend: NDArray[np.uint8]) -> NDArray[np.uint8]:
    """Standard alpha compositing (Porter-Duff over)"""
    base_rgb, base_a = _separate_alpha(base)
    blend_rgb, blend_a = _separate_alpha(blend)

    out_a = blend_a + base_a * (1 - blend_a)
    out_a_safe = np.where(out_a > 0, out_a, 1)

    out_rgb = (blend_rgb * blend_a + base_rgb * base_a * (1 - blend_a)) / out_a_safe
    out_rgb = np.where(out_a > 0, out_rgb, 0)

    return _combine_alpha(out_rgb, out_a)


def multiply(base: NDArray[np.uint8], blend: NDArray[np.uint8]) -> NDArray[np.uint8]:
    """Multiply blend mode: darkens the image"""

    def _multiply(b: NDArray, l: NDArray) -> NDArray:
        return b * l

    return _blend_with_alpha(base, blend, _multiply)


def screen(base: NDArray[np.uint8], blend: NDArray[np.uint8]) -> NDArray[np.uint8]:
    """Screen blend mode: lightens the image"""

    def _screen(b: NDArray, l: NDArray) -> NDArray:
        return 1 - (1 - b) * (1 - l)

    return _blend_with_alpha(base, blend, _screen)


def overlay(base: NDArray[np.uint8], blend: NDArray[np.uint8]) -> NDArray[np.uint8]:
    """Overlay blend mode: combines multiply and screen"""

    def _overlay(b: NDArray, l: NDArray) -> NDArray:
        return np.where(b < 0.5, 2 * b * l, 1 - 2 * (1 - b) * (1 - l))

    return _blend_with_alpha(base, blend, _overlay)


def darken(base: NDArray[np.uint8], blend: NDArray[np.uint8]) -> NDArray[np.uint8]:
    """Darken blend mode: keeps the darker of the two"""

    def _darken(b: NDArray, l: NDArray) -> NDArray:
        return np.minimum(b, l)

    return _blend_with_alpha(base, blend, _darken)


def lighten(base: NDArray[np.uint8], blend: NDArray[np.uint8]) -> NDArray[np.uint8]:
    """Lighten blend mode: keeps the lighter of the two"""

    def _lighten(b: NDArray, l: NDArray) -> NDArray:
        return np.maximum(b, l)

    return _blend_with_alpha(base, blend, _lighten)


def color_dodge(base: NDArray[np.uint8], blend: NDArray[np.uint8]) -> NDArray[np.uint8]:
    """Color dodge blend mode: brightens base color"""

    def _color_dodge(b: NDArray, l: NDArray) -> NDArray:
        return np.where(l >= 1, 1, np.minimum(1, b / (1 - l + 1e-10)))

    return _blend_with_alpha(base, blend, _color_dodge)


def color_burn(base: NDArray[np.uint8], blend: NDArray[np.uint8]) -> NDArray[np.uint8]:
    """Color burn blend mode: darkens base color"""

    def _color_burn(b: NDArray, l: NDArray) -> NDArray:
        return np.where(l <= 0, 0, np.maximum(0, 1 - (1 - b) / (l + 1e-10)))

    return _blend_with_alpha(base, blend, _color_burn)


def hard_light(base: NDArray[np.uint8], blend: NDArray[np.uint8]) -> NDArray[np.uint8]:
    """Hard light blend mode: like overlay but with blend and base swapped"""

    def _hard_light(b: NDArray, l: NDArray) -> NDArray:
        return np.where(l < 0.5, 2 * b * l, 1 - 2 * (1 - b) * (1 - l))

    return _blend_with_alpha(base, blend, _hard_light)


def soft_light(base: NDArray[np.uint8], blend: NDArray[np.uint8]) -> NDArray[np.uint8]:
    """Soft light blend mode: gentler version of hard light"""

    def _soft_light(b: NDArray, l: NDArray) -> NDArray:
        return np.where(
            l < 0.5,
            b - (1 - 2 * l) * b * (1 - b),
            b + (2 * l - 1) * (np.where(b < 0.25, ((16 * b - 12) * b + 4) * b, np.sqrt(b)) - b),
        )

    return _blend_with_alpha(base, blend, _soft_light)


def difference(base: NDArray[np.uint8], blend: NDArray[np.uint8]) -> NDArray[np.uint8]:
    """Difference blend mode: absolute difference between colors"""

    def _difference(b: NDArray, l: NDArray) -> NDArray:
        return np.abs(b - l)

    return _blend_with_alpha(base, blend, _difference)


def exclusion(base: NDArray[np.uint8], blend: NDArray[np.uint8]) -> NDArray[np.uint8]:
    """Exclusion blend mode: similar to difference but lower contrast"""

    def _exclusion(b: NDArray, l: NDArray) -> NDArray:
        return b + l - 2 * b * l

    return _blend_with_alpha(base, blend, _exclusion)


def _rgb_to_hsl(rgb: NDArray[np.float64]) -> tuple[NDArray, NDArray, NDArray]:
    """Convert RGB to HSL"""
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]

    max_c = np.maximum(np.maximum(r, g), b)
    min_c = np.minimum(np.minimum(r, g), b)
    l = (max_c + min_c) / 2
    delta = max_c - min_c

    s = np.where(delta == 0, 0, delta / (1 - np.abs(2 * l - 1) + 1e-10))

    h = np.zeros_like(r)
    mask_r = (max_c == r) & (delta > 0)
    mask_g = (max_c == g) & (delta > 0)
    mask_b = (max_c == b) & (delta > 0)

    h = np.where(mask_r, ((g - b) / (delta + 1e-10)) % 6, h)
    h = np.where(mask_g, (b - r) / (delta + 1e-10) + 2, h)
    h = np.where(mask_b, (r - g) / (delta + 1e-10) + 4, h)
    h = h / 6

    return h, s, l


def _hsl_to_rgb(h: NDArray, s: NDArray, l: NDArray) -> NDArray[np.float64]:
    """Convert HSL to RGB"""
    c = (1 - np.abs(2 * l - 1)) * s
    x = c * (1 - np.abs((h * 6) % 2 - 1))
    m = l - c / 2

    h6 = h * 6
    rgb = np.zeros((*h.shape, 3), dtype=np.float64)

    mask0 = (h6 >= 0) & (h6 < 1)
    mask1 = (h6 >= 1) & (h6 < 2)
    mask2 = (h6 >= 2) & (h6 < 3)
    mask3 = (h6 >= 3) & (h6 < 4)
    mask4 = (h6 >= 4) & (h6 < 5)
    mask5 = (h6 >= 5) & (h6 < 6)

    rgb[mask0] = np.stack([c[mask0], x[mask0], np.zeros_like(c[mask0])], axis=-1)
    rgb[mask1] = np.stack([x[mask1], c[mask1], np.zeros_like(c[mask1])], axis=-1)
    rgb[mask2] = np.stack([np.zeros_like(c[mask2]), c[mask2], x[mask2]], axis=-1)
    rgb[mask3] = np.stack([np.zeros_like(c[mask3]), x[mask3], c[mask3]], axis=-1)
    rgb[mask4] = np.stack([x[mask4], np.zeros_like(c[mask4]), c[mask4]], axis=-1)
    rgb[mask5] = np.stack([c[mask5], np.zeros_like(c[mask5]), x[mask5]], axis=-1)

    rgb = rgb + m[..., np.newaxis]
    return np.clip(rgb, 0, 1)


def hue(base: NDArray[np.uint8], blend: NDArray[np.uint8]) -> NDArray[np.uint8]:
    """Hue blend mode: uses hue from blend, saturation and luminosity from base"""
    base_rgb, base_a = _separate_alpha(base)
    blend_rgb, blend_a = _separate_alpha(blend)

    base_h, base_s, base_l = _rgb_to_hsl(base_rgb)
    blend_h, _, _ = _rgb_to_hsl(blend_rgb)

    result_rgb = _hsl_to_rgb(blend_h, base_s, base_l)

    out_a = blend_a + base_a * (1 - blend_a)
    out_a_safe = np.where(out_a > 0, out_a, 1)
    out_rgb = (result_rgb * blend_a + base_rgb * base_a * (1 - blend_a)) / out_a_safe
    out_rgb = np.where(out_a > 0, out_rgb, 0)

    return _combine_alpha(out_rgb, out_a)


def saturation(base: NDArray[np.uint8], blend: NDArray[np.uint8]) -> NDArray[np.uint8]:
    """Saturation blend mode: uses saturation from blend, hue and luminosity from base"""
    base_rgb, base_a = _separate_alpha(base)
    blend_rgb, blend_a = _separate_alpha(blend)

    base_h, _, base_l = _rgb_to_hsl(base_rgb)
    _, blend_s, _ = _rgb_to_hsl(blend_rgb)

    result_rgb = _hsl_to_rgb(base_h, blend_s, base_l)

    out_a = blend_a + base_a * (1 - blend_a)
    out_a_safe = np.where(out_a > 0, out_a, 1)
    out_rgb = (result_rgb * blend_a + base_rgb * base_a * (1 - blend_a)) / out_a_safe
    out_rgb = np.where(out_a > 0, out_rgb, 0)

    return _combine_alpha(out_rgb, out_a)


def color(base: NDArray[np.uint8], blend: NDArray[np.uint8]) -> NDArray[np.uint8]:
    """Color blend mode: uses hue and saturation from blend, luminosity from base"""
    base_rgb, base_a = _separate_alpha(base)
    blend_rgb, blend_a = _separate_alpha(blend)

    _, _, base_l = _rgb_to_hsl(base_rgb)
    blend_h, blend_s, _ = _rgb_to_hsl(blend_rgb)

    result_rgb = _hsl_to_rgb(blend_h, blend_s, base_l)

    out_a = blend_a + base_a * (1 - blend_a)
    out_a_safe = np.where(out_a > 0, out_a, 1)
    out_rgb = (result_rgb * blend_a + base_rgb * base_a * (1 - blend_a)) / out_a_safe
    out_rgb = np.where(out_a > 0, out_rgb, 0)

    return _combine_alpha(out_rgb, out_a)


def luminosity(base: NDArray[np.uint8], blend: NDArray[np.uint8]) -> NDArray[np.uint8]:
    """Luminosity blend mode: uses luminosity from blend, hue and saturation from base"""
    base_rgb, base_a = _separate_alpha(base)
    blend_rgb, blend_a = _separate_alpha(blend)

    base_h, base_s, _ = _rgb_to_hsl(base_rgb)
    _, _, blend_l = _rgb_to_hsl(blend_rgb)

    result_rgb = _hsl_to_rgb(base_h, base_s, blend_l)

    out_a = blend_a + base_a * (1 - blend_a)
    out_a_safe = np.where(out_a > 0, out_a, 1)
    out_rgb = (result_rgb * blend_a + base_rgb * base_a * (1 - blend_a)) / out_a_safe
    out_rgb = np.where(out_a > 0, out_rgb, 0)

    return _combine_alpha(out_rgb, out_a)


def lighter(base: NDArray[np.uint8], blend: NDArray[np.uint8]) -> NDArray[np.uint8]:
    """Lighter blend mode: adds the two layers"""

    def _lighter(b: NDArray, l: NDArray) -> NDArray:
        return np.minimum(1, b + l)

    return _blend_with_alpha(base, blend, _lighter)


def xor(base: NDArray[np.uint8], blend: NDArray[np.uint8]) -> NDArray[np.uint8]:
    """XOR blend mode: shows areas that don't overlap"""
    base_rgb, base_a = _separate_alpha(base)
    blend_rgb, blend_a = _separate_alpha(blend)

    # XOR alpha: shows areas that don't overlap
    out_a = base_a * (1 - blend_a) + blend_a * (1 - base_a)
    out_a_safe = np.where(out_a > 0, out_a, 1)

    out_rgb = (base_rgb * base_a * (1 - blend_a) + blend_rgb * blend_a * (1 - base_a)) / out_a_safe
    out_rgb = np.where(out_a > 0, out_rgb, 0)

    return _combine_alpha(out_rgb, out_a)


# Mapping of blend mode strings to functions
BLEND_FUNCTIONS: dict[str, callable] = {
    "source-over": source_over,
    "multiply": multiply,
    "screen": screen,
    "overlay": overlay,
    "darken": darken,
    "lighten": lighten,
    "color-dodge": color_dodge,
    "color-burn": color_burn,
    "hard-light": hard_light,
    "soft-light": soft_light,
    "difference": difference,
    "exclusion": exclusion,
    "hue": hue,
    "saturation": saturation,
    "color": color,
    "luminosity": luminosity,
    "lighter": lighter,
    "xor": xor,
}


def apply_blend(
    base: NDArray[np.uint8], blend: NDArray[np.uint8], mode: str = "source-over"
) -> NDArray[np.uint8]:
    """
    Apply a blend mode to two RGBA images.

    Args:
        base: Base RGBA image as numpy array (H, W, 4)
        blend: Blend RGBA image as numpy array (H, W, 4)
        mode: Blend mode name (default: "source-over")

    Returns:
        Blended RGBA image as numpy array (H, W, 4)
    """
    blend_func = BLEND_FUNCTIONS.get(mode, source_over)
    return blend_func(base, blend)
