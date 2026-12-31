"""The Sources that Slides may cite."""

from datetime import date
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, HttpUrl


class Source(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str = Field(min_length=1)
    title: str = Field(min_length=1)
    url: HttpUrl
    kind: Literal["course_lab", "official_docs"]
    checked_on: date
