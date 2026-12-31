# Tested examples

Every file here has been run by `tests/test_examples.py`. Copy the code into a slide as it is.
All of them use the Shared Scenario: `CATALOG`, `find_course` and the question about AI101.

"Measured" means the output below came from a real run. The other examples need a model, and were
run only with a scripted one, so their output on a slide is an illustration: `output_was_measured: false`.

| File | Slide id | `code_origin` | Source | `depends_on` |
|---|---|---|---|---|
| `building_blocks_model.py` | `building_blocks-model` | `adapted` | `lab1` | `question` |
| `building_blocks_tool.py` | `building_blocks-tool` | `adapted` | `lab1` | `CATALOG` |
| `building_blocks_loop.py` | `building_blocks-example` | `adapted` | `lab1` | `llm, find_course, question` |
| `orchestration_state.py` | `orchestration-state` | `adapted` | `lab2` | `CATALOG` |
| `orchestration_graph.py` | `orchestration-example` | `adapted` | `lab2` | `State, search, answer, not_found` |
| `agent_basic.py` | `agent-example` | `adapted` | `lab3` | `llm, find_course, question` |
| `agent_memory.py` | optional, instead of `agent_basic.py` | `adapted` | `lab3` | `llm, find_course, question` |
| `agent_harness_guide.py` | `agent_harness-example` | `adapted` | `lab4` | `llm, find_course` |

`catalog.py` holds the data and is not a slide of its own.

## Input and output

- `building_blocks_model.py`: input is the question. It creates the `llm` for the examples
  that list `llm` under `depends_on`. The orchestration examples do not use it.
  `ChatOpenAI` reads the key from the environment variable `OPENAI_API_KEY`. Illustration: `AIMessage`, then
  an answer that is not based on the catalog, because the model has not received any tool.
- `building_blocks_tool.py`: input `{"course_id": "AI101"}`. Measured. It prints the tool's name and
  argument schema, then `{'title': 'מערכות סוכנים', 'prerequisites': ['CS100']}`. On the slide describe this in
  words, because Hebrew inside code is shown out of order.
- `building_blocks_loop.py`: input is the question. Illustration: an answer that names `CS100`.
- `orchestration_state.py`: input `{"course_id": "AI101"}`. The file only defines the state and three
  functions and prints nothing. Say that; the output belongs to `orchestration_graph.py`. Set
  `output_was_measured: false`.
- `orchestration_graph.py`: input `AI101`, then `XX999`. Measured: `CS100`, then `course not found`.
  No model is used.
- `agent_basic.py`: input is the question. Illustration: an answer that names `CS100`.
- `agent_memory.py`: input is the question, then "ומה שם הקורס הזה?" in the same `thread_id`.
  Illustration: the second answer names `מערכות סוכנים`.
- `agent_harness_guide.py`: input is the task to write a study guide. Illustration: a new file,
  `/guide.md`, inside `workspace`.
