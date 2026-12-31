# LangChain: Tools

Source id: `langchain-tools`
Level: `building_blocks`
Documentation page. Describe it in your own words; do not copy paragraphs.

## Facts

- `@tool` is the simplest way to create a tool. By default the docstring becomes the description.
- Type hints are required, because they define the input schema.
- The docstring should be short and informative, so the model understands what the tool is for.
- Every tool call in the message history must have a matching `ToolMessage`.

## Limits and responsibilities

- The schema describes the argument types. It does not check that a course exists or that the user may see it.
