"""Does the saved Deck contain what the Outline says?"""

from deck_generator.checks.finding import Finding
from deck_generator.outline.outline import Outline
from deck_generator.rendering.shapes import TITLE_BOX
from deck_generator.rendering.text import plain_text


def check_file_match(outline: Outline, deck) -> list[Finding]:
    drawn = list(deck.slides)
    if len(drawn) != len(outline.slides):
        message = f"the file has {len(drawn)} slides and the outline has {len(outline.slides)}"
        return [Finding(check="file_match", message=message)]
    findings = []
    for content, slide in zip(outline.slides, drawn):
        titles = [shape.text_frame.text for shape in slide.shapes if shape.name == TITLE_BOX]
        if titles != [plain_text(content.title)]:
            findings.append(_finding(content, f"the title in the file is {titles}"))
        notes = slide.notes_slide.notes_text_frame.text if slide.has_notes_slide else ""
        if notes != content.notes:
            findings.append(_finding(content, "the speaker notes in the file differ from the outline"))
    return findings


def _finding(content, message):
    return Finding(check="file_match", slide_id=content.id, message=message)
