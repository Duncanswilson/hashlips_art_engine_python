"""Tests for blend_modes module."""

import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).parent.parent))

from blend_modes import (
    BLEND_FUNCTIONS,
    apply_blend,
    color_burn,
    color_dodge,
    darken,
    difference,
    exclusion,
    hard_light,
    lighten,
    lighter,
    multiply,
    overlay,
    screen,
    soft_light,
    source_over,
    xor,
)


class TestNormalization:
    """Tests for normalization helper functions."""

    def test_source_over_output_shape(self, sample_rgba_image, sample_rgba_image_blue):
        """Test that source_over returns correct shape."""
        result = source_over(sample_rgba_image, sample_rgba_image_blue)
        assert result.shape == sample_rgba_image.shape

    def test_source_over_output_dtype(self, sample_rgba_image, sample_rgba_image_blue):
        """Test that source_over returns uint8."""
        result = source_over(sample_rgba_image, sample_rgba_image_blue)
        assert result.dtype == np.uint8


class TestSourceOver:
    """Tests for source_over blend mode."""

    def test_opaque_over_opaque(self):
        """Test fully opaque layer over another opaque layer."""
        base = np.full((2, 2, 4), [255, 0, 0, 255], dtype=np.uint8)  # Red
        blend = np.full((2, 2, 4), [0, 0, 255, 255], dtype=np.uint8)  # Blue
        result = source_over(base, blend)
        # Blend layer should completely cover base
        assert np.allclose(result[:, :, 2], 255, atol=1)  # Blue
        assert np.allclose(result[:, :, 0], 0, atol=1)  # No red

    def test_transparent_over_opaque(self):
        """Test fully transparent layer over opaque layer."""
        base = np.full((2, 2, 4), [255, 0, 0, 255], dtype=np.uint8)  # Red
        blend = np.full((2, 2, 4), [0, 0, 255, 0], dtype=np.uint8)  # Transparent blue
        result = source_over(base, blend)
        # Base should show through
        assert np.allclose(result[:, :, 0], 255, atol=1)  # Red preserved

    def test_semi_transparent_blend(self):
        """Test semi-transparent blend layer."""
        base = np.full((2, 2, 4), [255, 0, 0, 255], dtype=np.uint8)  # Red
        blend = np.full((2, 2, 4), [0, 0, 255, 128], dtype=np.uint8)  # 50% transparent blue
        result = source_over(base, blend)
        # Result should be mix of red and blue
        assert result[0, 0, 0] > 0  # Some red
        assert result[0, 0, 2] > 0  # Some blue


class TestMultiply:
    """Tests for multiply blend mode."""

    def test_multiply_output_valid(self):
        """Test multiply produces valid RGBA output."""
        base = np.full((2, 2, 4), [128, 64, 32, 255], dtype=np.uint8)
        blend = np.full((2, 2, 4), [255, 255, 255, 255], dtype=np.uint8)
        result = multiply(base, blend)
        assert result.dtype == np.uint8
        assert result.shape == base.shape

    def test_multiply_black_produces_black(self):
        """Multiplying by black should produce black."""
        base = np.full((2, 2, 4), [255, 255, 255, 255], dtype=np.uint8)
        blend = np.full((2, 2, 4), [0, 0, 0, 255], dtype=np.uint8)
        result = multiply(base, blend)
        assert np.allclose(result[:, :, :3], 0, atol=1)


class TestScreen:
    """Tests for screen blend mode."""

    def test_screen_output_valid(self):
        """Test screen produces valid RGBA output."""
        base = np.full((2, 2, 4), [128, 64, 32, 255], dtype=np.uint8)
        blend = np.full((2, 2, 4), [0, 0, 0, 255], dtype=np.uint8)
        result = screen(base, blend)
        assert result.dtype == np.uint8
        assert result.shape == base.shape

    def test_screen_white_produces_white(self):
        """Screening with white should produce white."""
        base = np.full((2, 2, 4), [128, 64, 32, 255], dtype=np.uint8)
        blend = np.full((2, 2, 4), [255, 255, 255, 255], dtype=np.uint8)
        result = screen(base, blend)
        assert np.allclose(result[:, :, :3], 255, atol=1)


class TestOverlay:
    """Tests for overlay blend mode."""

    def test_overlay_output_shape(self, sample_rgba_image, sample_rgba_image_blue):
        """Test overlay returns correct shape."""
        result = overlay(sample_rgba_image, sample_rgba_image_blue)
        assert result.shape == sample_rgba_image.shape


class TestDarkenLighten:
    """Tests for darken and lighten blend modes."""

    def test_darken_keeps_darker(self):
        """Darken should keep the darker value."""
        base = np.full((2, 2, 4), [200, 200, 200, 255], dtype=np.uint8)
        blend = np.full((2, 2, 4), [100, 100, 100, 255], dtype=np.uint8)
        result = darken(base, blend)
        assert np.allclose(result[:, :, :3], 100, atol=2)

    def test_lighten_keeps_lighter(self):
        """Lighten should keep the lighter value."""
        base = np.full((2, 2, 4), [100, 100, 100, 255], dtype=np.uint8)
        blend = np.full((2, 2, 4), [200, 200, 200, 255], dtype=np.uint8)
        result = lighten(base, blend)
        assert np.allclose(result[:, :, :3], 200, atol=2)


