# Contributing

This project is a compact semantic product-definition schema plus reference
tooling. Contributions should preserve the distinction between canonical model
truth and derived projections.

## Principles

- Keep the core schema stable unless there is a concrete modeling gap.
- Prefer adding examples or derived tooling before expanding the canonical
  schema.
- Treat builder views, HTML renderings, and future agent packets as generated
  artifacts.
- Keep object and relationship vocabularies controlled; do not add synonyms
  unless they express materially different semantics.
- Use examples to prove schema changes across more than one domain.

## Local Validation

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

Validate the included examples:

```bash
python design/scripts/validate_framework_model.py examples/example-golf-league-manager-model.json
python design/scripts/validate_framework_model.py examples/example-vendor-onboarding-portal-model.json
```

Regenerate a builder view after changing a canonical model:

```bash
python viewing/scripts/project_builder_view.py examples/example-golf-league-manager-model.json --output output/example-golf-league-manager-builder-view.json
python viewing/scripts/render_builder_view_html.py output/example-golf-league-manager-builder-view.json --output output/example-golf-league-manager-builder-view.html
```

## Pull Request Expectations

- Explain whether a change affects the schema, examples, tooling, or generated
  projections.
- If a canonical example model changes, regenerate its builder JSON and HTML.
- If the schema changes, update both `core/schema/framework-schema.md` and
  `core/schema/framework-schema.schema.json`.
- Avoid committing local BMAD, agent, or Codex runtime files.
