"""Plain coloured shapes and arrows, and the names by which text boxes are found again."""

from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn
from pptx.util import Pt

TITLE_BOX = "slide title"
CODE_BOX = "python code"


def add_rectangle(slide, box, fill):
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, *box)
    _remove_default_style(shape)
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    shape.line.fill.background()
    return shape


def add_arrow(slide, points, color):
    """Draw a line through the points, with an arrowhead at the last one."""
    start, *rest = points
    path = slide.shapes.build_freeform(*start, scale=1.0)
    path.add_line_segments(rest, close=False)
    shape = path.convert_to_shape()
    _remove_default_style(shape)
    shape.fill.background()
    shape.line.color.rgb = color
    shape.line.width = Pt(1.75)
    outline = shape._element.spPr.find(qn("a:ln"))
    outline.append(outline.makeelement(qn("a:tailEnd"), {"type": "triangle"}))
    return shape


def _remove_default_style(shape):
    # The default style adds a shadow and an outline.
    shape._element.remove(shape._element.find(qn("p:style")))
