"""The Brief: what a Deck is asked to be."""

from pathlib import Path
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field

Text = Annotated[str, Field(min_length=1)]


class _Requirements(BaseModel):
    model_config = ConfigDict(extra="forbid")


class SharedScenario(_Requirements):
    description: Text
    question: Text
    correct_answer: Text
    data_file: Text
    tool_name: Text
    extension_for_agent_harness: Text


class MustShow(_Requirements):
    """Something the Deck has to show. One Slide must display all the names together."""

    topic: Text
    names: list[Text] = Field(min_length=1)


class Brief(_Requirements):
    audience: Text
    goals: list[Text] = Field(min_length=1)
    language: Literal["he"]
    slide_count: int = Field(ge=20, le=24, description="The range the assignment allows")
    shared_scenario: SharedScenario
    must_show: list[MustShow]
    examples: Text
    allowed_sources: list[Text] = Field(min_length=1)


def read_brief(path: Path) -> Brief:
    return Brief.model_validate_json(path.read_bytes())
