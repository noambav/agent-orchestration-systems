"""What the agent is told must match what the Checks accept, and the agent must be able to reach it."""

import json
import re
from pathlib import Path

import pytest
import yaml
from deepagents import create_deep_agent
from deepagents.backends import FilesystemBackend
from langchain_core.language_models.fake_chat_models import GenericFakeChatModel
from langchain_core.messages import AIMessage
from pydantic import TypeAdapter

from deck_generator.checks.coverage import USE_HEADINGS
from deck_generator.checks.integrity import check_integrity
from deck_generator.checks.readability import check_readability
from deck_generator.outline.brief import read_brief
from deck_generator.outline.outline import AnySlide, Outline, read_sources
from deck_generator.outline.slides import Level
from deck_generator.rendering.deck import draw_deck
from deck_generator.rendering.theme import LEVEL_NAMES

WORKSPACE = Path(__file__).parents[1] / "workspace"
SKILL = WORKSPACE / "skills" / "four-levels-he-deck" / "SKILL.md"
SLIDE_TYPES = SKILL.parent / "references" / "slide-types.md"
READ_FILE_DEFAULT_LINES = 100
SAMPLE = "הסוכן קורא ל-`find_course` ומחזיר את דרישות הקדם מתוך הקטלוג המקומי, ואז המפתח בודק את התשובה "
LISTS = {"heading": "points", "text": "points", "name": "steps", "detail": "steps", "label": "returns",
         "aspect": "rows", "cells": "rows"}

SOURCES = read_sources(WORKSPACE / "sources.json")
SLIDES = [json.loads(block) for block in re.findall(r"```json\n(.*?)\n```", SLIDE_TYPES.read_text("utf-8"), re.S)]
LIMITS = re.findall(r"^\| `(\S+)\.(\S+)` \| (\d+) \|$", SLIDE_TYPES.read_text("utf-8"), re.M)


def _findings(*slides):
    outline = Outline(slides=[TypeAdapter(AnySlide).validate_python(slide) for slide in slides])
    drawn = draw_deck(outline.slides, SOURCES)
    return [str(f) for f in [*check_integrity(outline, SOURCES), *check_readability(outline, drawn)]]


def _slide(slide_type):
    return json.loads(json.dumps(next(slide for slide in SLIDES if slide["type"] == slide_type)))


def _fullest(slide_type):
    """The documented slide, with as many points, rows or steps as its type allows."""
    slide = _slide(slide_type)
    for name, most in {"points": 4, "rows": 5, "steps": 5}.items():
        if name in slide:
            slide[name] = (slide[name] * most)[:most]
    return slide


def _fill(slide, field, text):
    name = "columns" if field == "heading" and "columns" in slide else LISTS.get(field)
    for target in slide[name] if name else [slide]:
        target[field] = [text] * len(target[field]) if field == "cells" else text


def test_reference_shows_every_slide_type_and_each_is_valid():
    assert [slide["type"] for slide in SLIDES] == [
        "title", "explanation", "code", "comparison", "diagram", "sources"]
    assert _findings(*SLIDES) == []


def test_every_allowed_source_fits_on_one_sources_slide():
    slide = _slide("sources") | {"sources": [source.id for source in SOURCES]}
    assert _findings(slide) == []


def test_skill_holds_no_details_of_one_deck():
    """The scenario and the required topics belong to the Brief, so another Brief can use the same skill."""
    brief = read_brief(WORKSPACE / "brief.json")
    scenario = brief.shared_scenario
    details = ["CATALOG", "AI101", "guide.md", scenario.correct_answer, scenario.tool_name, scenario.question]
    text = SKILL.read_text("utf-8") + SLIDE_TYPES.read_text("utf-8")
    assert [detail for detail in details if detail in text] == []


def test_every_must_show_item_can_be_shown_with_the_given_material():
    material = [path.read_text("utf-8") for path in (WORKSPACE / "examples").glob("*.py")]
    material += [path.read_text("utf-8") for path in (WORKSPACE / "sources").glob("*.md")]
    for item in read_brief(WORKSPACE / "brief.json").must_show:
        assert any(all(name in text for name in item.names) for text in material), item.topic


