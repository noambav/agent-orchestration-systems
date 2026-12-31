"""Is the content of every Slide complete and usable?"""

import ast
import re
import unicodedata

from deck_generator.checks.finding import Finding
from deck_generator.outline.outline import Outline
from deck_generator.outline.slides import CodeSlide, ContentSlide
from deck_generator.outline.sources import Source

NOTES_WORDS = range(20, 61)
PLACEHOLDER = re.compile(r"\b(TODO|TBD|FIXME|XXX|lorem ipsum|placeholder)\b", re.IGNORECASE)
HEBREW = re.compile(r"[\u05d0-\u05ea]")
INLINE_CODE = re.compile(r"`[^`]*`")
CODE_SYMBOLS = re.compile(r"[{}\[\]=]|\(\)")
# Fields that are not Hebrew sentences on the slide.
NOT_PROSE = {"id", "type", "level", "sources", "notes", "code", "code_origin", "depends_on"}
WEB_ADDRESS = re.compile(r"https?://\S+")


def check_integrity(outline: Outline, sources: list[Source]) -> list[Finding]:
    known_sources = {source.id for source in sources}
    findings = []
    for slide in outline.slides:
        problems = [
            *_unknown_sources(slide, known_sources), *_placeholders(slide), *_foreign_letters(slide),
            *_code_mixed_with_hebrew(slide),
        ]
        if isinstance(slide, ContentSlide):
            problems += _notes_length(slide)
        if isinstance(slide, CodeSlide):
            problems += _syntax_error(slide)
        findings += [Finding(check="integrity", slide_id=slide.id, message=p) for p in problems]
    return findings


def _unknown_sources(slide, known_sources):
    for source_id in slide.sources:
        if source_id not in known_sources:
            yield f"cites source '{source_id}', which is not in the sources list"


def _placeholders(slide):
    for text in _texts(slide.model_dump()):
        if found := PLACEHOLDER.search(text):
            yield f"still contains the placeholder '{found.group()}'"


def _foreign_letters(slide):
    """Models sometimes put a similar Arabic or Cyrillic letter inside a Hebrew word."""
    for text in _texts(slide.model_dump()):
        for word in text.split():
            if any(c.isalpha() and not unicodedata.name(c, "").startswith(("HEBREW", "LATIN")) for c in word):
                yield f"the word '{word}' has a letter that is neither Hebrew nor English; retype it"


def _code_mixed_with_hebrew(slide):
    """In a right-to-left line, brackets and quotes change places unless they are marked as code."""
    for text in _texts(slide.model_dump(exclude=NOT_PROSE)):
        if CODE_SYMBOLS.search(INLINE_CODE.sub("code", text)):
            yield f'"{text}" has code outside backticks; put it in backticks or describe it in words'
        if any(HEBREW.search(code) for code in INLINE_CODE.findall(text)):
            yield f'"{text}" has Hebrew inside code, which is shown out of order; describe it in words'


def _notes_length(slide):
    # Web addresses do not explain anything, so they do not count as words.
    words = len(WEB_ADDRESS.sub("", slide.notes).split())
    if words not in NOTES_WORDS:
        yield f"notes have {words} words; {NOTES_WORDS.start} to {NOTES_WORDS.stop - 1} are required"


def _syntax_error(slide):
    try:
        ast.parse(slide.code)
    except SyntaxError as error:
        yield f"code does not parse: {error.msg} (line {error.lineno})"


def _texts(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for item in value.values():
            yield from _texts(item)
    elif isinstance(value, list):
        for item in value:
            yield from _texts(item)
