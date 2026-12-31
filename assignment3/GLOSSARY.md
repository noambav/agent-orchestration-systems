# Deck Generator

A system in which an agent turns a short Brief into a checked Hebrew Deck that teaches the four abstraction levels of the course.

## Language

### Content

**Brief**:
The short input that starts a Run: audience, goals, Shared Scenario, Must-Show list, language, slide count and allowed Sources.
_Avoid_: prompt, request

**Source**:
A course lab or official documentation page that Slides may cite, identified by a source ID.
_Avoid_: reference, link

**Level**:
One of the four abstraction levels the Deck teaches: building blocks, orchestration, agent, and agent harness.
_Avoid_: layer, stage, tier

**Shared Scenario**:
The single example carried through all four Levels, with the same data and names in each.
_Avoid_: scenario, use case, demo

**Must-Show**:
Something specific to this Deck that at least one Slide has to display, listed in the Brief with the names that must appear.
_Avoid_: requirement, required topic

**Deck Plan**:
The short list, made before any Slide is written, of which Slides the Deck will have and what each one teaches.
_Avoid_: outline, table of contents

**Slide**:
The complete content of one slide: its Slide Type, title, Level or topic, body, speaker notes and source IDs. It says nothing about visual design.
_Avoid_: page, slide spec

**Slide Type**:
The kind of content a Slide holds, such as explanation, code or comparison. It determines which fields the Slide must have.
_Avoid_: template, slide kind

**Outline**:
The complete, ordered content of all the Slides in one Deck, not only their headings. A Deck can be built from an Outline alone, without the agent.
_Avoid_: spec, Deck Plan

### Result

**Deck**:
The PowerPoint file built from one Outline.
_Avoid_: presentation, slideshow

**Layout**:
The visual design used to draw one Slide Type, including the limits on how much text fits.
_Avoid_: template, theme

### Process

**Run**:
Everything that happens from one Brief until an Outcome is reached. It contains at most three Rounds.
_Avoid_: session, job

**Round**:
One Deck built and checked within a Run. The first Round is the initial build; an Outline corrected before any Deck exists does not count as a Round.
_Avoid_: attempt, iteration

**Repair Round**:
A Round after the first, which addresses all the Findings of the previous Round together. A Run has at most two.
_Avoid_: retry, fix

**Check**:
A deterministic rule that an Outline or a Deck either meets or breaks. A model's opinion is never a Check.
_Avoid_: evaluation, review

**Finding**:
One problem reported by a Check, naming what is wrong and the Slide it concerns, if any.
_Avoid_: error, issue, failure

**Outcome**:
How a Run ended: Passed, Repairs Exhausted, or Stopped (by the model-call limit or an error). Only Passed means the Deck met every Check.
_Avoid_: status, verdict