def test_every_example_passes_as_a_code_slide():
    for path in (WORKSPACE / "examples").glob("*.py"):
        assert _findings(_slide("code") | {"code": path.read_text("utf-8").strip()}) == [], path.name


def test_code_at_the_stated_limit_fits():
    assert "עד 14 שורות, עד 62 תווים" in SLIDE_TYPES.read_text("utf-8")
    line = f'x = "{"a" * 56}"'
    assert len(line) == 62 and _findings(_slide("code") | {"code": "\n".join([line] * 14)}) == []


@pytest.mark.parametrize("slide_type, field, limit", LIMITS)
def test_text_at_the_stated_limit_fits(slide_type, field, limit):
    types = ["explanation", "code", "comparison", "diagram", "sources"] if slide_type == "*" else [slide_type]
    for name in types:
        # Different starting points put the long words in different places.
        for start in range(0, len(SAMPLE), 9):
            text = (SAMPLE * 4)[start:].replace("`", "").strip()[: int(limit)].strip()
            slide = _fullest(name)
            _fill(slide, field, text)
            assert _findings(slide) == [], text


def test_skill_uses_the_level_names_drawn_on_the_slides():
    names = [LEVEL_NAMES[level] for level in Level]
    assert ", ".join(names) in SKILL.read_text("utf-8")
    assert ", ".join(USE_HEADINGS) in SKILL.read_text("utf-8")
    assert [column["heading"] for column in _slide("comparison")["columns"]] == names


def test_skill_metadata_and_length():
    _, frontmatter, body = SKILL.read_text("utf-8").split("---\n", 2)
    metadata = yaml.safe_load(frontmatter)
    assert metadata["name"] == SKILL.parent.name and "Use when" in metadata["description"]
    for heading in ("# מצגת ארבע רמות", "## מתי להשתמש", "## תהליך", "## כללי תצוגה"):
        assert f"\n{heading}\n" in body


def test_agent_can_read_each_file_in_one_call():
    files = [SKILL, SLIDE_TYPES, WORKSPACE / "examples" / "README.md", *(WORKSPACE / "sources").glob("*.md")]
    for path in files:
        assert len(path.read_text("utf-8").splitlines()) <= READ_FILE_DEFAULT_LINES, path.name


def test_brief_names_real_files_and_sources():
    brief = read_brief(WORKSPACE / "brief.json")
    assert set(brief.allowed_sources) == {source.id for source in SOURCES}
    assert {path.stem for path in (WORKSPACE / "sources").glob("*.md")} == set(brief.allowed_sources)
    for path in (brief.examples, brief.shared_scenario.data_file):
        assert (WORKSPACE / path.lstrip("/")).is_file()
    assert all(level in SLIDE_TYPES.read_text("utf-8") for level in Level)


def test_agent_sees_the_skill_and_reads_it():
    path = "/skills/four-levels-he-deck/SKILL.md"
    prompts = []

    class RecordingModel(GenericFakeChatModel):
        def bind_tools(self, tools, **kwargs):
            return self

        def _generate(self, messages, *args, **kwargs):
            prompts.append(str(messages[0].content))
            return super()._generate(messages, *args, **kwargs)

    read = AIMessage("", tool_calls=[{"name": "read_file", "args": {"file_path": path}, "id": "1"}])
    agent = create_deep_agent(
        model=RecordingModel(messages=iter([read, AIMessage("done")])), skills=["/skills/"],
        backend=FilesystemBackend(root_dir=WORKSPACE, virtual_mode=True),
    )
    result = agent.invoke({"messages": [{"role": "user", "content": "Build the deck"}]})
    assert path in prompts[0] and "four LangChain abstraction levels" in prompts[0]
    assert "רעיון אחד בכל שקופית" not in prompts[0], "only the description belongs in the prompt"
    assert "רעיון אחד בכל שקופית" in result["messages"][2].content, "the last rule must not be cut off"
