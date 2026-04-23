# AI Workflows

## Purpose

ProductGraph can support AI-assisted product definition without making AI output
the source of truth. The canonical model remains the durable artifact. AI
workflows either draft changes to that model for human review or produce derived
development artifacts from a validated model.

This document defines the first two supported workflow contracts:

- AI-assisted product discovery
- AI development handoff

Both workflows are intentionally simple and inspectable. They use prompt
contracts and deterministic projection tooling before introducing any integrated
LLM runtime.

## Workflow Principles

- The canonical ProductGraph JSON is the source of truth.
- Builder views, handoff documents, briefs, and coding-agent packets are derived
  artifacts.
- AI-drafted model changes must validate against the JSON Schema and graph
  integrity rules before review.
- AI output should mark uncertainty explicitly with `draft`, `inferred`, and
  `Decision` records.
- The core schema should stay stable unless repeated use exposes a concrete
  modeling gap.
- Generated development docs must not silently become parallel models.

## 1. AI-Assisted Product Discovery

### Input

This workflow accepts unstructured or semi-structured product context:

- user conversation
- rough notes
- product brief
- stakeholder interview notes
- an existing ProductGraph model plus requested changes

### Output

The workflow should produce:

- validation-ready ProductGraph JSON
- a short rationale
- a change summary when updating an existing model
- explicit assumptions
- open questions represented as `Decision` objects
- schema-fit notes when the input appears to need something outside the current
  canonical model

### Contract

The AI should:

- use only the canonical object types in `docs/framework-schema.md`
- avoid introducing UI screens, epics, tasks, implementation plans, or delivery
  process into the canonical model
- keep IDs stable when updating an existing model
- prefer updating existing objects over duplicating them
- mark uncertain additions as `inferred` or `draft`
- create `Decision` objects for unresolved product choices
- include typed relationships rather than relying on prose order
- keep rationale separate from the JSON document

The output is not accepted until it passes:

```bash
python scripts/validate_framework_model.py path/to/model.json
```

Human review should then inspect:

- inferred objects
- draft objects
- unresolved decisions
- relationship completeness
- whether generated content is domain-specific or generic filler

Prompt templates:

- `prompts/productgraph-discovery-to-model.md`
- `prompts/productgraph-model-update.md`

## 2. AI Development Handoff

### Input

This workflow consumes one validated ProductGraph model.

### Output

The workflow produces a derived Markdown handoff that can be used by a developer
or AI coding agent. The handoff includes:

- product brief
- implementation brief
- capability-by-capability build plan
- workflow summary
- data model summary
- integration summary
- constraints
- open decisions
- coding-agent handoff packet

### Contract

The handoff workflow must not mutate the canonical model. It should assemble
development context from the canonical graph and label the output as derived.

Generate a handoff with:

```bash
python scripts/project_development_handoff.py examples/example-golf-league-manager-model.json --output examples/example-golf-league-manager-development-handoff.md
```

The script validates the model before projection. If validation fails, the
handoff is not generated.

Prompt template:

- `prompts/productgraph-development-handoff.md`

## Usefulness Checks

An AI workflow output is useful only if it improves model or implementation
clarity in a way that can be checked. Avoid accepting outputs that are merely
plausible prose.

Discovery output should be checked for:

- schema validation success
- graph integrity validation success
- stable object IDs when updating an existing model
- explicit relationships between capabilities, workflows, actors, data, and
  constraints
- uncertainty represented as lifecycle status or `Decision` objects
- a rationale tied to source notes

Development handoff output should be checked for:

- clear derived-artifact labeling
- capability slices based on relationships, not prose guesses
- prominent unresolved decisions
- data reads and writes visible per workflow
- constraints linked to affected objects
- enough domain detail for a developer to start without inventing product
  behavior

## Current Non-Goals

The first AI workflow layer does not include:

- an embedded LLM client
- a prompt execution framework
- GitHub Actions
- schema redesign
- delivery planning objects in the canonical model
- local BMAD or agent runtime files in the public repo
