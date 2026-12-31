"""Building writes one checked Deck, and only inside the workspace."""

import json

import pytest
from pptx import Presentation

from deck_generator.building import build_deck
from deck_generator.outline.outline import merge_slide_files
from deck_generator.workspace import PathOutsideWorkspace


def test_builds_one_deck_with_every_slide(workspace, outline_data, save_outline):
    report = build_deck(workspace, save_outline(outline_data), "deck.pptx")
    assert report.status == "passed", report.findings
    assert report.slide_count == len(outline_data["slides"]) == 20
    saved = Presentation(workspace.file(report.deck))
    assert saved.slides[1].notes_slide.notes_text_frame.text == outline_data["slides"][1]["notes"]
    assert json.loads(workspace.file("round-1/deck-report.json").read_text())["status"] == "passed"


def test_rejected_outline_writes_a_report_but_no_deck(workspace, outline_data, save_outline):
    outline_data["slides"].pop()
    report = build_deck(workspace, save_outline(outline_data), "deck.pptx")
    assert report.status == "rejected" and report.deck is None
    assert not workspace.file("round-1/deck.pptx").exists()
    assert workspace.file("round-1/deck-report.json").exists()


@pytest.mark.parametrize("name", ["/tmp/deck.pptx", "../deck.pptx", "a/deck.pptx", "..", "", "..\\deck.pptx"])
def test_output_outside_the_folder_is_refused(workspace, outline_data, save_outline, name):
    path = save_outline(outline_data)
    with pytest.raises(PathOutsideWorkspace):
        build_deck(workspace, path, name)


def test_outline_outside_the_workspace_is_refused(workspace, tmp_path_factory):
    outside = tmp_path_factory.mktemp("outside")
    (workspace.root / "link").symlink_to(outside)
    for path in ["../outline.json", "link/outline.json"]:
        with pytest.raises(PathOutsideWorkspace):
            build_deck(workspace, path, "deck.pptx")


def test_existing_deck_is_never_overwritten(workspace, outline_data, save_outline):
    path = save_outline(outline_data)
    build_deck(workspace, path, "deck.pptx")
    with pytest.raises(FileExistsError):
        build_deck(workspace, path, "deck.pptx")


def test_slide_files_are_merged_in_name_order(tmp_path):
    for number in (2, 1, 10):
        (tmp_path / f"{number:02}.json").write_text(json.dumps({"id": number}))
    assert [slide["id"] for slide in merge_slide_files(tmp_path)["slides"]] == [1, 2, 10]
