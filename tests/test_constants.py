"""Tests for constants module."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from constants import BLEND_MODE_MAP, DNA_DELIMITER, BlendMode, Network


class TestNetwork:
    """Tests for Network enum."""

    def test_eth_value(self):
        """Test ETH network value."""
        assert Network.ETH.value == "eth"

    def test_sol_value(self):
        """Test SOL network value."""
        assert Network.SOL.value == "sol"

    def test_network_is_string_enum(self):
        """Test that Network is a string enum."""
        assert isinstance(Network.ETH, str)
        assert isinstance(Network.SOL, str)


class TestBlendMode:
    """Tests for BlendMode enum."""

    def test_source_over_value(self):
        """Test source-over blend mode value."""
        assert BlendMode.SOURCE_OVER.value == "source-over"

    def test_multiply_value(self):
        """Test multiply blend mode value."""
        assert BlendMode.MULTIPLY.value == "multiply"

    def test_screen_value(self):
        """Test screen blend mode value."""
        assert BlendMode.SCREEN.value == "screen"

    def test_all_blend_modes_exist(self):
        """Test that all expected blend modes exist."""
        expected_modes = [
            "SOURCE_OVER", "SOURCE_IN", "SOURCE_OUT", "SOURCE_ATOP",
            "DESTINATION_OVER", "DESTINATION_IN", "DESTINATION_OUT", "DESTINATION_ATOP",
            "LIGHTER", "COPY", "XOR", "MULTIPLY", "SCREEN", "OVERLAY",
            "DARKEN", "LIGHTEN", "COLOR_DODGE", "COLOR_BURN",
            "HARD_LIGHT", "SOFT_LIGHT", "DIFFERENCE", "EXCLUSION",
            "HUE", "SATURATION", "COLOR", "LUMINOSITY",
        ]
        for mode in expected_modes:
            assert hasattr(BlendMode, mode), f"Missing blend mode: {mode}"


class TestBlendModeMap:
    """Tests for BLEND_MODE_MAP."""

    def test_map_contains_source_over(self):
        """Test that map contains source-over."""
        assert "source-over" in BLEND_MODE_MAP
        assert BLEND_MODE_MAP["source-over"] == BlendMode.SOURCE_OVER

    def test_map_contains_multiply(self):
        """Test that map contains multiply."""
        assert "multiply" in BLEND_MODE_MAP
        assert BLEND_MODE_MAP["multiply"] == BlendMode.MULTIPLY

    def test_all_blend_modes_mapped(self):
        """Test that all blend modes are in the map."""
        for mode in BlendMode:
            assert mode.value in BLEND_MODE_MAP
            assert BLEND_MODE_MAP[mode.value] == mode


class TestDNADelimiter:
    """Tests for DNA_DELIMITER constant."""

    def test_delimiter_value(self):
        """Test DNA delimiter is a hyphen."""
        assert DNA_DELIMITER == "-"
