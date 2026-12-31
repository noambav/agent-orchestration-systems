"""Hebrew (right-to-left) and code (left-to-right) text on a slide."""

import re

from pptx.dml.color import RGBColor
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Pt
from pygments.lexers import PythonLexer
from pygments.token import Comment, Keyword, Name, Number, Operator, String

from deck_generator.rendering import theme

LEFT_TO_RIGHT_MARK = "\u200e"
INLINE_CODE = re.compile(r"`([^`]+)`")

DEFAULT_CODE_COLOR = RGBColor(0xE4, 0xE9, 0xF1)
CODE_COLORS = [
    (Comment, RGBColor(0x8C, 0x9A, 0xB0)),
    (Keyword, RGBColor(0xF2, 0x9E, 0x74)),
    (String, RGBColor(0xA9, 0xD1, 0x8E)),
    (Number, RGBColor(0xE8, 0xC4, 0x7A)),
    (Name.Decorator, RGBColor(0xE8, 0xC4, 0x7A)),
    (Name.Function, RGBColor(0x7F, 0xC4, 0xF0)),
    (Name.Class, RGBColor(0x7F, 0xC4, 0xF0)),
    (Operator.Word, RGBColor(0xF2, 0x9E, 0x74)),
]


def add_hebrew(
    slide, box, text, size, color=theme.INK, bold=False,
    anchor=MSO_ANCHOR.TOP, alignment=PP_ALIGN.RIGHT, name=None,
):
    """Add right-to-left Hebrew text. Words in `backticks` are set in the code font."""
    write_hebrew(_add_text_frame(slide, box, anchor, name), text, size, color, bold, alignment)


def write_hebrew(frame, text, size, color=theme.INK, bold=False, alignment=PP_ALIGN.RIGHT):
    """Write Hebrew into an existing text frame, such as a table cell."""
    for paragraph, line in _paragraphs_for(frame, text):
        paragraph.alignment = alignment
        paragraph.line_spacing = 1.08
        paragraph._p.get_or_add_pPr().set("rtl", "1")
        for part, is_code in _split_inline_code(line):
            font = theme.CODE_FONT if is_code else theme.TEXT_FONT
            _add_run(paragraph, part, font, size, color, bold, "en-US" if is_code else "he-IL")


def plain_text(text):
    """Return `text` exactly as it reads back from a slide."""
    return "\n".join("".join(part for part, _ in _split_inline_code(line)) for line in text.split("\n"))


def add_python(slide, box, code, size, name):
    """Add syntax-coloured Python, left to right, keeping its indentation."""
    frame = _add_text_frame(slide, box, MSO_ANCHOR.TOP, name)
    lines = _colored_lines(code)
    for (paragraph, _), tokens in zip(_paragraphs_for(frame, "\n" * (len(lines) - 1)), lines):
        paragraph.alignment = PP_ALIGN.LEFT
        paragraph.line_spacing = 1.15
        paragraph._p.get_or_add_pPr().set("rtl", "0")
        for text, color in tokens or [(" ", DEFAULT_CODE_COLOR)]:
            _add_run(paragraph, text, theme.CODE_FONT, size, color, False, "en-US")


def add_link(slide, box, text, url, size, color=theme.MUTED):
    """Add a left-to-right link that opens the full address."""
    paragraph = _add_text_frame(slide, box, MSO_ANCHOR.MIDDLE).paragraphs[0]
    paragraph.alignment = PP_ALIGN.LEFT
    _add_run(paragraph, text, theme.TEXT_FONT, size, color, False, "en-US")
    paragraph.runs[0].hyperlink.address = url


def _split_inline_code(line):
    for position, part in enumerate(INLINE_CODE.split(line)):
        is_code = position % 2 == 1
        if is_code:
            # Keeps brackets and dots on the correct side inside a Hebrew sentence.
            part = f"{LEFT_TO_RIGHT_MARK}{part}{LEFT_TO_RIGHT_MARK}"
        if part:
            yield part, is_code


def _add_text_frame(slide, box, anchor, name=None):
    shape = slide.shapes.add_textbox(*box)
    if name:
        shape.name = name
    frame = shape.text_frame
    frame.word_wrap = True
    frame.vertical_anchor = anchor
    frame.margin_left = frame.margin_right = frame.margin_top = frame.margin_bottom = 0
    return frame


def _paragraphs_for(frame, text):
    for index, line in enumerate(text.split("\n")):
        yield (frame.paragraphs[0] if index == 0 else frame.add_paragraph()), line


def _add_run(paragraph, text, font_name, size, color, bold, language):
    run = paragraph.add_run()
    run.text = text
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    run.font.name = font_name
    properties = run._r.get_or_add_rPr()
    properties.set("lang", language)
    # PowerPoint takes the font of Hebrew characters from <a:cs>, not from <a:latin>.
    complex_script = properties.makeelement(
        "{http://schemas.openxmlformats.org/drawingml/2006/main}cs", {"typeface": font_name}
    )
    properties.append(complex_script)


def _colored_lines(code):
    lines = [[]]
    for token_type, value in PythonLexer(stripnl=False, ensurenl=False).get_tokens(code.strip("\n")):
        color = next((c for kind, c in CODE_COLORS if token_type in kind), DEFAULT_CODE_COLOR)
        for index, part in enumerate(value.split("\n")):
            if index:
                lines.append([])
            if part:
                lines[-1].append((part, color))
    return lines
