"""Layout for the opening slide: the four Levels drawn as rising steps."""

from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches

from deck_generator.outline.slides import Level, TitleSlide
from deck_generator.outline.sources import Source
from deck_generator.rendering import theme
from deck_generator.rendering.shapes import TITLE_BOX, add_rectangle
from deck_generator.rendering.text import add_hebrew

STEP_RISE = Inches(0.62)


def draw_title_slide(slide, content: TitleSlide, sources: list[Source]):
    width = theme.SLIDE_WIDTH - 2 * theme.MARGIN
    add_hebrew(
        slide, (theme.MARGIN, Inches(0.4), width, Inches(1.9)),
        content.title, 48, bold=True, anchor=MSO_ANCHOR.BOTTOM, name=TITLE_BOX,
    )
    add_hebrew(slide, (theme.MARGIN, Inches(2.5), width, Inches(0.9)), content.subtitle, 22, theme.MUTED)
    _draw_rising_levels(slide)


def _draw_rising_levels(slide):
    width = theme.SLIDE_WIDTH // len(Level)
    for index, level in enumerate(Level):
        height = Inches(1.0) + index * STEP_RISE
        left, top = theme.SLIDE_WIDTH - (index + 1) * width, theme.SLIDE_HEIGHT - height
        add_rectangle(slide, (left, top, width, height), theme.LEVEL_COLORS[level])
        add_hebrew(
            slide, (left, top + Inches(0.25), width, Inches(0.5)), theme.LEVEL_NAMES[level], 20,
            theme.PAPER, bold=True, alignment=PP_ALIGN.CENTER,
        )
