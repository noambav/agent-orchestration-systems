"""Layout for explanation slides: one row per point, heading on the right."""

from pptx.enum.text import MSO_ANCHOR
from pptx.util import Inches

from deck_generator.outline.slides import ExplanationSlide
from deck_generator.outline.sources import Source
from deck_generator.rendering import theme
from deck_generator.rendering.layouts.frame import (
    CONTENT_BOTTOM, CONTENT_TOP, CONTENT_WIDTH, draw_frame,
)
from deck_generator.rendering.shapes import add_rectangle
from deck_generator.rendering.text import add_hebrew

HEADING_WIDTH = Inches(3.3)
COLUMN_GAP = Inches(0.4)


def draw_explanation_slide(slide, content: ExplanationSlide, sources: list[Source]):
    draw_frame(slide, content, sources)
    row_height = (CONTENT_BOTTOM - CONTENT_TOP) // len(content.points)
    heading_left = theme.SLIDE_WIDTH - theme.MARGIN - HEADING_WIDTH
    text_width = CONTENT_WIDTH - HEADING_WIDTH - COLUMN_GAP
    for index, point in enumerate(content.points):
        top = CONTENT_TOP + index * row_height
        add_rectangle(slide, (theme.MARGIN, top, CONTENT_WIDTH, Inches(0.01)), theme.RULE)
        add_hebrew(
            slide, (heading_left, top, HEADING_WIDTH, row_height), point.heading, 22,
            theme.accent_color(content.level), bold=True, anchor=MSO_ANCHOR.MIDDLE,
        )
        add_hebrew(
            slide, (theme.MARGIN, top, text_width, row_height), point.text, 18,
            anchor=MSO_ANCHOR.MIDDLE,
        )
