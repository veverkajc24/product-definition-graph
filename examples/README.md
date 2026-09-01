# Examples

This folder contains canonical product-definition models plus generated builder
views. The JSON model is the source of truth; builder JSON and HTML files are
derived artifacts.

## Golf League Manager

Files:

- [Model narrative](example-golf-league-manager-model.md)
- [Canonical JSON](example-golf-league-manager-model.json)
- [Builder projection](example-golf-league-manager-builder-view.json)
- [Builder HTML](example-golf-league-manager-builder-view.html)

Use this example first. It demonstrates a compact structured application with
event planning, attendance workflows, scoring, leaderboard rollups, reminders,
and explicit product decisions.

## Vendor Onboarding Portal

Files:

- [Model narrative](example-vendor-onboarding-portal-model.md)
- [Canonical JSON](example-vendor-onboarding-portal-model.json)
- [Builder projection](example-vendor-onboarding-portal-builder-view.json)
- [Builder HTML](example-vendor-onboarding-portal-builder-view.html)

Use this example as the medium-complexity stress test. It exercises policy,
review loops, external participants, verification steps, downstream activation,
and unresolved modeling decisions.

## Validate Examples

```bash
python design/scripts/validate_framework_model.py examples/example-golf-league-manager-model.json
python design/scripts/validate_framework_model.py examples/example-vendor-onboarding-portal-model.json
```

## Regenerate Builder Views

```bash
python viewing/scripts/project_builder_view.py examples/example-golf-league-manager-model.json --output output/example-golf-league-manager-builder-view.json
python viewing/scripts/render_builder_view_html.py output/example-golf-league-manager-builder-view.json --output output/example-golf-league-manager-builder-view.html

python viewing/scripts/project_builder_view.py examples/example-vendor-onboarding-portal-model.json --output output/example-vendor-onboarding-portal-builder-view.json
python viewing/scripts/render_builder_view_html.py output/example-vendor-onboarding-portal-builder-view.json --output output/example-vendor-onboarding-portal-builder-view.html
```
