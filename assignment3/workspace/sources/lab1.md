# Lab 1: Building blocks

Source id: `lab1`
Level: `building_blocks`
Licence: MIT, Copyright (c) 2025 Ed Donner. Code taken or adapted from it must be marked and must cite this id.

## Facts

- The course describes four levels, each built on the ones below it: building blocks, orchestration, agent, harness.
- `ChatOpenAI` is an object around calls to an OpenAI-compatible model. `llm.invoke(...)` sends messages and returns an `AIMessage`; the text is in `.content`.
- `ChatOpenAI` also accepts `base_url` and `api_key`, so it works with other providers that offer an OpenAI-compatible endpoint.
- Messages are `SystemMessage`, `HumanMessage`, `AIMessage` and `ToolMessage`. Plain dictionaries with `role` and `content` also work.
- `@tool` turns a Python function into a tool: the docstring becomes the description, and the type hints become the argument schema.
- `llm.bind_tools([...])` tells the model which tools exist. The reply may then hold `.tool_calls` instead of an answer.
- The lab runs the tool loop by hand: run each requested tool, append a `ToolMessage` with the same `tool_call_id`, call the model again.

## Limits and responsibilities

- The loop in the lab runs one round of tool calls. Repeating it, limiting it and handling tool errors are left to the developer.
- Nothing is remembered between calls unless the developer keeps the message list and sends it again.
