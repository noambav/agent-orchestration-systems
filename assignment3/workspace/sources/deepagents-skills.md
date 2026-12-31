# Deep Agents: Skills

Source id: `deepagents-skills`
Level: `agent_harness`
Documentation page. Describe it in your own words; do not copy paragraphs.

## Facts

- A skill is a folder with a `SKILL.md`: YAML frontmatter with `name` and `description`, then instructions.
- Progressive disclosure has three stages: name and description at startup, the full `SKILL.md` when the skill is relevant, and files under `references/` only when the instructions ask for them.
- The description should say what the skill does and when to use it, because it is all the agent sees at first.
- The page recommends keeping the body of `SKILL.md` under 5,000 tokens.

## Limits and responsibilities

- A skill is text that the model may follow or ignore. Rules that must hold need a check in code.
- This project passes the parent folder, `skills=["/skills/"]`, as in Lab 4.
