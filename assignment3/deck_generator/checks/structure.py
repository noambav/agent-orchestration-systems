"""Does the data have the fields every Slide Type requires?"""

import json
from pathlib import Path

from pydantic import ValidationError

from deck_generator.checks.finding import Finding
from deck_generator.outline.outline import Outline


def parse_outline(text: str) -> tuple[Outline | None, list[Finding]]:
    """Return the Outline, or None and the reasons it could not be read."""
    try:
        data = json.loads(text)
    except json.JSONDecodeError as error:
        return None, [Finding(check="structure", message=f"not valid JSON: {error}")]
    try:
        return Outline.model_validate(data), []
    except ValidationError as error:
        return None, [_finding(problem, data) for problem in error.errors()]


def check_slide_files(folder: Path) -> list[Finding]:
    """Report every slide file that is not valid JSON, which would prevent merging them."""
    findings = []
    for path in sorted(folder.glob("*.json")):
        try:
            json.loads(path.read_text("utf-8"))
        except json.JSONDecodeError as error:
            findings.append(Finding(check="structure", message=f"{path.name} is not valid JSON: {error}"))
    return findings


def _finding(problem, data):
    location = problem["loc"]
    slide_id = None
    if len(location) > 1 and location[0] == "slides":
        slide = data["slides"][location[1]]
        name = slide.get("id") if isinstance(slide, dict) else None
        slide_id = str(name or f"number {location[1] + 1}")
        # What follows the slide's position is its type, which the reader does not need.
        location = location[3:]
    field = ".".join(str(part) for part in location)
    return Finding(
        check="structure", slide_id=slide_id,
        message=f"{field}: {problem['msg']}" if field else problem["msg"],
    )
