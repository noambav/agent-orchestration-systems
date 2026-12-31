# LangGraph: Graph API

Source id: `langgraph-graph-api`
Level: `orchestration`
Documentation page. Describe it in your own words; do not copy paragraphs.

## Facts

- A graph is made of state, nodes and edges.
- State is the shared data that nodes read and update. Nodes return partial updates.
- Without a reducer, an update overwrites the previous value.
- A graph must be compiled before it is invoked. Compiling checks that there is an entry point from `START` and that every edge connects existing nodes.
- Compiling does not report a node that no edge reaches.

## Limits and responsibilities

- Compiling checks the structure of the graph. It does not check the logic inside a node.
