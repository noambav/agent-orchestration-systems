"""Turns an Outline file into a checked Deck file, without any model."""

from pathlib import Path
from typing import Literal

from pptx import Presentation
from pydantic import BaseModel

from deck_generator.checks.coverage import check_coverage
from deck_generator.checks.file_match import check_file_match
from deck_generator.checks.finding import Finding
from deck_generator.checks.integrity import check_integrity
from deck_generator.checks.readability import check_readability
from deck_generator.checks.structure import parse_outline
from deck_generator.outline.brief import Brief, read_brief
from deck_generator.outline.outline import Outline, read_sources
from deck_generator.outline.sources import Source
from deck_generator.rendering.deck import draw_deck
from deck_generator.workspace import Workspace


class BuildReport(BaseModel):
    """`rejected` means the Outline broke a Check, so no Deck was written."""

    status: Literal["passed", "failed", "rejected"]
    outline: str
    deck: str | None = None
    slide_count: int = 0
    findings: list[Finding] = []


def read_requirements(workspace: Workspace) -> tuple[Brief, list[Source]]:
    """Return the Brief and the Sources it allows."""
    brief = read_brief(workspace.brief_path)
    sources = read_sources(workspace.sources_path)
    return brief, [source for source in sources if source.id in brief.allowed_sources]


def check_outline(
    text: str, brief: Brief, sources: list[Source]
) -> tuple[Outline | None, list[Finding]]:
    """Run every Check that does not need a saved Deck."""
    outline, findings = parse_outline(text)
    if outline is None:
        return None, findings
    findings = [*check_coverage(outline, brief), *check_integrity(outline, sources)]
    if _cites_only(outline, sources):
        # A trial drawing in memory shows whether the text fits before a Round is spent on it.
        findings += check_readability(outline, draw_deck(outline.slides, sources))
    return outline, findings


def build_deck(workspace: Workspace, outline_path: str, output_name: str) -> BuildReport:
    """Build one Deck next to its Outline, then reopen the saved file and check it."""
    outline_file = workspace.file(outline_path)
    deck_file = workspace.sibling(outline_file, output_name)
    if deck_file.suffix != ".pptx":
        raise ValueError(f"'{output_name}' must end in .pptx")
    if deck_file.exists():
        raise FileExistsError(f"'{output_name}' already exists; every Round needs its own folder")

    brief, sources = read_requirements(workspace)
    outline, findings = check_outline(outline_file.read_text("utf-8"), brief, sources)
    if outline is None or findings:
        report = BuildReport(status="rejected", outline=outline_path, findings=findings)
    else:
        draw_deck(outline.slides, sources).save(deck_file)
        report = _check_saved_deck(workspace, outline, outline_path, deck_file)
    report_file = workspace.sibling(outline_file, f"{deck_file.stem}-report.json")
    report_file.write_text(report.model_dump_json(indent=2), "utf-8")
    return report


def _check_saved_deck(workspace, outline, outline_path, deck_file: Path):
    saved = Presentation(deck_file)
    findings = [*check_file_match(outline, saved), *check_readability(outline, saved)]
    return BuildReport(
        status="failed" if findings else "passed",
        outline=outline_path,
        deck=f"/{deck_file.relative_to(workspace.root)}",
        slide_count=len(saved.slides),
        findings=findings,
    )


def _cites_only(outline, sources):
    known = {source.id for source in sources}
    return all(source_id in known for slide in outline.slides for source_id in slide.sources)
