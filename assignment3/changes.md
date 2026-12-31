# Changes

No slide, Outline, PPTX or PDF was edited by hand. Every correction was made in the Brief, the Skill, the examples or the code, and then the agent wrote the whole deck again.

## Prepared by hand

- The slide layouts, colours and fonts
- The JSON schema of the slides, the checks and the tests
- The Skill and the Brief
- The list of sources, their fact sheets, and the code examples adapted from the labs

## Written by the agent

- The plan and the content of all 24 slides, including the speaker notes
- The corrections to slides that a check reported

The PPTX is drawn from that content by code. The PDF was exported from the PPTX with LibreOffice.

## Changes between Runs

### Before the first complete Run

Short trials and early Runs with Gemini models showed these problems. Several of these Runs stopped because the quota of the free plan was used up. Their folders are not submitted.

| Problem | Change |
|---|---|
| Arabic letters appeared inside Hebrew words | New integrity check |
| The slides did not say what is saved between calls | The `<level>-use` slide must have four fixed headings, and a check enforces them |
| Sources were cited without being read | New grounding check |
| Code with 14 lines did not fit, although the Skill allowed it | More room for code in the layout; every example is now tested in it |
| Python dictionaries with Hebrew inside were shown in the wrong order | New rule in the Skill and new check |
| The deck could be built while findings were open | `build_deck` now refuses |
| The per-minute quota stopped Runs | Limit on requests per minute, and waiting before a retry |

The model was then changed to Claude Sonnet 5.6.

### Run 20261231-182236: passed

The review of the slides found problems that the checks could not see.

| Problem | Change |
|---|---|
| `llm` was used in the examples, but the deck never showed how it is created | New tested example with `ChatOpenAI` |
| The message types were not explained | The Brief has a new `must_show` list, and a check enforces it |
| Two comparison tables repeated each other | The Skill asks for one table |
| The Skill contained details of this deck, such as the course name | They were removed; they belong to the Brief and the examples |

### Run 20261231-195143: passed

| Problem | Change |
|---|---|
| The slide about choosing a Level started with the most complex one | New rule in the Skill: from simple to complex |
| A slide said that all the examples use `llm`, which is wrong for the graph example. The sentence came from the Brief | The Brief and the examples guide were corrected, and the Skill has a rule about such claims |

### Run 20261231-202901: passed, submitted

Both problems were fixed. One small flaw was left: the word "להמחשה" is repeated on four code slides.

After this Run only the notebook, the documents, the list of packages and the PDF step changed. The Brief, the Skill, the examples and the builder are the ones that produced the deck.
