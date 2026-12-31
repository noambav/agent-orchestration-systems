"""Can every Slide be read: right direction, large enough, and nothing cut off?"""

import re
from typing import NamedTuple

from pptx.enum.text import PP_ALIGN
from pptx.util import Pt

from deck_generator.checks.finding import Finding
from deck_generator.outline.outline import Outline
from deck_generator.rendering import theme
from deck_generator.rendering.layouts.frame import CONTENT_BOTTOM, CONTENT_TOP
from deck_generator.rendering.shapes import CODE_BOX
from deck_generator.rendering.text_fit import paragraph_height, paragraph_lines, widest_word

MIN_FONT_SIZE = 11
MIN_CONTENT_FONT_SIZE = 14
HEBREW = re.compile(r"[\u05d0-\u05ea]")


class _TextArea(NamedTuple):
    """A text box or table cell, with its usable size in points."""

    frame: object
    width: float
    height: float
    is_code: bool
    is_content: bool


def check_readability(outline: Outline, deck) -> list[Finding]:
    findings = []
    for content, slide in zip(outline.slides, deck.slides):
        problems = [*_out_of_bounds(slide, deck)]
        areas = list(_text_areas(slide))
        if content.type == "code" and not any(area.is_code for area in areas):
            problems.append("the code is missing from the slide")
        for area in areas:
            problems += [*_font_sizes(area), *_overflow(area)]
            problems += _code_format(area) if area.is_code else _hebrew_direction(area)
        findings += [Finding(check="readability", slide_id=content.id, message=p) for p in problems]
    return findings


def _text_areas(slide):
    for shape in slide.shapes:
        if shape.has_text_frame and shape.text_frame.text:
            is_content = shape.top >= CONTENT_TOP and shape.top + shape.height <= CONTENT_BOTTOM
            yield _area(shape.text_frame, shape.width, shape.height, shape.name == CODE_BOX, is_content)
        elif shape.has_table:
            yield from _table_cells(shape.table)


def _table_cells(table):
    for row in table.rows:
        for column, cell in zip(table.columns, row.cells):
            if cell.text_frame.text:
                yield _area(cell, column.width, row.height, is_code=False, is_content=True)


def _area(container, width, height, is_code, is_content):
    """`container` holds the margins: a text frame, or a table cell."""
    return _TextArea(
        frame=getattr(container, "text_frame", container),
        width=(width - container.margin_left - container.margin_right) / Pt(1),
        height=(height - container.margin_top - container.margin_bottom) / Pt(1),
        is_code=is_code,
        is_content=is_content,
    )


def _out_of_bounds(slide, deck):
    for shape in slide.shapes:
        inside = (
            shape.left >= 0 and shape.top >= 0
            and shape.left + shape.width <= deck.slide_width
            and shape.top + shape.height <= deck.slide_height
        )
        if not inside:
            yield f"'{shape.name}' extends beyond the edge of the slide"


def _font_sizes(area):
    minimum = MIN_CONTENT_FONT_SIZE if area.is_content else MIN_FONT_SIZE
    sizes = {run.font.size.pt for paragraph in area.frame.paragraphs for run in paragraph.runs}
    if sizes and min(sizes) < minimum:
        yield f"{_quote(area)} is set at {min(sizes):g} pt; the minimum is {minimum}"


def _overflow(area):
    paragraphs = area.frame.paragraphs
    if any(widest_word(paragraph) > area.width for paragraph in paragraphs):
        yield f"{_quote(area)} has a word or code expression wider than its box; shorten it"
    needed = sum(paragraph_height(paragraph, area.width) for paragraph in paragraphs)
    if needed > area.height:
        excess = round(100 * (1 - area.height / needed))
        yield f"{_quote(area)} does not fit in its box; shorten it by about {max(excess, 5)}%"


def _code_format(area):
    for number, paragraph in enumerate(area.frame.paragraphs, start=1):
        if paragraph._p.pPr.get("rtl") != "0" or paragraph.alignment != PP_ALIGN.LEFT:
            yield f"code line {number} is not left to right"
        if any(run.font.name != theme.CODE_FONT for run in paragraph.runs):
            yield f"code line {number} is not in the code font"
        if paragraph_lines(paragraph, area.width) > 1:
            yield f"code line {number} is too long and wraps; break it into shorter lines"


def _hebrew_direction(area):
    for paragraph in area.frame.paragraphs:
        if not HEBREW.search("".join(run.text for run in paragraph.runs)):
            continue
        if paragraph._p.pPr.get("rtl") != "1" or paragraph.alignment == PP_ALIGN.LEFT:
            yield f"{_quote(area)} is Hebrew but is not set right to left"


def _quote(area):
    text = area.frame.text.replace("\n", " ")
    return f'"{text[:40]}…"' if len(text) > 40 else f'"{text}"'