class TestDifference:
    """Tests for difference blend mode."""

    def test_difference_output_valid(self):
        """Difference produces valid RGBA output."""
        base = np.full((2, 2, 4), [128, 128, 128, 255], dtype=np.uint8)
        blend = np.full((2, 2, 4), [128, 128, 128, 255], dtype=np.uint8)
        result = difference(base, blend)
        assert result.dtype == np.uint8
        assert result.shape == base.shape

    def test_difference_black_white(self):
        """Difference of black and white should be white."""
        base = np.full((2, 2, 4), [0, 0, 0, 255], dtype=np.uint8)
        blend = np.full((2, 2, 4), [255, 255, 255, 255], dtype=np.uint8)
        result = difference(base, blend)
        assert np.allclose(result[:, :, :3], 255, atol=2)


class TestExclusion:
    """Tests for exclusion blend mode."""

    def test_exclusion_output_valid(self, sample_rgba_image, sample_rgba_image_blue):
        """Test exclusion produces valid output."""
        result = exclusion(sample_rgba_image, sample_rgba_image_blue)
        assert result.dtype == np.uint8
        assert result.shape == sample_rgba_image.shape


class TestColorDodgeBurn:
    """Tests for color dodge and color burn blend modes."""

    def test_color_dodge_output_valid(self, sample_rgba_image, sample_rgba_image_blue):
        """Test color dodge produces valid output."""
        result = color_dodge(sample_rgba_image, sample_rgba_image_blue)
        assert result.dtype == np.uint8

    def test_color_burn_output_valid(self, sample_rgba_image, sample_rgba_image_blue):
        """Test color burn produces valid output."""
        result = color_burn(sample_rgba_image, sample_rgba_image_blue)
        assert result.dtype == np.uint8


class TestHardSoftLight:
    """Tests for hard light and soft light blend modes."""

    def test_hard_light_output_valid(self, sample_rgba_image, sample_rgba_image_blue):
        """Test hard light produces valid output."""
        result = hard_light(sample_rgba_image, sample_rgba_image_blue)
        assert result.dtype == np.uint8

    def test_soft_light_output_valid(self, sample_rgba_image, sample_rgba_image_blue):
        """Test soft light produces valid output."""
        result = soft_light(sample_rgba_image, sample_rgba_image_blue)
        assert result.dtype == np.uint8


class TestLighter:
    """Tests for lighter blend mode."""

    def test_lighter_output_valid(self):
        """Test lighter produces valid RGBA output."""
        base = np.full((2, 2, 4), [100, 100, 100, 255], dtype=np.uint8)
        blend = np.full((2, 2, 4), [100, 100, 100, 255], dtype=np.uint8)
        result = lighter(base, blend)
        assert result.dtype == np.uint8
        assert result.shape == base.shape

    def test_lighter_output_brightens(self):
        """Test lighter brightens the image."""
        base = np.full((2, 2, 4), [50, 50, 50, 255], dtype=np.uint8)
        blend = np.full((2, 2, 4), [50, 50, 50, 255], dtype=np.uint8)
        result = lighter(base, blend)
        # Result should be at least as bright as either input
        assert result[0, 0, 0] >= 50


class TestXor:
    """Tests for XOR blend mode."""

    def test_xor_output_valid(self, sample_rgba_image, sample_rgba_image_blue):
        """Test XOR produces valid output."""
        result = xor(sample_rgba_image, sample_rgba_image_blue)
        assert result.dtype == np.uint8


class TestApplyBlend:
    """Tests for apply_blend function."""

    def test_apply_blend_default_mode(self, sample_rgba_image, sample_rgba_image_blue):
        """Test apply_blend with default mode."""
        result = apply_blend(sample_rgba_image, sample_rgba_image_blue)
        expected = source_over(sample_rgba_image, sample_rgba_image_blue)
        assert np.array_equal(result, expected)

    def test_apply_blend_multiply(self, sample_rgba_image, sample_rgba_image_blue):
        """Test apply_blend with multiply mode."""
        result = apply_blend(sample_rgba_image, sample_rgba_image_blue, "multiply")
        expected = multiply(sample_rgba_image, sample_rgba_image_blue)
        assert np.array_equal(result, expected)

    def test_apply_blend_unknown_mode_falls_back(self, sample_rgba_image, sample_rgba_image_blue):
        """Test apply_blend falls back to source-over for unknown mode."""
        result = apply_blend(sample_rgba_image, sample_rgba_image_blue, "unknown-mode")
        expected = source_over(sample_rgba_image, sample_rgba_image_blue)
        assert np.array_equal(result, expected)

    def test_all_blend_functions_available(self):
        """Test that all expected blend functions are in BLEND_FUNCTIONS."""
        expected_modes = [
            "source-over", "multiply", "screen", "overlay",
            "darken", "lighten", "color-dodge", "color-burn",
            "hard-light", "soft-light", "difference", "exclusion",
            "hue", "saturation", "color", "luminosity",
            "lighter", "xor",
        ]
        for mode in expected_modes:
            assert mode in BLEND_FUNCTIONS, f"Missing blend function: {mode}"
