# LangChain: Agents

Source id: `langchain-agents`
Level: `agent`
Documentation page. Describe it in your own words; do not copy paragraphs.

## Facts

- The page defines an agent as a model calling tools in a loop until a task is complete.
- The prompt, the tools and the middleware around the loop shape the model's behaviour.
- `AgentState` is a typed dictionary with the conversation history and any custom fields.
- With a checkpointer, reusing the same `thread_id` continues the same conversation.

## Limits and responsibilities

- The page describes the current release. This project uses langchain 1.3.4.
