# Semantic Product Definition Framework

A compact, schema-driven framework for defining small-to-medium structured
software products in a canonical graph, then validating that graph and
projecting it into builder-facing views.

The core idea is simple:

- the canonical model is the source of truth
- projections are derived artifacts, not parallel models
- the framework describes the application itself, not the delivery plan used to
  build it

## What This Repo Is

This repo contains:

- a human-readable schema spec
- a machine-readable JSON Schema
- example models in multiple domains
- validation, projection, and HTML rendering scripts

The framework is designed to capture durable product truth in a typed graph:

- purpose
- capabilities
- workflows
- actors
- data models
- integrations
- constraints
- decisions
- typed relationships between them

## Who It Is For

This is a good fit for:

- product builders and analysts defining structured application behavior
- developers who want workflows, data models, constraints, and unknowns to be
  explicit before implementation
- AI-assisted product-definition workflows that need a machine-checkable model

Best fit domains:

- micro-SaaS
- internal tools
- workflow and data-centric business applications

## What It Is Not

This repo is intentionally **not**:

- a delivery planning or sprint workflow system
- a task or story decomposition framework
- a UI-first screen catalog or form-spec system
- a general-purpose modeling framework for all software domains
- a full application generator or architecture suite

UI screens, forms, and page catalogs are treated as **derived views**, not
canonical truth.

## What The Schema Models

The schema models the application through these canonical object types:

- `Purpose`
- `Capability`
- `Workflow`
- `Actor`
- `DataModel`
- `Integration`
- `Constraint`
- `Decision`

It also defines a controlled relationship vocabulary including:

- `frames`
- `serves`
- `realized_by`
- `involves`
- `reads`
- `writes`
- `depends_on`
- `integrates_with`
- `applies_to`
- `affects`
- `resolves`
- `derived_from`

## Quickstart

Install the only required Python dependency:

```bash
python -m pip install -r requirements.txt
```

Run the full loop on the golf example:

```bash
python scripts/validate_framework_model.py examples/example-golf-league-manager-model.json
python scripts/project_builder_view.py examples/example-golf-league-manager-model.json --output examples/example-golf-league-manager-builder-view.json
python scripts/render_builder_view_html.py examples/example-golf-league-manager-builder-view.json --output examples/example-golf-league-manager-builder-view.html
```

That gives you:

- schema validation
- graph integrity validation
- a compiled builder-view projection
- a static HTML builder view for human inspection

Validate all included examples:

```bash
python scripts/validate_framework_model.py examples/example-golf-league-manager-model.json
python scripts/validate_framework_model.py examples/example-vendor-onboarding-portal-model.json
```

## Recommended Demo Path

Start with the golf example:

- [Golf League Manager model](examples/example-golf-league-manager-model.md)
- [Golf League Manager canonical JSON](examples/example-golf-league-manager-model.json)
- [Golf League Manager builder HTML](examples/example-golf-league-manager-builder-view.html)

Why lead with golf:

- it is the clearest end-to-end proof of the schema
- it shows the full chain from purpose to decisions in a compact domain
- it includes branching workflows and a derived projection without becoming
  policy-heavy

Then move to the vendor onboarding example:

- [Vendor Onboarding Portal model](examples/example-vendor-onboarding-portal-model.md)
- [Vendor Onboarding Portal canonical JSON](examples/example-vendor-onboarding-portal-model.json)
- [Vendor Onboarding Portal builder HTML](examples/example-vendor-onboarding-portal-builder-view.html)

Why it matters:

- it stress-tests policy, review loops, external parties, and downstream
  activation
- it shows the same schema working in a more control-heavy application domain

## How To Read The Examples

The best reading order is:

1. Purpose
2. Core capabilities
3. Key workflows
4. Relevant actors
5. Important data models
6. Constraints and decisions

Watch for the distinction between:

- **source-of-truth records** such as request, event, profile, scorecard
- **derived projections** such as leaderboard rows or vendor status snapshots

## Repo Contents

- [framework-schema.md](docs/framework-schema.md)
  Human-readable schema specification
- [framework-schema.schema.json](docs/framework-schema.schema.json)
  Machine-readable JSON Schema for canonical documents
- [framework-builder-view.md](docs/framework-builder-view.md)
  Definition of the primary builder-facing workspace
- [framework-tooling.md](docs/framework-tooling.md)
  Tooling overview and usage
- [examples](examples)
  Example canonical models and generated builder views
- [scripts](scripts)
  Validation, projection, and rendering scripts

## Validation And Tooling

Current tooling includes:

- schema validation against `framework-schema.schema.json`
- graph integrity checks beyond raw schema shape
- builder-view projection compilation
- static HTML rendering of builder-view projections

Core scripts:

- [validate_framework_model.py](scripts/validate_framework_model.py)
- [project_builder_view.py](scripts/project_builder_view.py)
- [render_builder_view_html.py](scripts/render_builder_view_html.py)

## Current Status

The schema is intentionally compact and controlled.

The core schema is in a strong place for structured business applications, but
some areas are still deliberately left as future extensions rather than forced
into the canonical model:

- audit and history
- scheduling and recurrence
- notification policy
- financial and compliance-specific modules
- AI execution packet generation

The current position of the repo should be:

- strong on canonical structure
- strong on validation and projection
- early on authoring workflows and interactive tooling

## Recommended Publishing Strategy

If you publish this repo externally, lead with it as:

> A semantic product-definition standard and reference toolkit for structured
> applications.

Do not lead with:

- "framework for all software"
- "AI software generator"
- "replacement for PRDs, planning, and architecture"

The narrower and more defensible story is better.

## Likely Next Steps

The most practical next moves are:

- add a publish-facing project page or docs site
- build an AI-assisted authoring workflow on top of the canonical model
- add one or two more example domains
- define a clear extension policy for domain-specific modules

The highest-leverage product direction is probably a **hybrid authoring model**:

- users start from conversation or rough notes
- AI drafts or updates the canonical model
- humans review and refine it in the builder view
- downstream projections are generated for builders, developers, and agents
