"""Layout for code slides: the code on the left, what goes in and comes out on the right."""

from pptx.util import Inches

from deck_generator.outline.slides import CodeSlide
from deck_generator.outline.sources import Source
from deck_generator.rendering import theme
from deck_generator.rendering.layouts.frame import CONTENT_BOTTOM, CONTENT_TOP, draw_frame
from deck_generator.rendering.shapes import CODE_BOX, add_rectangle
from deck_generator.rendering.text import add_hebrew, add_python

PANEL_WIDTH = Inches(7.9)
PANEL_PADDING = Inches(0.3)
COLUMN_GAP = Inches(0.45)
CAPTION_HEIGHT = Inches(0.36)
ORIGIN_NAMES = {"source": "קוד מהמקור", "adapted": "קוד מותאם מהמקור", "new": "דוגמה חדשה"}


def draw_code_slide(slide, content: CodeSlide, sources: list[Source]):
    draw_frame(slide, content, sources)
    _draw_code_panel(slide, content)
    _draw_facts(slide, content)


def _draw_code_panel(slide, content):
    height = CONTENT_BOTTOM - CONTENT_TOP
    add_rectangle(slide, (theme.MARGIN, CONTENT_TOP, PANEL_WIDTH, height), theme.CODE_BACKGROUND)
    add_python(
        slide,
        (theme.MARGIN + PANEL_PADDING, CONTENT_TOP + PANEL_PADDING,
         PANEL_WIDTH - 2 * PANEL_PADDING, height - 2 * PANEL_PADDING - CAPTION_HEIGHT),
        content.code, 14, name=CODE_BOX,
    )
    caption = ORIGIN_NAMES[content.code_origin]
    if content.depends_on:
        caption += f" | נדרש מקוד קודם: `{content.depends_on}`"
    add_hebrew(
        slide,
        (theme.MARGIN + PANEL_PADDING, CONTENT_BOTTOM - Inches(0.45),
         PANEL_WIDTH - 2 * PANEL_PADDING, Inches(0.28)),
        caption, 14, theme.CODE_MUTED,
    )


def _draw_facts(slide, content):
    left = theme.MARGIN + PANEL_WIDTH + COLUMN_GAP
    width = theme.SLIDE_WIDTH - theme.MARGIN - left
    output_heading = "תוצאה שנמדדה" if content.output_was_measured else "תוצאה צפויה (להמחשה)"
    facts = [
        ("קלט", content.input),
        (output_heading, content.expected_output),
        ("מגבלה", content.limitation),
    ]
    row_height = (CONTENT_BOTTOM - CONTENT_TOP) // len(facts)
    for index, (heading, text) in enumerate(facts):
        top = CONTENT_TOP + index * row_height
        if index:
            add_rectangle(slide, (left, top - Inches(0.14), width, Inches(0.01)), theme.RULE)
        add_hebrew(
            slide, (left, top, width, Inches(0.3)), heading, 14,
            theme.LEVEL_COLORS[content.level], bold=True,
        )
        add_hebrew(slide, (left, top + Inches(0.3), width, row_height - Inches(0.5)), text, 16)
