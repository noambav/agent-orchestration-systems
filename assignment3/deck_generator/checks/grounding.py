"""Does the Outline rely only on material the agent opened and code that was tested?"""

from pathlib import Path

from deck_generator.checks.finding import Finding
from deck_generator.outline.outline import Outline
from deck_generator.outline.slides import CodeSlide


def check_sources_were_read(outline: Outline, sheets: Path, files_read: list[str]) -> list[Finding]:
    """`sheets` holds one fact sheet per Source; `files_read` are paths from the workspace root."""
    cited = {source_id for slide in outline.slides for source_id in slide.sources}
    return [
        Finding(
            check="grounding",
            message=f"'{source_id}' is cited but /sources/{source_id}.md was not read; "
                    "read it and correct the slides that cite it",
        )
        for source_id in sorted(cited)
        if (sheets / f"{source_id}.md").exists() and f"/sources/{source_id}.md" not in files_read
    ]


def check_code_was_tested(outline: Outline, examples: Path) -> list[Finding]:
    tested = {path.read_text("utf-8").strip() for path in examples.glob("*.py")}
    return [
        Finding(
            check="grounding", slide_id=slide.id,
            message="the code is not an exact copy of a tested file in /examples; copy the file again",
        )
        for slide in outline.slides
        if isinstance(slide, CodeSlide) and slide.code.strip() not in tested
    ]
