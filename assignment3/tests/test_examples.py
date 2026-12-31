"""The example code offered to the agent must really run.

Examples that need a model run against a scripted one, so no test calls a paid service.
"""

import contextlib
import io
import os
import runpy
from pathlib import Path
from typing import TypedDict

import pytest
from langchain.agents import create_agent
from langchain.agents.middleware import ModelCallLimitMiddleware
from langchain_core.language_models.fake_chat_models import GenericFakeChatModel
from langchain_core.messages import AIMessage, HumanMessage, ToolMessage
from langchain_core.outputs import ChatGeneration, ChatResult
from langchain_openai import ChatOpenAI
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph

EXAMPLES = Path(__file__).parents[1] / "workspace" / "examples"
QUESTION = "מהן דרישות הקדם של הקורס AI101?"


class ScriptedModel(GenericFakeChatModel):
    def bind_tools(self, tools, **kwargs):
        return self


def _call(name, **args):
    return AIMessage("", tool_calls=[{"name": name, "args": args, "id": name}])


def _run(name, known, model_replies=()):
    known = {**known, "question": QUESTION, "llm": ScriptedModel(messages=iter(model_replies))}
    output = io.StringIO()
    with contextlib.redirect_stdout(output):
        names = runpy.run_path(str(EXAMPLES / name), init_globals=known)
    return names, output.getvalue()


@pytest.fixture
def building_blocks():
    catalog, _ = _run("catalog.py", {})
    names, output = _run("building_blocks_tool.py", catalog)
    return names, output


def test_model_example(monkeypatch):
    """The real ChatOpenAI is created; only its call to the paid service is replaced."""
    sent = []

    def reply(self, messages, *args, **kwargs):
        sent.extend(messages)
        return ChatResult(generations=[ChatGeneration(message=AIMessage("I do not know."))])

    monkeypatch.setenv("OPENAI_API_KEY", "not-a-real-key")
    monkeypatch.setattr(ChatOpenAI, "_generate", reply)
    names, output = _run("building_blocks_model.py", {})
    assert output == "AIMessage\nI do not know.\n"
    assert [message.type for message in sent] == ["system", "human"]
    assert isinstance(names["llm"], ChatOpenAI)


def test_tool_example(building_blocks):
    _, output = building_blocks
    assert output == (
        "find_course {'course_id': {'title': 'Course Id', 'type': 'string'}}\n"
        "{'title': 'מערכות סוכנים', 'prerequisites': ['CS100']}\n"
    )


def test_manual_loop_example(building_blocks):
    known = {**building_blocks[0], "HumanMessage": HumanMessage, "ToolMessage": ToolMessage}
    names, output = _run(
        "building_blocks_loop.py", known, [_call("find_course", course_id="AI101"), AIMessage("CS100")]
    )
    assert output == "CS100\n"
    assert "CS100" in names["messages"][-1].content


def test_graph_example(building_blocks):
    known = {**building_blocks[0], "TypedDict": TypedDict}
    known, _ = _run("orchestration_state.py", known)
    known |= {"StateGraph": StateGraph, "START": START, "END": END}
    _, output = _run("orchestration_graph.py", known)
    assert output == "CS100\ncourse not found\n"


def test_agent_example(building_blocks):
    replies = [_call("find_course", course_id="AI101"), AIMessage("CS100")]
    names, output = _run("agent_basic.py", building_blocks[0], replies)
    assert output == "CS100\n"
    assert [message.type for message in names["result"]["messages"]] == ["human", "ai", "tool", "ai"]


def test_agent_memory_example(building_blocks):
    known = {
        **building_blocks[0], "create_agent": create_agent, "MemorySaver": MemorySaver,
        "ModelCallLimitMiddleware": ModelCallLimitMiddleware,
    }
    names, _ = _run("agent_memory.py", known, [AIMessage("CS100"), AIMessage("מערכות סוכנים")])
    assert len(names["result"]["messages"]) == 4, "the second turn must include the first"


def test_deep_agent_example(building_blocks, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    os.mkdir("workspace")
    replies = [_call("write_file", file_path="/guide.md", content="# AI101"), AIMessage("done")]
    _run("agent_harness_guide.py", {**building_blocks[0], "HumanMessage": HumanMessage}, replies)
    assert Path("workspace/guide.md").read_text() == "# AI101"
