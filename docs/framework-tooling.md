# Framework Tooling

## Purpose

This repo includes a minimal executable layer around the semantic
product-definition schema:

- schema validation
- graph integrity validation
- primary builder-view projection compilation
- development handoff projection

The goal is to keep the canonical model machine-checkable and make the builder
workspace derivable from the graph instead of hand-curated.

## Scripts

### Validate a model

```bash
python scripts/validate_framework_model.py examples/example-golf-league-manager-model.json
```

What it checks:

- JSON Schema validity against `docs/framework-schema.schema.json`
- unique canonical object IDs
- workflow step actor references
- workflow transition step references
- relationship endpoint existence
- relationship source/target type compatibility
- `derived_from` consistency between object fields and relationships
- decision resolution consistency

### Compile the builder view

```bash
python scripts/project_builder_view.py examples/example-golf-league-manager-model.json --output examples/example-golf-league-manager-builder-view.json
```

What it produces:

- global purpose frame
- model health metrics
- graph-aware navigation data
- capability slices
- readiness checks for each capability
- linked workflow, actor, data, integration, constraint, and decision context

### Render the builder view as HTML

```bash
python scripts/render_builder_view_html.py examples/example-golf-league-manager-builder-view.json --output examples/example-golf-league-manager-builder-view.html
```

This produces a static HTML document for human inspection of the projection:

- global purpose frame
- model health summary
- capability navigation sidebar
- full capability slices with workflows, actors, data, integrations, constraints, and decisions
- raw JSON details for each slice when deeper inspection is needed

### Generate a development handoff

```bash
python scripts/project_development_handoff.py examples/example-golf-league-manager-model.json --output examples/example-golf-league-manager-development-handoff.md
```

This produces a derived Markdown handoff for developers and AI coding agents:

- product brief
- implementation brief by capability slice
- workflow summary
- data model summary
- integration summary
- constraints and open decisions
- coding-agent handoff packet

The handoff script validates the canonical model before projection. It does not
mutate the model.

## Current Projection Contract

The builder projection is intentionally a derived artifact, not canonical truth.
It assumes:

- one root `purpose`
- explicit typed relationships
- capability-centered slice assembly
- computed readiness and health metrics

The projection currently targets the builder view described in
`docs/framework-builder-view.md`.

## Development Handoff Contract

The development handoff is also a projection, not canonical truth. It assumes:

- one validated canonical ProductGraph model
- explicit typed relationships
- capability-centered implementation context
- unresolved decisions surfaced before dependent implementation guidance

The output should be regenerated after canonical model changes.

## Dependency

The scripts require Python plus the `jsonschema` package:

```bash
python -m pip install --user jsonschema
```

## Recommended Next Step

If this tooling becomes a stable part of the repo, the next step should be to
add a small `tests/` suite with golden-file validation and projection checks for
multiple example models.
