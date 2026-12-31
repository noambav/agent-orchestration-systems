"""One Round: its folder, and the two tools the agent uses to turn Slides into a checked Deck."""

import json
import shutil

from langchain_core.tools import BaseTool, tool
from pydantic import BaseModel

from deck_generator.building import BuildReport, build_deck, check_outline, read_requirements
from deck_generator.checks.finding import Finding
from deck_generator.checks.grounding import check_code_was_tested, check_sources_were_read
from deck_generator.checks.structure import check_slide_files
from deck_generator.outline.outline import merge_slide_files
from deck_generator.workspace import PathOutsideWorkspace, Workspace


class OutlineCheck(BaseModel):
    """One time the agent assembled its Slides: what it had changed, and what was still wrong."""

    changed_slides: list[str]
    findings: list[Finding]


class RoundReport(BaseModel):
    number: int
    outline_checks: list[OutlineCheck]
    build: BuildReport | None


class Round:
    def __init__(self, workspace: Workspace, run_folder: str, number: int, files_read: list[str]):
        self.number = number
        self.folder = f"{run_folder}/round-{number}"
        self.build: BuildReport | None = None
        self._workspace = workspace
        self._files_read = files_read
        self._slides = workspace.file(f"{self.folder}/slides")
        self._outline_checks: list[OutlineCheck] = []
        self._slides.mkdir(parents=True)
        self._checked_slides: dict[str, str] = {}

    def copy_slides_from(self, previous: "Round"):
        shutil.copytree(previous._slides, self._slides, dirs_exist_ok=True)
        self._checked_slides = self._read_slides()

    @property
    def is_built(self) -> bool:
        """A rejected Outline produces no Deck, so it does not complete the Round."""
        return self.build is not None and self.build.deck is not None

    @property
    def latest_findings(self) -> list[Finding]:
        return self._outline_checks[-1].findings if self._outline_checks else []

    def report(self) -> RoundReport:
        return RoundReport(number=self.number, outline_checks=self._outline_checks, build=self.build)

    def tools(self) -> list[BaseTool]:
        @tool
        def assemble_outline() -> str:
            """Merge the slide files of the current round into outline.json and check it.

            Returns the findings to fix, or says that the outline is ready to build.
            """
            return self._assemble()

        @tool("build_deck")
        def build(outline_path: str, output_name: str) -> str:
            """Build the PowerPoint deck from outline.json and check the saved file.

            outline_path is the path of outline.json in the current round folder.
            output_name is a file name only, ending in .pptx.
            """
            return self._build(outline_path, output_name)

        return [assemble_outline, build]

    def _assemble(self):
        findings = check_slide_files(self._slides)
        if not findings:
            text = json.dumps(merge_slide_files(self._slides), ensure_ascii=False, indent=2)
            self._workspace.file(self._outline_path).write_text(text, "utf-8")
            outline, findings = check_outline(text, *read_requirements(self._workspace))
            if outline:
                findings = [
                    *check_sources_were_read(outline, self._workspace.file("/sources"), self._files_read),
                    *check_code_was_tested(outline, self._workspace.file("/examples")), *findings,
                ]
        slides = self._read_slides()
        changed = [
            name for name in sorted(slides | self._checked_slides)
            if slides.get(name) != self._checked_slides.get(name)
        ]
        self._checked_slides = slides
        self._outline_checks.append(OutlineCheck(changed_slides=changed, findings=findings))
        if findings:
            return f"{len(findings)} findings to fix:\n{list_findings(findings)}"
        return f"No findings. Now call build_deck with outline_path {self._outline_path}"

    def _build(self, outline_path, output_name):
        if self.is_built:
            return "Refused: this round already has its deck. Stop here."
        if f"/{outline_path.lstrip('/')}" != self._outline_path:
            return f"Refused: outline_path must be {self._outline_path}"
        if not self._workspace.file(self._outline_path).exists():
            return "Refused: call assemble_outline first."
        if self.latest_findings:
            return "Refused: fix the findings of assemble_outline, then call it again."
        try:
            self.build = build_deck(self._workspace, outline_path, output_name)
        except (PathOutsideWorkspace, ValueError) as error:
            return f"Refused: {error}"
        return f"status: {self.build.status}\n{list_findings(self.build.findings)}"

    @property
    def _outline_path(self):
        return f"{self.folder}/outline.json"

    def _read_slides(self):
        return {path.name: path.read_text("utf-8") for path in self._slides.glob("*.json")}


def list_findings(findings: list[Finding]) -> str:
    return "\n".join(f"- {finding}" for finding in findings)
