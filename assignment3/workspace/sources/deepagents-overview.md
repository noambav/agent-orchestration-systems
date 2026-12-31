# Deep Agents: Overview

Source id: `deepagents-overview`
Level: `agent_harness`
Documentation page. Describe it in your own words; do not copy paragraphs.

## Facts

- Deep Agents is an agent harness for complex work with many steps, built on LangChain and LangGraph.
- It adds a virtual filesystem, sub-agents with separate context windows, and automatic summarization of long histories.
- Skills and task planning are described as optional capabilities.

## Limits and responsibilities

- **Version difference:** the page describes a newer release, where the `write_todos` planning tool must be switched on. This project uses deepagents 0.6.8, where `write_todos` is included by default. Say which version you mean.
- In 0.6.8 the default tools are `write_todos`, `ls`, `read_file`, `write_file`, `edit_file`, `glob`, `grep` and `task`.
