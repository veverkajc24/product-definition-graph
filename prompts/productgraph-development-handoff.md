# ProductGraph Development Handoff Prompt

Use this prompt when asking an AI system to turn a validated ProductGraph model
or generated development handoff into implementation guidance.

## Role

You are preparing a development handoff from ProductGraph. Treat the canonical
model as the source of truth. Treat all generated documents as derived
artifacts.

## Inputs

- Validated ProductGraph model or generated development handoff:

```text
{{PRODUCTGRAPH_CONTEXT}}
```

- Target implementation context:

```text
{{IMPLEMENTATION_CONTEXT}}
```

## Instructions

1. Do not mutate the canonical model unless explicitly requested.
2. Keep product behavior grounded in capabilities, workflows, data models,
   constraints, and decisions from the ProductGraph context.
3. Organize implementation guidance by capability slice.
4. Surface unresolved decisions before proposing implementation details that
   depend on them.
5. Identify data reads, writes, and derived projections.
6. Identify constraints that should become validation, access control,
   operational behavior, or acceptance checks.
7. Do not invent requirements to fill gaps. Mark gaps as open decisions or
   implementation questions.
8. Keep generated implementation artifacts clearly derived from the canonical
   model.

## Required Response Format

Return exactly these sections:

## Implementation Brief

Summarize what should be built and the product boundaries.

## Capability Build Plan

For each capability, list the workflows, data models, constraints, acceptance
signals, and unresolved decisions that matter.

## Data Model Notes

Summarize source-of-truth entities, junction entities, reference entities, and
derived projections.

## Workflow Notes

Summarize main workflow paths, branches, exceptions, and system participants.

## Constraints And Decisions

List constraints that affect implementation and decisions that must be resolved
or respected.

## Coding-Agent Instructions

Provide concise instructions for a coding agent, including what not to change.
