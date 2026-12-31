"""Each Check must notice the problem it exists for, and stay quiet otherwise."""

import json

import pytest

from deck_generator.building import check_outline
from deck_generator.checks.file_match import check_file_match
from deck_generator.checks.readability import check_readability
from deck_generator.rendering.deck import draw_deck
from deck_generator.rendering.shapes import CODE_BOX


def _findings(data, brief, sources):
    return [str(finding) for finding in check_outline(json.dumps(data), brief, sources)[1]]


def _slide(data, slide_id):
    return next(slide for slide in data["slides"] if slide["id"] == slide_id)


def test_valid_outline_has_no_findings(outline_data, brief, sources):
    assert _findings(outline_data, brief, sources) == []


def test_missing_level_is_reported(outline_data, brief, sources):
    outline_data["slides"] = [s for s in outline_data["slides"] if s.get("level") != "agent"]
    findings = _findings(outline_data, brief, sources)
    assert "[coverage]: level 'agent' has 0 content slides; at least 3 are required" in findings
    assert any("17 slides" in finding for finding in findings)


@pytest.mark.parametrize(
    "slide_id, change, expected",
    [
        ("agent-example", {"limitation": None}, "[structure] slide 'agent-example': limitation"),
        ("agent-example", {"code": "def broken(:"}, "code does not parse"),
        ("agent-example", {"code": "x = 1\n" * 20}, "does not fit in its box"),
        ("agent-example", {"code": "value = '" + "x" * 70 + "'"}, "code line 1 is too long"),
        ("goals", {"notes": "קצר מדי"}, "notes have 2 words"),
        ("goals", {"notes": "https://example.com " * 30}, "notes have 0 words"),
        ("goals", {"sources": ["invented"]}, "cites source 'invented'"),
        ("goals", {"explanation": "TODO להשלים"}, "placeholder 'TODO'"),
        ("goals", {"title": "כותרת ארוכה מאוד " * 6}, "does not fit in its box"),
        ("goals", {"id": "summary"}, "the id 'summary' is used by 2 slides"),
        ("agent-use", {"id": "agent-3"}, "no slide with the id 'agent-use'"),
        ("agent-example", {"code_origin": "borrowed"}, "[structure] slide 'agent-example': code_origin"),
        ("agent-use", {"points": [{"heading": "א", "text": "ב"}] * 4}, "must have the headings: מה מקבלים"),
        ("goals", {"explanation": "זה אינו מבטيحה"}, "neither Hebrew nor English"),
        ("agent-example", {"expected_output": "{'title': 'סוכנים'}"}, "code outside backticks"),
        ("agent-example", {"expected_output": "`{'title': 'סוכנים'}`"}, "Hebrew inside code"),
        ("goals", {"type": "poem"}, "[structure] slide 'goals'"),
    ],
)
def test_broken_slide_is_reported(outline_data, brief, sources, slide_id, change, expected):
    _slide(outline_data, slide_id).update(change)
    findings = _findings(outline_data, brief, sources)
    assert any(expected in finding for finding in findings), findings


def test_inline_code_in_parentheses_is_accepted(outline_data, brief, sources):
    _slide(outline_data, "goals")["explanation"] = "כלי אחד (`find_course`) מספיק."
    assert _findings(outline_data, brief, sources) == []


def test_level_example_without_code_is_reported(outline_data, brief, sources):
    _slide(outline_data, "agent-example")["id"] = "agent-code"
    _slide(outline_data, "agent-use")["id"] = "agent-example"
    assert "the slide 'agent-example' must have the type 'code'" in str(_findings(outline_data, brief, sources))


def test_must_show_names_have_to_be_displayed_on_one_slide(outline_data, brief, sources):
    brief.must_show[0].names = ["SystemMessage", "ToolMessage"]
    _slide(outline_data, "goals")["explanation"] = "הודעה מסוג `SystemMessage`."
    _slide(outline_data, "summary")["explanation"] = "הודעה מסוג `ToolMessage`."
    _slide(outline_data, "checks")["notes"] += " SystemMessage ToolMessage"
    findings = _findings(outline_data, brief, sources)
    assert any("must show 'הכלי'" in finding for finding in findings), findings
    _slide(outline_data, "goals")["explanation"] = "הודעות `SystemMessage` ו-`ToolMessage`."
    assert _findings(outline_data, brief, sources) == []


def test_invalid_json_is_reported(brief, sources):
    outline, findings = check_outline("{not json", brief, sources)
    assert outline is None and "not valid JSON" in findings[0].message


@pytest.fixture
def drawn(outline_data, brief, sources):
    outline, _ = check_outline(json.dumps(outline_data), brief, sources)
    return outline, draw_deck(outline.slides, sources)


def _code_shape(deck):
    return next(shape for slide in deck.slides for shape in slide.shapes if shape.name == CODE_BOX)


def test_code_set_right_to_left_is_reported(drawn):
    outline, deck = drawn
    _code_shape(deck).text_frame.paragraphs[0]._p.pPr.set("rtl", "1")
    assert "code line 1 is not left to right" in str(check_readability(outline, deck)[0])


def test_hebrew_set_left_to_right_is_reported(drawn):
    outline, deck = drawn
    deck.slides[0].shapes[0].text_frame.paragraphs[0]._p.pPr.set("rtl", "0")
    assert "is not set right to left" in str(check_readability(outline, deck)[0])


def test_shape_beyond_the_edge_is_reported(drawn):
    outline, deck = drawn
    _code_shape(deck).left = deck.slide_width
    assert "extends beyond the edge" in str(check_readability(outline, deck)[0])


def test_changed_notes_and_title_are_reported(drawn):
    outline, deck = drawn
    deck.slides[0].notes_slide.notes_text_frame.text = "אחר"
    deck.slides[1].shapes[0].text_frame.text = "אחר"
    messages = [finding.message for finding in check_file_match(outline, deck)]
    assert len(messages) == 2 and "speaker notes" in messages[0] and "title" in messages[1]
