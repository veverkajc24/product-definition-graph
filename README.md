# Software Product Definition Framework

A schema-driven framework for describing the connected blueprint of a small-to-medium software product: its purpose, capabilities, workflows, actors, data models, integrations, constraints, decisions, and typed relationships.

The canonical model is the source of truth. Views, validation reports, and other artifacts are generated from it rather than maintained as parallel definitions.

## Repository structure

- [core](core): stable framework definitions, the JSON Schema, and shared graph validation/projection library.
- [design](design): authoring and integrity-validation tools for turning an idea into a sound product definition.
- [viewing](viewing): builder-view specification plus projection and HTML rendering tools for reading a definition interactively.
- [examples](examples): prebuilt canonical product definitions and their published reference views.
- [output](output): ignored local destination for newly generated artifacts.

## Canonical model

The framework models these object types: `Purpose`, `Capability`, `Workflow`, `Actor`, `DataModel`, `Integration`, `Constraint`, and `Decision`.

The controlled relationship vocabulary connects them with `frames`, `serves`, `realized_by`, `involves`, `reads`, `writes`, `depends_on`, `integrates_with`, `applies_to`, `affects`, `resolves`, and `derived_from`.

Read the full definition in [core/schema/framework-schema.md](core/schema/framework-schema.md), and use [core/schema/framework-schema.schema.json](core/schema/framework-schema.schema.json) for machine validation.

## Quickstart

```bash
python -m pip install -r requirements.txt
python design/scripts/validate_framework_model.py examples/example-golf-league-manager-model.json
python viewing/scripts/render_model_html.py examples/example-golf-league-manager-model.json --output output/example-golf-league-manager.html
```

Validation warnings identify duplicate relationships and objects without any canonical relationship edges. These warnings do not make a model invalid, but they highlight graph gaps that can leave an object disconnected in generated views.

## Example products

Start with the [Golf League Manager](examples/example-golf-league-manager-model.md) for a compact end-to-end definition, then examine the [Vendor Onboarding Portal](examples/example-vendor-onboarding-portal-model.md) for a more policy- and review-heavy application.

## Scope

This framework is intended for structured business applications, internal tools, and micro-SaaS products. It intentionally does not treat delivery planning, sprint work, implementation details, or UI page catalogs as canonical product truth.