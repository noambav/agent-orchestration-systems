"""What a Check reports."""

from pydantic import BaseModel


class Finding(BaseModel):
    check: str
    message: str
    slide_id: str | None = None

    def __str__(self):
        where = f" slide '{self.slide_id}'" if self.slide_id else ""
        return f"[{self.check}]{where}: {self.message}"
