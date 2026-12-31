"""Records every model call and tool call of a Run, and stops the Run at its limits."""

import json
import threading
import time
from datetime import UTC, datetime
from pathlib import Path

from langchain_core.callbacks import BaseCallbackHandler
from pydantic import BaseModel

LONGEST_TEXT = 1500


class RunLimits(BaseModel):
    model_calls: int = 150
    minutes: float = 30


class RunLimitReached(RuntimeError):
    """The Run used all the model calls or all the time it was allowed."""


class RunLog(BaseCallbackHandler):
    """Being a callback, it also sees calls made inside the libraries, such as summarization."""

    raise_error = True  # Without this LangChain would log RunLimitReached and carry on.

    def __init__(self, path: Path, limits: RunLimits):
        self.model_calls = 0
        self.input_tokens = 0
        self.output_tokens = 0
        self.files_read: list[str] = []
        self._path = path
        self._limits = limits
        self._deadline = time.monotonic() + limits.minutes * 60
        self._lock = threading.Lock()  # Tools of one model reply run in parallel.

    def record(self, event: str, **details):
        line = {"time": datetime.now(UTC).isoformat(timespec="seconds"), "event": event, **details}
        with self._lock, self._path.open("a", encoding="utf-8") as file:
            file.write(json.dumps(line, ensure_ascii=False) + "\n")

    def on_chat_model_start(self, serialized, messages, **kwargs):
        if self.model_calls >= self._limits.model_calls:
            raise RunLimitReached(f"the limit of {self._limits.model_calls} model calls was reached")
        if time.monotonic() > self._deadline:
            raise RunLimitReached(f"the limit of {self._limits.minutes:g} minutes was reached")
        self.model_calls += 1
        self.record("model_call", number=self.model_calls)

    def on_llm_end(self, response, **kwargs):
        message = response.generations[0][0].message
        usage = message.usage_metadata or {}
        self.input_tokens += usage.get("input_tokens", 0)
        self.output_tokens += usage.get("output_tokens", 0)
        self.record(
            "model_reply", text=_short(message.text),
            tools=[call["name"] for call in message.tool_calls],
            input_tokens=usage.get("input_tokens"), output_tokens=usage.get("output_tokens"),
        )

    def on_tool_start(self, serialized, input_str, *, inputs=None, **kwargs):
        inputs = inputs or {}
        if serialized["name"] == "read_file":
            self.files_read.append(inputs.get("file_path", ""))
        self.record(
            "tool_call", tool=serialized["name"],
            inputs={name: _short(str(value)) for name, value in inputs.items() if name != "runtime"},
        )

    def on_tool_end(self, output, **kwargs):
        self.record(
            "tool_result", tool=getattr(output, "name", None),
            result=_short(str(getattr(output, "content", output))),
        )

    def on_tool_error(self, error, **kwargs):
        self.record("tool_error", error=_short(repr(error)))


def _short(text):
    return text if len(text) <= LONGEST_TEXT else f"{text[:LONGEST_TEXT]}… ({len(text)} characters)"
