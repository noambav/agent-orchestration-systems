"""A Run must end with an honest Outcome. A scripted model stands in for the real one."""

import json

import pytest
from langchain_core.language_models.fake_chat_models import GenericFakeChatModel
from langchain_core.messages import AIMessage

from deck_generator import building
from deck_generator.agent import model
from deck_generator.agent.run import Run
from deck_generator.agent.run_log import RunLimits
from deck_generator.checks.finding import Finding


class ScriptedModel(GenericFakeChatModel):
    def bind_tools(self, tools, **kwargs):
        return self


def _reply(*calls):
    return AIMessage("", tool_calls=[
        {"name": name, "args": args, "id": f"{name}-{number}"} for number, (name, args) in enumerate(calls)
    ])


@pytest.fixture
def start_run(workspace, monkeypatch):
    """Start a Run whose model gives the replies that `script` makes from the Run's folder."""
    def start(script, **limits):
        run = Run(workspace, ScriptedModel(messages=iter([])), RunLimits(**limits))
        run._model.messages = iter(script(run.folder))
        return run
    return start


def _write_slides(data, folder, number=1):
    return _reply(*[
        ("write_file", {"file_path": f"{folder}/round-{number}/slides/{index:02}.json",
                        "content": json.dumps(slide, ensure_ascii=False)})
        for index, slide in enumerate(data["slides"])
    ])


def _assemble():
    return _reply(("assemble_outline", {}))


def _build(folder, number=1, name="deck.pptx"):
    return _reply(("build_deck", {"outline_path": f"{folder}/round-{number}/outline.json", "output_name": name}))


def _done():
    return AIMessage("done")


def test_valid_slides_pass_in_one_round(start_run, workspace, outline_data):
    report = start_run(lambda folder: [
        _reply(("read_file", {"file_path": "/brief.json"})),
        _write_slides(outline_data, folder), _assemble(), _build(folder),
    ]).execute()
    assert (report.outcome, len(report.rounds), report.model_calls) == ("passed", 1, 4)
    assert report.files_read == ["/brief.json"]
    assert workspace.file(report.deck).exists()
    saved = json.loads(workspace.file(f"{report.folder}/run-report.json").read_text("utf-8"))
    assert saved["outcome"] == "passed"
    events = [json.loads(line) for line in workspace.file(f"{report.folder}/log.jsonl").open(encoding="utf-8")]
    assert [e["tool"] for e in events if e["event"] == "tool_call"][-2:] == ["assemble_outline", "build_deck"]


def test_failing_deck_is_repaired_at_most_twice(start_run, monkeypatch, outline_data):
    broken = Finding(check="file_match", slide_id="goals", message="broken")
    monkeypatch.setattr(building, "check_file_match", lambda outline, deck: [broken])
    report = start_run(lambda folder: [
        _write_slides(outline_data, folder), _assemble(), _build(folder),
        _assemble(), _build(folder, 2),
        _assemble(), _build(folder, 3),
    ]).execute()
    assert report.outcome == "repairs_exhausted"
    assert [r.build.status for r in report.rounds] == ["failed"] * 3
    assert report.rounds[-1].build.findings == [broken]


def test_repair_round_records_which_slide_changed(start_run, monkeypatch, outline_data):
    results = iter([[Finding(check="file_match", slide_id="goals", message="broken")], []])
    monkeypatch.setattr(building, "check_file_match", lambda outline, deck: next(results))
    report = start_run(lambda folder: [
        _write_slides(outline_data, folder), _assemble(), _build(folder),
        _reply(("read_file", {"file_path": f"{folder}/round-2/slides/01.json"})),
        _reply(("edit_file", {"file_path": f"{folder}/round-2/slides/01.json",
                              "old_string": "משפט אחד", "new_string": "משפט חדש"})),
        _assemble(), _build(folder, 2),
    ]).execute()
    assert report.outcome == "passed"
    assert report.rounds[1].outline_checks[0].changed_slides == ["01.json"]


def test_run_stops_at_the_model_call_limit(start_run, workspace, outline_data):
    report = start_run(lambda folder: [_write_slides(outline_data, folder), _assemble()], model_calls=2).execute()
    assert report.outcome == "stopped" and "2 model calls" in report.stopped_because
    assert report.deck is None and report.model_calls == 2


