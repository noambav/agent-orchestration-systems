"""A small valid Outline and workspace. The text is test data, not the submitted Deck."""

import json

import pytest

from deck_generator.checks.coverage import USE_HEADINGS
from deck_generator.outline.brief import Brief
from deck_generator.outline.outline import read_sources
from deck_generator.outline.slides import Level
from deck_generator.workspace import Workspace

NOTES = "בשקופית הזאת מסבירים את הרעיון המרכזי, מראים איך הוא קשור לשלב הקודם, " \
        "ומדגישים מה עדיין באחריות המפתח גם כשהספרייה עושה חלק גדול מהעבודה במקומו."
CODE = 'def find_course(course_id: str) -> dict:\n    """Return one course."""\n    return CATALOG[course_id]'
SOURCES = [
    {"id": "lab1", "title": "Lab 1", "url": "https://github.com/ed-donner/agents", "kind": "course_lab",
     "checked_on": "2026-12-31"},
    {"id": "skills", "title": "Deep Agents - Skills", "kind": "official_docs", "checked_on": "2026-12-31",
     "url": "https://docs.langchain.com/oss/python/deepagents/skills"},
]

BRIEF = {
    "audience": "סטודנטים", "goals": ["להשוות"], "language": "he", "slide_count": 20,
    "shared_scenario": {
        "description": "עוזר קורסים", "question": "מהו AI101?", "correct_answer": "CS100",
        "data_file": "/catalog.py", "tool_name": "find_course", "extension_for_agent_harness": "מדריך",
    },
    "must_show": [{"topic": "הכלי", "names": ["def find_course", "CATALOG"]}],
    "examples": "/README.md", "allowed_sources": ["lab1", "skills"],
}


def _content(slide_id, slide_type, level=None, **fields):
    return {
        "id": slide_id, "type": slide_type, "title": "עוזר הקורס עם `find_course`", "level": level,
        "explanation": "משפט אחד שמסביר את השקופית.", "notes": NOTES, "sources": ["lab1"], **fields,
    }


def _explanation(slide_id, level=None):
    points = [{"heading": "State", "text": "מילון משותף, למשל `{\"count\": 2}`."}] * 3
    return _content(slide_id, "explanation", level, points=points)


def _use(level):
    slide = _explanation(f"{level}-use", level)
    return slide | {"points": [{"heading": heading, "text": "הסבר."} for heading in USE_HEADINGS]}


def _code(slide_id, level):
    return _content(
        slide_id, "code", level, code=CODE, code_origin="adapted", depends_on="CATALOG", input="מהו AI101?",
        expected_output="פרטי הקורס (AI101).", output_was_measured=False, limitation="אין בדיקת שגיאות.",
    )


@pytest.fixture
def outline_data():
    slides = [
        {"id": "title", "type": "title", "title": "ארבע רמות", "subtitle": "עוזר קורס",
         "notes": NOTES, "sources": ["lab1"]},
        _explanation("goals"),
        _content("architecture", "diagram", steps=[{"name": "שלב", "detail": "הסבר קצר"}] * 4,
                 returns=[{"from_step": 3, "to_step": 1, "label": "תיקון"}]),
    ]
    for level in Level:
        slides += [_explanation(f"{level}-mechanism", level), _code(f"{level}-example", level),
                   _use(level)]
    slides += [
        _content("comparison", "comparison", columns=[{"heading": "א"}, {"heading": "ב"}],
                 rows=[{"aspect": "היבט", "cells": ["כן", "לא"]}] * 3),
        _explanation("choosing"), _explanation("checks"), _explanation("summary"),
        _content("sources", "sources", sources=["lab1", "skills"]),
    ]
    return {"slides": slides}


@pytest.fixture
def workspace(tmp_path):
    (tmp_path / "sources.json").write_text(json.dumps(SOURCES), "utf-8")
    (tmp_path / "brief.json").write_text(json.dumps(BRIEF), "utf-8")
    (tmp_path / "examples").mkdir()
    (tmp_path / "examples" / "find_course.py").write_text(CODE, "utf-8")
    return Workspace(tmp_path)


@pytest.fixture
def brief():
    return Brief.model_validate(BRIEF)


@pytest.fixture
def sources(workspace):
    return read_sources(workspace.sources_path)


@pytest.fixture
def save_outline(workspace):
    """Save outline data in its own round folder and return its workspace path."""
    def save(data, folder="round-1"):
        (workspace.root / folder).mkdir()
        (workspace.root / folder / "outline.json").write_text(json.dumps(data, ensure_ascii=False), "utf-8")
        return f"/{folder}/outline.json"
    return save
