# Viewing

Tools and specifications for turning a canonical product definition into readable, derived views.

- `framework-builder-view.md` defines the capability-centered builder view.
- `scripts/project_builder_view.py` compiles the canonical model into a builder-view JSON projection.
- `scripts/render_builder_view_html.py` renders that projection as a static, interactive HTML page.

## Generate a view

```bash
python viewing/scripts/project_builder_view.py examples/example-golf-league-manager-model.json --output output/golf-league-manager-builder-view.json
python viewing/scripts/render_builder_view_html.py output/golf-league-manager-builder-view.json --output output/golf-league-manager-builder-view.html
```

Future AI skills and reusable page templates for exploring framework models belong in this module. Generated files are written to `output/` by convention.
