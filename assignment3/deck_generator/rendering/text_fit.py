"""Estimates how many lines a text needs, since PowerPoint does not report overflow."""

import json
from pathlib import Path

from deck_generator.rendering import theme
from deck_generator.rendering.text import LEFT_TO_RIGHT_MARK

# Character widths as shares of the font size, measured on Liberation Sans, which is
# designed to have the same widths as Arial.
TEXT_WIDTHS = json.loads(Path(__file__).with_name("text_widths.json").read_text("utf-8"))
UNKNOWN_CHARACTER = 0.7
CODE_CHARACTER = 0.6
SAFETY_MARGIN = 1.03
FONT_LINE_HEIGHT = 1.15


def character_width(character: str, font: str, size: float, bold: bool) -> float:
    if character == LEFT_TO_RIGHT_MARK:
        return 0
    if font == theme.CODE_FONT:
        return CODE_CHARACTER * size
    widths = TEXT_WIDTHS["bold" if bold else "regular"]
    return widths.get(character, UNKNOWN_CHARACTER) * size * SAFETY_MARGIN


def paragraph_lines(paragraph, width: float) -> int:
    """Count the lines a paragraph takes when wrapped at `width` points."""
    lines, used = 1, 0.0
    for word in _word_widths(paragraph):
        if used and used + word.width > width:
            lines, used = lines + 1, 0.0
        used += word.width + word.space_after
    return lines


def widest_word(paragraph) -> float:
    return max((word.width for word in _word_widths(paragraph)), default=0)


def paragraph_height(paragraph, width: float) -> float:
    size = max((run.font.size.pt for run in paragraph.runs), default=0)
    return paragraph_lines(paragraph, width) * size * FONT_LINE_HEIGHT * (paragraph.line_spacing or 1)


class _Word:
    def __init__(self):
        self.width = 0.0
        self.space_after = 0.0


def _word_widths(paragraph):
    word = _Word()
    for run in paragraph.runs:
        for character in run.text:
            width = character_width(character, run.font.name, run.font.size.pt, bool(run.font.bold))
            if character == " ":
                word.space_after += width
                continue
            if word.space_after:
                yield word
                word = _Word()
            word.width += width
    if word.width:
        yield word
