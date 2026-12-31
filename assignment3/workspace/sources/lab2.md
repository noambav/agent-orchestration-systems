# Lab 2: LangGraph

Source id: `lab2`
Level: `orchestration`
Licence: MIT, Copyright (c) 2025 Ed Donner. Code taken or adapted from it must be marked and must cite this id.

## Facts

- Five steps build a graph: define the state, create `StateGraph(State)`, add nodes, add edges, `compile()`.
- A node is an ordinary Python function that takes the state and returns a partial update. A node does not have to call a model.
- Without a reducer, a new value replaces the old one. `Annotated[list, add_messages]` appends messages instead.
- `add_conditional_edges` chooses the next node with a function. `ToolNode` and `tools_condition` are ready-made parts for a tool loop.
- With a checkpointer (`MemorySaver`), a snapshot of the state is saved after every super-step under a `thread_id`.
- `MemorySaver` keeps snapshots in memory only; `SqliteSaver` writes them to a file, so they survive a restart.

## Limits and responsibilities

- The developer designs every node, edge and condition.
- Without a checkpointer, each `invoke` starts from nothing.
