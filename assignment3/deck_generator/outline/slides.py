"""The content a Slide must hold, by Slide Type."""

from enum import StrEnum
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

Text = Annotated[str, Field(min_length=1)]


class Level(StrEnum):
    BUILDING_BLOCKS = "building_blocks"
    ORCHESTRATION = "orchestration"
    AGENT = "agent"
    AGENT_HARNESS = "agent_harness"


class _Content(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Slide(_Content):
    id: Text
    title: Text
    notes: Text
    sources: list[Text] = Field(min_length=1, description="IDs of the Sources this Slide cites")


class TitleSlide(Slide):
    type: Literal["title"] = "title"
    subtitle: Text


class ContentSlide(Slide):
    level: Level | None = Field(default=None, description="None when the Slide is about all Levels")
    explanation: Text = Field(description="One sentence shown under the title")


class CodeSlide(ContentSlide):
    type: Literal["code"] = "code"
    level: Level
    code: Text
    code_origin: Literal["source", "adapted", "new"] = Field(
        description="Copied from a cited Source, adapted from one, or written for this Deck"
    )
    depends_on: Text | None = Field(
        default=None, description="Earlier code this example needs in order to run"
    )
    input: Text
    expected_output: Text
    output_was_measured: bool = Field(
        description="True if the output came from a real run, False if it is an illustration"
    )
    limitation: Text


class Point(_Content):
    heading: Text
    text: Text


class ExplanationSlide(ContentSlide):
    type: Literal["explanation"] = "explanation"
    points: list[Point] = Field(min_length=2, max_length=4)


class ComparisonColumn(_Content):
    heading: Text
    level: Level | None = None


class ComparisonRow(_Content):
    aspect: Text
    cells: list[Text]


class ComparisonSlide(ContentSlide):
    type: Literal["comparison"] = "comparison"
    columns: list[ComparisonColumn] = Field(min_length=2, max_length=4)
    rows: list[ComparisonRow] = Field(min_length=2, max_length=5)

    @model_validator(mode="after")
    def every_row_fills_every_column(self):
        for row in self.rows:
            if len(row.cells) != len(self.columns):
                raise ValueError(
                    f"row '{row.aspect}' has {len(row.cells)} cells for {len(self.columns)} columns"
                )
        return self


class Step(_Content):
    name: Text
    detail: Text
    level: Level | None = None


class ReturnArrow(_Content):
    """An arrow from a step back to an earlier one, counting steps from 1."""

    from_step: int = Field(ge=1)
    to_step: int = Field(ge=1)
    label: Text


class DiagramSlide(ContentSlide):
    type: Literal["diagram"] = "diagram"
    steps: list[Step] = Field(min_length=3, max_length=5)
    returns: list[ReturnArrow] = Field(default_factory=list, max_length=2)

    @model_validator(mode="after")
    def returns_point_to_earlier_steps(self):
        for arrow in self.returns:
            if not arrow.to_step < arrow.from_step <= len(self.steps):
                raise ValueError(
                    f"return arrow {arrow.from_step} -> {arrow.to_step} must go back to an earlier step"
                )
        return self


class SourcesSlide(ContentSlide):
    type: Literal["sources"] = "sources"
