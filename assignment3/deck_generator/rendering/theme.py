"""Colours, fonts and sizes shared by all Layouts."""

from pptx.dml.color import RGBColor
from pptx.util import Inches

from deck_generator.outline.slides import Level

SLIDE_WIDTH = Inches(13.333)
SLIDE_HEIGHT = Inches(7.5)
MARGIN = Inches(0.6)

# Present on every computer with PowerPoint, and both include Hebrew or code glyphs.
TEXT_FONT = "Arial"
CODE_FONT = "Courier New"

PAPER = RGBColor(0xFF, 0xFF, 0xFF)
INK = RGBColor(0x16, 0x1F, 0x2E)
MUTED = RGBColor(0x5A, 0x67, 0x78)
RULE = RGBColor(0xD5, 0xDB, 0xE3)
SURFACE = RGBColor(0xF3, 0xF5, 0xF8)
CODE_BACKGROUND = RGBColor(0x14, 0x1C, 0x2B)
CODE_MUTED = RGBColor(0x9A, 0xA8, 0xBD)

LEVEL_NAMES = {
    Level.BUILDING_BLOCKS: "אבני בניין",
    Level.ORCHESTRATION: "תזמור",
    Level.AGENT: "סוכן",
    Level.AGENT_HARNESS: "מסגרת עבודה לסוכן",
}

LEVEL_COLORS = {
    Level.BUILDING_BLOCKS: RGBColor(0x0B, 0x74, 0x6B),
    Level.ORCHESTRATION: RGBColor(0x1F, 0x5F, 0xBF),
    Level.AGENT: RGBColor(0xB2, 0x4A, 0x0C),
    Level.AGENT_HARNESS: RGBColor(0xA1, 0x24, 0x4F),
}


def accent_color(level: Level | None) -> RGBColor:
    return LEVEL_COLORS[level] if level else INK
