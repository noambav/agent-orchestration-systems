"""Layout for comparison slides: an editable PowerPoint table that reads right to left."""

from pptx.enum.text import MSO_ANCHOR
from pptx.oxml.ns import qn
from pptx.util import Inches

from deck_generator.outline.slides import ComparisonSlide
from deck_generator.outline.sources import Source
from deck_generator.rendering import theme
from deck_generator.rendering.layouts.frame import (
    CONTENT_BOTTOM, CONTENT_TOP, CONTENT_WIDTH, draw_frame,
)
from deck_generator.rendering.text import write_hebrew

ASPECT_WIDTH = Inches(2.0)
HEADER_HEIGHT = Inches(0.6)


def draw_comparison_slide(slide, content: ComparisonSlide, sources: list[Source]):
    draw_frame(slide, content, sources)
    # LibreOffice ignores a table's right-to-left setting, so the columns are placed in reverse.
    aspect_column = len(content.columns)
    table = _add_plain_table(slide, len(content.rows) + 1, len(content.columns) + 1)

    table.columns[aspect_column].width = ASPECT_WIDTH
    table.rows[0].height = HEADER_HEIGHT
    _fill(table.cell(0, aspect_column), theme.PAPER)
    for distance, column in enumerate(content.columns, start=1):
        position = aspect_column - distance
        table.columns[position].width = (CONTENT_WIDTH - ASPECT_WIDTH) // len(content.columns)
        _fill(table.cell(0, position), theme.accent_color(column.level))
        _write(table.cell(0, position), column.heading, 16, theme.PAPER, bold=True)

    for number, row in enumerate(content.rows, start=1):
        table.rows[number].height = (CONTENT_BOTTOM - CONTENT_TOP - HEADER_HEIGHT) // len(content.rows)
        background = theme.SURFACE if number % 2 else theme.PAPER
        _fill(table.cell(number, aspect_column), background)
        _write(table.cell(number, aspect_column), row.aspect, 16, bold=True)
        for distance, text in enumerate(row.cells, start=1):
            _fill(table.cell(number, aspect_column - distance), background)
            _write(table.cell(number, aspect_column - distance), text, 16)


def _add_plain_table(slide, rows, columns):
    box = (theme.MARGIN, CONTENT_TOP, CONTENT_WIDTH, CONTENT_BOTTOM - CONTENT_TOP)
    table = slide.shapes.add_table(rows, columns, *box).table
    properties = table._tbl.tblPr
    # Drop the default blue style; every cell sets its own colours.
    properties.attrib.clear()
    properties.remove(properties.find(qn("a:tableStyleId")))
    for cell in table.iter_cells():
        _remove_borders(cell)
    return table


def _remove_borders(cell):
    properties = cell._tc.get_or_add_tcPr()
    for side in ("a:lnL", "a:lnR", "a:lnT", "a:lnB"):
        border = properties.makeelement(qn(side), {"w": "0"})
        border.append(border.makeelement(qn("a:noFill"), {}))
        properties.append(border)


def _fill(cell, color):
    cell.fill.solid()
    cell.fill.fore_color.rgb = color


def _write(cell, text, size, color=theme.INK, bold=False):
    cell.vertical_anchor = MSO_ANCHOR.MIDDLE
    write_hebrew(cell.text_frame, text, size, color, bold)
