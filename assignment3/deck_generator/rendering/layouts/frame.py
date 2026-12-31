"""The parts every content slide shares: title, citation, slide number and Level marker."""

from pptx.enum.text import MSO_ANCHOR
from pptx.util import Inches, Pt

from deck_generator.outline.slides import ContentSlide, Level
from deck_generator.outline.sources import Source
from deck_generator.rendering import theme
from deck_generator.rendering.shapes import TITLE_BOX, add_rectangle
from deck_generator.rendering.text import add_hebrew

CONTENT_WIDTH = theme.SLIDE_WIDTH - 2 * theme.MARGIN
CONTENT_TOP = Inches(2.0)
CONTENT_BOTTOM = Inches(6.6)


def draw_frame(slide, content: ContentSlide, sources: list[Source]):
    """Draw everything around the body of a content slide."""
    _draw_title(slide, content.title, content.explanation)
    if sources:
        _draw_citation(slide, sources)
    _draw_level_progress(slide, content.level)


def draw_slide_number(slide, number):
    box = slide.shapes.add_textbox(theme.MARGIN, Inches(0.17), Inches(0.6), Inches(0.3))
    box.text_frame.margin_left = 0
    run = box.text_frame.paragraphs[0].add_run()
    run.text = str(number)
    run.font.size, run.font.name, run.font.color.rgb = Pt(12), theme.TEXT_FONT, theme.MUTED


def _draw_title(slide, title, explanation):
    add_hebrew(
        slide, (theme.MARGIN, Inches(0.5), CONTENT_WIDTH, Inches(0.65)),
        title, 32, bold=True, anchor=MSO_ANCHOR.MIDDLE, name=TITLE_BOX,
    )
    add_hebrew(
        slide, (theme.MARGIN, Inches(1.2), CONTENT_WIDTH, Inches(0.45)),
        explanation, 18, theme.MUTED, anchor=MSO_ANCHOR.MIDDLE,
    )


def _draw_citation(slide, sources):
    left = theme.MARGIN + Inches(0.8)
    add_hebrew(
        slide, (left, Inches(0.2), CONTENT_WIDTH - Inches(0.8), Inches(0.25)),
        "מקורות: " + " | ".join(source.title for source in sources), 11, theme.MUTED,
    )


def _draw_level_progress(slide, current):
    """Show the four Levels along the bottom, first on the right, with the current one marked."""
    gap = Inches(0.12)
    width = (CONTENT_WIDTH - 3 * gap) // 4
    for index, level in enumerate(Level):
        left = theme.SLIDE_WIDTH - theme.MARGIN - (index + 1) * width - index * gap
        is_current = level == current
        color = theme.LEVEL_COLORS[level] if is_current else theme.RULE
        add_rectangle(slide, (left, Inches(6.88), width, Inches(0.06)), color)
        add_hebrew(
            slide, (left, Inches(6.98), width, Inches(0.28)), theme.LEVEL_NAMES[level], 12,
            color if is_current else theme.MUTED, bold=is_current,
        )
