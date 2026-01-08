"""
Constants for HashLips Art Engine Python
Includes blend modes and network enums
"""

from enum import Enum


class Network(str, Enum):
    """Blockchain network types"""
    ETH = "eth"
    SOL = "sol"


class BlendMode(str, Enum):
    """Canvas composite operation blend modes"""
    SOURCE_OVER = "source-over"
    SOURCE_IN = "source-in"
    SOURCE_OUT = "source-out"
    SOURCE_ATOP = "source-atop"
    DESTINATION_OVER = "destination-over"
    DESTINATION_IN = "destination-in"
    DESTINATION_OUT = "destination-out"
    DESTINATION_ATOP = "destination-atop"
    LIGHTER = "lighter"
    COPY = "copy"
    XOR = "xor"
    MULTIPLY = "multiply"
    SCREEN = "screen"
    OVERLAY = "overlay"
    DARKEN = "darken"
    LIGHTEN = "lighten"
    COLOR_DODGE = "color-dodge"
    COLOR_BURN = "color-burn"
    HARD_LIGHT = "hard-light"
    SOFT_LIGHT = "soft-light"
    DIFFERENCE = "difference"
    EXCLUSION = "exclusion"
    HUE = "hue"
    SATURATION = "saturation"
    COLOR = "color"
    LUMINOSITY = "luminosity"


# String to BlendMode mapping for compatibility with JS string values
BLEND_MODE_MAP: dict[str, BlendMode] = {
    "source-over": BlendMode.SOURCE_OVER,
    "source-in": BlendMode.SOURCE_IN,
    "source-out": BlendMode.SOURCE_OUT,
    "source-atop": BlendMode.SOURCE_ATOP,
    "destination-over": BlendMode.DESTINATION_OVER,
    "destination-in": BlendMode.DESTINATION_IN,
    "destination-out": BlendMode.DESTINATION_OUT,
    "destination-atop": BlendMode.DESTINATION_ATOP,
    "lighter": BlendMode.LIGHTER,
    "copy": BlendMode.COPY,
    "xor": BlendMode.XOR,
    "multiply": BlendMode.MULTIPLY,
    "screen": BlendMode.SCREEN,
    "overlay": BlendMode.OVERLAY,
    "darken": BlendMode.DARKEN,
    "lighten": BlendMode.LIGHTEN,
    "color-dodge": BlendMode.COLOR_DODGE,
    "color-burn": BlendMode.COLOR_BURN,
    "hard-light": BlendMode.HARD_LIGHT,
    "soft-light": BlendMode.SOFT_LIGHT,
    "difference": BlendMode.DIFFERENCE,
    "exclusion": BlendMode.EXCLUSION,
    "hue": BlendMode.HUE,
    "saturation": BlendMode.SATURATION,
    "color": BlendMode.COLOR,
    "luminosity": BlendMode.LUMINOSITY,
}


# DNA delimiter used to separate layer selections
DNA_DELIMITER = "-"
