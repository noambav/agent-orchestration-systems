# Assignment 3: an agent that writes a checked Hebrew deck

A Deep Agent turns a short Brief into a Hebrew PowerPoint deck about the four LangChain levels: building blocks, orchestration, agent, and agent harness. The agent writes the content of each slide as JSON. Python code draws the slides, checks them, and limits how many times the agent may repair them.

## Submitted files

| What | Where |
|---|---|
| Notebook | [assignment_03.ipynb](assignment_03.ipynb) |
| Deck (PPTX) | [four-levels.pptx](workspace/runs/20261231-202901/round-1/four-levels.pptx) |
| Deck (PDF) | [four-levels.pdf](workspace/runs/20261231-202901/round-1/four-levels.pdf) |
| Final Outline | [outline.json](workspace/runs/20261231-202901/round-1/outline.json) |
| Check report of the saved file | [four-levels-report.json](workspace/runs/20261231-202901/round-1/four-levels-report.json) |
| Report of the Run, with every check and correction | [run-report.json](workspace/runs/20261231-202901/run-report.json) |
| Log of every model call and tool call | [log.jsonl](workspace/runs/20261231-202901/log.jsonl) |
| Brief | [brief.json](workspace/brief.json) |
| Skill | [SKILL.md](workspace/skills/four-levels-he-deck/SKILL.md) and [slide-types.md](workspace/skills/four-levels-he-deck/references/slide-types.md) |
| Sources | [sources.json](workspace/sources.json), with a fact sheet for each in [sources/](workspace/sources) |
| Builder and checks | [deck_generator/](deck_generator) |
| Tests | [tests/](tests) |
| Changes made between Runs | [changes.md](changes.md) |

You can open the PPTX and PDF without installing anything. The project's terms, such as Brief, Outline and Round, are defined in [GLOSSARY.md](GLOSSARY.md).

## How it works

1. The agent gets one task: create the deck described in `/brief.json`.
2. It reads the Skill, the Brief, the source fact sheets and the tested code examples.
3. It writes a short plan, and then one JSON file per slide.
4. It calls `assemble_outline`, which merges the files into `outline.json` and checks them. The agent corrects its files until there are no findings.
5. It calls `build_deck`, which draws the PPTX, saves it once, reopens it and checks the saved file.
6. If the saved file fails a check, a Repair Round starts in a new folder. At most two are allowed.

The agent can write only its plan and its slide files, inside the folder of the current Round. It has no helper agents.

## Installation

You need [uv](https://docs.astral.sh/uv/). It installs Python 3.12 if it is missing, and the exact package versions in `uv.lock`.

```bash
uv sync --locked
```

Run all commands from this folder.

## Way 1: build and check locally, without a model

No key is needed and nothing is paid. This builds a new PPTX from the submitted Outline and checks it:

```bash
uv run python -m deck_generator /runs/20261231-202901/round-1/outline.json rebuilt.pptx
```

The path starts at the `workspace` folder. The new file and its report are saved next to the Outline. An existing file is never overwritten, so use a new name each time.

The notebook also needs no key by default. It shows the saved Run, repeats the build and the checks, and demonstrates three deliberate failures:

```bash
uv run jupyter nbconvert --to notebook --execute --inplace assignment_03.ipynb
```

Run the tests, which use a scripted model instead of a paid one:

```bash
uv run pytest
```

## Way 2: the full agent

This calls a paid model. Copy `.env.example` to `.env` and fill it in:

| Variable | Meaning |
|---|---|
| `LLM_MODEL` | The model, as `provider:model`. The submitted deck used `anthropic:claude-sonnet-5-6`. The packages for `anthropic`, `google_genai` and `openai` are installed. |
| `LLM_API_KEY` | The key of that provider |
| `LLM_REQUESTS_PER_MINUTE` | Optional, 12 by default |

```bash
uv run python -m deck_generator.agent
```

Each Run gets a new folder under `workspace/runs`. The submitted Run made 6 model calls and used 142,107 input tokens and 17,253 output tokens.

To run the agent from the notebook instead, set `RUN_AGENT=1` before starting it.

## Limits of a Run

- At most two Repair Rounds after the first build.
- At most 150 model calls and 30 minutes. `--model-calls` and `--minutes` change these.
- No model is used as an evaluator, so there are no evaluator calls to count.

A Run ends as `passed`, `repairs_exhausted` (the remaining findings are listed) or `stopped` (a limit or an error). Only `passed` means that every check passed.

## What is checked

| Check | Examples |
|---|---|
| Structure | Every slide has the fields its type needs |
| Coverage | The slide count in the Brief, unique IDs, four Levels with at least three slides each, everything listed in `must_show` |
| Integrity | Notes and sources are present, the code parses, no placeholders, no code mixed into Hebrew text |
| Grounding | Cited sources were read, and the code is an exact copy of a tested example |
| File match | The saved PPTX opens and has the same slide count, titles and notes as the Outline |
| Readability | Shapes are inside the slide, the text fits, fonts are large enough, Hebrew is right-to-left and code is left-to-right |

These checks are ordinary code. They cannot tell whether an explanation is correct or clear, so the slides also have to be read.

## PDF

The PDF was exported from the PPTX with LibreOffice 26.8.3.1 and was not edited. Export is a separate step and is not part of the code. The notebook checks that every page has the same letters and digits as the matching slide. After a new Run, open the PPTX in PowerPoint or LibreOffice and export it to PDF under the same name.

## Known limitations

- The Skill, the coverage check and the slide design are written for these four Levels. Another topic would need changes to all three.
- Examples that call a model were tested only with a scripted model. Their outputs are marked as illustrations on the slides.
- No Repair Round has been needed with a real model so far. In the submitted Run the agent corrected one slide before the build. The Repair Rounds are tested with a scripted model.
- The slides were reviewed as rendered by LibreOffice. PowerPoint may break lines differently.
- The word "להמחשה" is repeated on four code slides.
- Two Runs of the same Brief give different texts, because a model writes them.

## Versions

Python 3.12.13, deepagents 0.6.8, langchain 1.3.4, langchain-core 1.4.2, langchain-anthropic 1.4.4, langgraph 1.2.4, pydantic 2.13.3, python-pptx 1.0.2. All other versions are in `uv.lock`.

## Sources and licence

The code examples in `workspace/examples` are adapted from the course labs, [ed-donner/agents](https://github.com/ed-donner/agents/tree/f940128bf4bd671159a85ff9cdecb18faebbe300/4_langchain_langgraph), MIT licence, Copyright (c) 2025 Ed Donner. Every code slide says whether its code is copied, adapted or new. The official documentation pages are listed in `workspace/sources.json`.
