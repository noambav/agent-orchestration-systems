"""Layout for diagram slides: steps from right to left, with arrows back to earlier steps."""

from pptx.enum.text import PP_ALIGN
from pptx.util import Inches

from deck_generator.outline.slides import DiagramSlide
from deck_generator.outline.sources import Source
from deck_generator.rendering import theme
from deck_generator.rendering.layouts.frame import (
    CONTENT_BOTTOM, CONTENT_TOP, CONTENT_WIDTH, draw_frame,
)
from deck_generator.rendering.shapes import add_arrow, add_rectangle
from deck_generator.rendering.text import add_hebrew

STEP_GAP = Inches(0.55)
STEP_HEIGHT = Inches(2.2)
STEP_PADDING = Inches(0.12)
ARROW_CLEARANCE = Inches(0.06)
RETURN_DROP = Inches(0.75)


def draw_diagram_slide(slide, content: DiagramSlide, sources: list[Source]):
    draw_frame(slide, content, sources)
    count = len(content.steps)
    width = (CONTENT_WIDTH - (count - 1) * STEP_GAP) // count
    lefts = [
        theme.SLIDE_WIDTH - theme.MARGIN - (index + 1) * width - index * STEP_GAP
        for index in range(count)
    ]
    height = STEP_HEIGHT + len(content.returns) * RETURN_DROP
    top = CONTENT_TOP + (CONTENT_BOTTOM - CONTENT_TOP - height) // 2

    for left, step in zip(lefts, content.steps):
        color = theme.accent_color(step.level or content.level)
        _draw_step(slide, (left, top, width, STEP_HEIGHT), step, color)
    for left in lefts[:-1]:
        _draw_arrow_to_next(slide, left, top + STEP_HEIGHT // 2)
    for depth, arrow in enumerate(content.returns, start=1):
        _draw_return(
            slide, arrow.label, top + STEP_HEIGHT, depth * RETURN_DROP,
            start=lefts[arrow.from_step - 1] + width // 3,
            end=lefts[arrow.to_step - 1] + 2 * width // 3,
            color=theme.accent_color(content.level),
        )


def _draw_step(slide, box, step, color):
    left, top, width, height = box
    add_rectangle(slide, box, theme.SURFACE)
    add_rectangle(slide, (left, top, width, Inches(0.08)), color)
    inner_left, inner_width = left + STEP_PADDING, width - 2 * STEP_PADDING
    add_hebrew(
        slide, (inner_left, top + Inches(0.28), inner_width, Inches(0.4)),
        step.name, 15, color, bold=True,
    )
    add_hebrew(
        slide, (inner_left, top + Inches(0.75), inner_width, height - Inches(0.85)), step.detail, 17
    )


def _draw_arrow_to_next(slide, step_left, middle):
    start = (step_left - ARROW_CLEARANCE, middle)
    end = (step_left - STEP_GAP + ARROW_CLEARANCE, middle)
    add_arrow(slide, [start, end], theme.MUTED)


def _draw_return(slide, label, steps_bottom, drop, start, end, color):
    highest, lowest = steps_bottom + ARROW_CLEARANCE, steps_bottom + drop
    add_arrow(slide, [(start, highest), (start, lowest), (end, lowest), (end, highest)], color)
    add_hebrew(
        slide, (start, lowest - Inches(0.34), end - start, Inches(0.3)), label, 14, color,
        alignment=PP_ALIGN.CENTER,
    )
