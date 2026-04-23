# Examples

This folder contains canonical product-definition models plus generated builder
views. The JSON model is the source of truth; builder JSON and HTML files are
derived artifacts. Development handoff Markdown files are also derived artifacts.

## Golf League Manager

Files:

- [Model narrative](example-golf-league-manager-model.md)
- [Canonical JSON](example-golf-league-manager-model.json)
- [Builder projection](example-golf-league-manager-builder-view.json)
- [Builder HTML](example-golf-league-manager-builder-view.html)
- [Development handoff](example-golf-league-manager-development-handoff.md)

Use this example first. It demonstrates a compact structured application with
event planning, attendance workflows, scoring, leaderboard rollups, reminders,
and explicit product decisions.

## Vendor Onboarding Portal

Files:

- [Model narrative](example-vendor-onboarding-portal-model.md)
- [Canonical JSON](example-vendor-onboarding-portal-model.json)
- [Builder projection](example-vendor-onboarding-portal-builder-view.json)
- [Builder HTML](example-vendor-onboarding-portal-builder-view.html)
- [Development handoff](example-vendor-onboarding-portal-development-handoff.md)

Use this example as the medium-complexity stress test. It exercises policy,
review loops, external participants, verification steps, downstream activation,
and unresolved modeling decisions.

## Validate Examples

```bash
python scripts/validate_framework_model.py examples/example-golf-league-manager-model.json
python scripts/validate_framework_model.py examples/example-vendor-onboarding-portal-model.json
```

## Regenerate Builder Views

```bash
python scripts/project_builder_view.py examples/example-golf-league-manager-model.json --output examples/example-golf-league-manager-builder-view.json
python scripts/render_builder_view_html.py examples/example-golf-league-manager-builder-view.json --output examples/example-golf-league-manager-builder-view.html

python scripts/project_builder_view.py examples/example-vendor-onboarding-portal-model.json --output examples/example-vendor-onboarding-portal-builder-view.json
python scripts/render_builder_view_html.py examples/example-vendor-onboarding-portal-builder-view.json --output examples/example-vendor-onboarding-portal-builder-view.html
```

## Regenerate Development Handoffs

```bash
python scripts/project_development_handoff.py examples/example-golf-league-manager-model.json --output examples/example-golf-league-manager-development-handoff.md
python scripts/project_development_handoff.py examples/example-vendor-onboarding-portal-model.json --output examples/example-vendor-onboarding-portal-development-handoff.md
```
