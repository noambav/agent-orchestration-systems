"""Layout for the sources slide: each title with a link to the exact page."""

from pathlib import PurePosixPath

from pptx.enum.text import MSO_ANCHOR
from pptx.util import Inches

from deck_generator.outline.slides import SourcesSlide
from deck_generator.outline.sources import Source
from deck_generator.rendering import theme
from deck_generator.rendering.layouts.frame import (
    CONTENT_BOTTOM, CONTENT_TOP, CONTENT_WIDTH, draw_frame,
)
from deck_generator.rendering.shapes import add_rectangle
from deck_generator.rendering.text import add_hebrew, add_link

MAX_ROW_HEIGHT = Inches(0.62)
KIND_WIDTH = Inches(1.6)
TITLE_WIDTH = Inches(4.8)
KIND_NAMES = {"course_lab": "מעבדה", "official_docs": "תיעוד רשמי"}


def draw_sources_slide(slide, content: SourcesSlide, sources: list[Source]):
    draw_frame(slide, content, sources=[])
    row_height = min(MAX_ROW_HEIGHT, (CONTENT_BOTTOM - CONTENT_TOP) // len(sources))
    for index, source in enumerate(sources):
        _draw_row(slide, source, CONTENT_TOP + index * row_height, row_height)


def _draw_row(slide, source, top, height):
    kind_left = theme.SLIDE_WIDTH - theme.MARGIN - KIND_WIDTH
    title_left = kind_left - TITLE_WIDTH
    add_rectangle(slide, (theme.MARGIN, top, CONTENT_WIDTH, Inches(0.01)), theme.RULE)
    add_hebrew(
        slide, (kind_left, top, KIND_WIDTH, height), KIND_NAMES[source.kind], 14,
        theme.MUTED, anchor=MSO_ANCHOR.MIDDLE,
    )
    add_hebrew(
        slide, (title_left, top, TITLE_WIDTH, height), source.title, 16,
        bold=True, anchor=MSO_ANCHOR.MIDDLE,
    )
    add_link(
        slide, (theme.MARGIN, top, title_left - theme.MARGIN, height),
        _short_address(source.url), str(source.url), 14,
    )


def _short_address(url):
    page = PurePosixPath(url.path or "/")
    if len(page.parts) <= 2:
        return f"{url.host}{page}"
    return f"{url.host}/…/{page.name}"
