# Deep Agents: Backends

Source id: `deepagents-backends`
Level: `agent_harness`
Documentation page. Describe it in your own words; do not copy paragraphs.

## Facts

- A backend decides where the agent's files are kept.
- The default, `StateBackend`, keeps files in the graph state of one conversation thread.
- `FilesystemBackend` reads and writes real files under `root_dir`.
- `virtual_mode=True` blocks `..`, `~` and absolute paths outside `root_dir`.

## Limits and responsibilities

- The default `virtual_mode=False` gives no protection, even when `root_dir` is set.
- `virtual_mode=True` gives no protection if the agent also has a shell.
- It restricts the agent's file tools only. A custom tool must check its own paths.
