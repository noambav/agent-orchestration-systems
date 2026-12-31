"""Does the Outline teach everything the assignment requires?"""

from collections import Counter

from deck_generator.checks.finding import Finding
from deck_generator.outline.brief import Brief
from deck_generator.outline.outline import Outline
from deck_generator.outline.slides import ContentSlide, Level

SLIDES_PER_LEVEL = 3
# Slides every Level must have, named "<level>-<part>", with the Slide Type each needs.
LEVEL_PARTS = {"mechanism": None, "example": "code", "use": "explanation"}
USE_HEADINGS = ["מה מקבלים", "מה נשמר", "באחריות המפתח", "מתי מתאים"]
REQUIRED_TYPES = {
    "title": "an opening slide",
    "diagram": "an architecture diagram",
    "comparison": "a comparison table of the Levels",
    "sources": "a sources slide",
}


def check_coverage(outline: Outline, brief: Brief) -> list[Finding]:
    return [
        *_check_slide_count(outline, brief.slide_count),
        *_check_unique_ids(outline),
        *_check_levels(outline),
        *_check_required_types(outline),
        *_check_must_show(outline, brief),
    ]


def _check_slide_count(outline, required):
    count = len(outline.slides)
    if count != required:
        yield _finding(f"{count} slides; the brief asks for {required}")


def _check_unique_ids(outline):
    for slide_id, uses in Counter(slide.id for slide in outline.slides).items():
        if uses > 1:
            yield _finding(f"the id '{slide_id}' is used by {uses} slides")


def _check_levels(outline):
    content = [slide for slide in outline.slides if isinstance(slide, ContentSlide)]
    for level in Level:
        slides = [slide for slide in content if slide.level == level]
        if len(slides) < SLIDES_PER_LEVEL:
            yield _finding(
                f"level '{level}' has {len(slides)} content slides; at least {SLIDES_PER_LEVEL} are required"
            )
        by_id = {slide.id: slide for slide in slides}
        for part, slide_type in LEVEL_PARTS.items():
            slide_id = f"{level}-{part}"
            if slide_id not in by_id:
                yield _finding(f"level '{level}' has no slide with the id '{slide_id}'")
            elif slide_type and by_id[slide_id].type != slide_type:
                yield _finding(f"the slide '{slide_id}' must have the type '{slide_type}'")
            elif part == "use" and [point.heading for point in by_id[slide_id].points] != USE_HEADINGS:
                yield _finding(f"the slide '{slide_id}' must have the headings: {', '.join(USE_HEADINGS)}")


def _check_required_types(outline):
    present = {slide.type for slide in outline.slides}
    for slide_type, meaning in REQUIRED_TYPES.items():
        if slide_type not in present:
            yield _finding(f"there is no '{slide_type}' slide ({meaning})")


def _check_must_show(outline, brief):
    displayed = [str(slide.model_dump(exclude={"id", "notes", "sources"})) for slide in outline.slides]
    for item in brief.must_show:
        if not any(all(name in text for name in item.names) for text in displayed):
            yield _finding(
                f"the brief says the deck must show '{item.topic}'; no single slide displays "
                f"{', '.join(item.names)} (speaker notes do not count)"
            )


def _finding(message):
    return Finding(check="coverage", message=message)
