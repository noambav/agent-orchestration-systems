"""The Outline: the complete content of every Slide in one Deck."""

import json
from pathlib import Path
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, TypeAdapter

from deck_generator.outline.slides import (
    CodeSlide, ComparisonSlide, DiagramSlide, ExplanationSlide, SourcesSlide, TitleSlide,
)
from deck_generator.outline.sources import Source

AnySlide = Annotated[
    TitleSlide | ExplanationSlide | CodeSlide | ComparisonSlide | DiagramSlide | SourcesSlide,
    Field(discriminator="type"),
]


class Outline(BaseModel):
    model_config = ConfigDict(extra="forbid")

    slides: list[AnySlide]


def merge_slide_files(folder: Path) -> dict:
    """Combine one JSON file per Slide, in file-name order, into unvalidated Outline data."""
    return {"slides": [json.loads(path.read_text("utf-8")) for path in sorted(folder.glob("*.json"))]}


def read_sources(path: Path) -> list[Source]:
    return TypeAdapter(list[Source]).validate_json(path.read_bytes())
