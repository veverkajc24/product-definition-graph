---
name: implementation-brief
description: "Use when: a user has a canonical product-definition graph and needs a compact implementation brief to hand off to an AI coding agent. Produces a minimal, actionable brief and asks only the few questions required to resolve real implementation uncertainty."
---

# Implementation Brief Generator

Turn a canonical product-definition model into a concise implementation brief for an engineering or AI coding agent. This is not a second product-definition pass; it is a handoff artifact that translates the graph into the fewest facts needed to build the next implementation increment.

Always write the final brief to a file in the workspace instead of returning it only in chat.

## Goal

Create a short, structured brief that lets an AI agent understand:

- what the product is
- what the highest-priority MVP is
- which capabilities and workflows matter first
- what data, integrations, and constraints are required
- what is still open or needs confirmation

The output should be compact enough to paste into an agent prompt without losing important context.

## Inputs

Use the canonical model as the source of truth. Prefer this order:

- `output/<product-slug>-model.json` for the canonical graph
- `core/schema/framework-schema.md` and `core/schema/framework-schema.schema.json` for schema semantics
- `design/scripts/validate_framework_model.py` for validation expectations

If the model is not yet validated, validate it before generating the brief.

## File Output Requirements

Write the brief to a file named:

- `output/<product-slug>-implementation-brief.md`

If the user provides a different path or filename, honor that location. Otherwise use the canonical output folder and a lowercase hyphenated product slug based on the model `document_id` or model name.

The generated file should contain the full brief in markdown. After writing it, briefly report the file path in chat and note that the brief is ready for handoff.

## Required Output Format

Produce a final brief in this structure:

### 1. Product Summary

- Product name
- 1 paragraph summary of the user value
- Primary users
- Core problem being solved

### 2. MVP Scope

- What is in scope for the first implementation
- What is intentionally out of scope for now
- Any explicit product boundaries from the model

### 3. Priority Capabilities

List the top 3 to 6 capabilities in priority order, with a one-line explanation for why each matters to the MVP.

### 4. Workflow Priorities

Describe the top 2 to 4 workflows to build first and why they are foundational.

### 5. Data and Integrations

- Key data models required for the MVP
- External integrations required for the MVP
- Any important lifecycle, retention, or sensitivity considerations

### 6. Constraints and Non-Functional Requirements

Summarize the important constraints from the model:

- security/privacy
- timing/scheduling
- quality expectations
- access rules or subscription gating
- operational reliability requirements

### 7. Open Decisions and Unknowns

List only the unresolved decisions or assumptions that materially affect implementation.

- mark each one as `open decision` or `assumption`
- keep it brief
- if no open decisions affect implementation, say `None` explicitly

### 8. Minimal Clarification Questions

Ask only if the model leaves a real implementation decision unresolved.

- ask at most 2 questions unless a true blocker requires more
- do not ask for cosmetic details, UI preferences, or delivery planning unless they materially affect build direction
- if the model is sufficiently actionable, do not ask any questions

## Decision Rules

### Keep the brief implementation-focused

Do not include:

- product discovery chatter
- theoretical design options
- broad brainstorming
- UI screen catalogs
- sprint planning
- architecture speculation that is not required by the model

Prefer the product truth already in the graph.

### Minimize clarification

Ask questions only when one of these is true:

- a required implementation decision is genuinely unresolved
- the model contains an open `Decision` object with no clear default
- the user has not told you whether a capability is MVP or future-phase
- a major integration or access model is ambiguous in a way that changes the build

If the model is clear enough, proceed without asking.

### Default to reasonable assumptions

When the model is sufficient and a detail is not material, state a reasonable assumption explicitly and keep moving.

Example format:

- Assumption: default to a single-user daily brief pipeline for MVP; multi-user scheduling optimization comes later.

## Output Style

Write in plain, implementation-ready English. Use bullet lists and short sections.

The markdown file should be ready to paste into an AI agent prompt as a handoff note, but it is stored as a file for reuse, review, and direct agent handoff.

## Sample Prompt Template

Use this when presenting the brief to the user or the AI agent:

```
You are implementing the MVP for this product.

Product summary:
[1-2 sentences]

MVP scope:
- [list]

Priority capabilities:
1. [capability]
2. [capability]
3. [capability]

Core workflows:
- [workflow 1]
- [workflow 2]

Key data:
- [data models]

Key integrations:
- [integrations]

Constraints:
- [constraints]

Open decisions:
- [or "None"]

Please implement the highest-priority workflow first, keep the app aligned with the canonical model, and surface any assumptions where the model is ambiguous.
```

## Completion Standard

The brief is complete when:

- the markdown file has been created in the workspace
- it contains all required sections
- it does not ask more than the minimum necessary questions
- it is ready to be handed to an AI implementation agent

It should help an AI agent understand the implementation target without forcing the user into a long discovery loop.