def test_error_is_reported_and_not_hidden(start_run, workspace):
    run = start_run(lambda folder: [])
    with pytest.raises(Exception):
        run.execute()
    saved = json.loads(workspace.file(f"{run.folder}/run-report.json").read_text("utf-8"))
    assert saved["outcome"] == "stopped" and saved["stopped_because"]


def test_agent_that_stops_early_is_told_to_continue(start_run, outline_data):
    report = start_run(lambda folder: [
        _done(), _write_slides(outline_data, folder), _done(), _assemble(), _build(folder),
    ]).execute()
    assert report.outcome == "passed" and len(report.rounds) == 1


def test_findings_before_the_first_deck_do_not_use_a_round(start_run, outline_data):
    missing = {"slides": outline_data["slides"][:-1]}
    report = start_run(lambda folder: [
        _write_slides(missing, folder), _assemble(), _build(folder),
        _reply(("write_file", {"file_path": f"{folder}/round-1/slides/99.json",
                               "content": json.dumps(outline_data["slides"][-1])})),
        _assemble(), _build(folder),
    ]).execute()
    checks = report.rounds[0].outline_checks
    assert report.outcome == "passed" and len(report.rounds) == 1
    assert checks[0].findings and checks[1].changed_slides == ["99.json"] and not checks[1].findings


def test_agent_can_write_only_its_own_slides(start_run, workspace, outline_data):
    report = start_run(lambda folder: [
        _reply(*[("write_file", {"file_path": path, "content": "x"}) for path in (
            "/skills/new.md", "/new.json", f"{folder}/round-1/outline.json", "/../escape.txt")]),
        _write_slides(outline_data, folder), _assemble(),
        _build(folder, name="../deck.pptx"), _build(folder),
    ]).execute()
    assert report.outcome == "passed"
    assert not workspace.file("/skills/new.md").exists() and not workspace.file("/new.json").exists()
    assert not (workspace.root.parent / "escape.txt").exists()
    log = workspace.file(f"{report.folder}/log.jsonl").read_text("utf-8")
    assert log.count("permission denied") >= 3 and "must be a file name only" in log


def test_cited_source_must_have_been_read(start_run, workspace, outline_data):
    (workspace.root / "sources").mkdir()
    (workspace.root / "sources" / "lab1.md").write_text("facts")
    report = start_run(lambda folder: [
        _write_slides(outline_data, folder), _assemble(),
        _reply(("read_file", {"file_path": "/sources/lab1.md"})), _assemble(), _build(folder),
    ]).execute()
    first, second = report.rounds[0].outline_checks
    assert [finding.check for finding in first.findings] == ["grounding"] and second.findings == []


def test_changed_example_code_is_reported(start_run, workspace, outline_data):
    code = next(slide for slide in outline_data["slides"] if slide["type"] == "code")
    code["code"] = code["code"].replace("CATALOG", "COURSES")
    report = start_run(
        lambda folder: [_write_slides(outline_data, folder), _assemble(), _build(folder)], model_calls=3
    ).execute()
    assert report.deck is None, "a deck must not be built while findings are open"
    findings = report.rounds[0].outline_checks[0].findings
    assert [(f.check, f.slide_id) for f in findings] == [("grounding", code["id"])]


def test_used_up_quota_is_waited_for(start_run, monkeypatch, outline_data):
    monkeypatch.setattr(model, "QUOTA_WAIT_SECONDS", 0)
    run = start_run(lambda folder: [_write_slides(outline_data, folder), _assemble(), _build(folder)])
    replies = run._model.messages

    class Refusing:
        refused = False

        def __iter__(self):
            return self

        def __next__(self):
            if not self.refused:
                self.refused = True
                raise RuntimeError("429 RESOURCE_EXHAUSTED")
            return next(replies)

    run._model.messages = Refusing()
    report = run.execute()
    assert report.outcome == "passed" and report.model_calls == 4


def test_no_model_call_is_made_after_the_deck_is_built(start_run, outline_data):
    report = start_run(lambda folder: [
        _write_slides(outline_data, folder), _assemble(),
        _reply(("write_todos", {"todos": []}),
               ("build_deck", {"outline_path": f"{folder}/round-1/outline.json", "output_name": "deck.pptx"})),
    ]).execute()
    assert report.outcome == "passed" and report.model_calls == 3
