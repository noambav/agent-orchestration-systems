# Lab 3: create_agent

Source id: `lab3`
Level: `agent`
Licence: MIT, Copyright (c) 2025 Ed Donner. Code taken or adapted from it must be marked and must cite this id.

## Facts

- `create_agent(model=..., tools=[...], system_prompt=...)` returns a compiled LangGraph graph with a model node, a tools node and a loop between them.
- It is the same loop that Lab 2 builds by hand.
- The result holds the whole message list; the final answer is `result["messages"][-1].content`.
- Memory needs `checkpointer=MemorySaver()` and a `thread_id` in the config, exactly as in a graph.
- `response_format=SomePydanticModel` returns a typed object under `structured_response`.
- Middleware runs the developer's code at fixed points: before or after the model call, or around a tool call. Ready-made ones include call limits, summarization and human approval.

## Limits and responsibilities

- By default each `invoke` is a fresh start.
- The developer still writes the tools, the prompt, the limits and the checks on the answer.
