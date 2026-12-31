# Lab 4: Deep Agents

Source id: `lab4`
Level: `agent_harness`
Licence: MIT, Copyright (c) 2025 Ed Donner. Code taken or adapted from it must be marked and must cite this id.

## Facts

- `create_deep_agent` wraps the agent in a harness for work with many steps.
- The lab names three built-in parts: a todo list for planning, a filesystem for files, and sub-agents called through the `task` tool.
- `FilesystemBackend(root_dir=sandbox, virtual_mode=True)` makes the agent's `/` a real folder on disk.
- A skill is a folder with a `SKILL.md`. Only its name and description enter the system prompt; the agent reads the whole file with `read_file` when it decides the skill is relevant.
- A sub-agent has its own context, and may have its own tools, model and skills.
- The lab says that for a quick question with one or two tools, `create_agent` is the right choice and a deep agent is too much.

## Limits and responsibilities

- A plan or a file written by the agent is not proof that the content is right. The developer checks it.
- The lab builds a single slide with a `create_slide` tool; this project extends the idea to a whole deck.
