from __future__ import annotations

import argparse
import html
import json
from pathlib import Path
from typing import Any


COLLECTIONS = (
    ("capabilities", "Capabilities"),
    ("workflows", "Workflows"),
    ("actors", "Actors"),
    ("data_models", "Data Models"),
    ("integrations", "Integrations"),
    ("constraints", "Constraints"),
    ("decisions", "Decisions"),
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Render a canonical product-definition JSON model as an HTML document."
    )
    parser.add_argument("model", help="Path to the canonical model JSON file.")
    parser.add_argument(
        "--output",
        help="Output HTML path. Defaults to output/<model-name>.html.",
    )
    return parser.parse_args()


def esc(value: Any) -> str:
    return html.escape("" if value is None else str(value), quote=True)


def render_value(value: Any) -> str:
    if isinstance(value, list):
        if not value:
            return "<span class=\"muted\">None</span>"
        return "<ul>" + "".join(f"<li>{render_value(item)}</li>" for item in value) + "</ul>"
    if isinstance(value, dict):
        return "<dl>" + "".join(
            f"<dt>{esc(key)}</dt><dd>{render_value(item)}</dd>"
            for key, item in value.items()
        ) + "</dl>"
    if isinstance(value, bool):
        return esc("yes" if value else "no")
    return esc(value)


def render_object(obj: dict[str, Any]) -> str:
    title = obj.get("name") or obj.get("id") or "Unnamed object"
    summary = obj.get("summary")
    fields = "".join(
        f"<dt>{esc(key.replace('_', ' '))}</dt><dd>{render_value(value)}</dd>"
        for key, value in obj.items()
        if key not in {"name", "summary"}
    )
    summary_html = f"<p>{esc(summary)}</p>" if summary else ""
    return f"<article><h3>{esc(title)}</h3>{summary_html}<dl>{fields}</dl></article>"


def render_document(document: dict[str, Any]) -> str:
    metadata = document.get("metadata", {})
    title = metadata.get("name") or document.get("purpose", {}).get("name") or "Product Definition"
    sections = []

    if document.get("purpose"):
        sections.append(f"<section><h2>Purpose</h2>{render_object(document['purpose'])}</section>")

    for key, label in COLLECTIONS:
        objects = document.get(key, [])
        if objects:
            sections.append(
                f"<section><h2>{esc(label)}</h2>"
                + "".join(render_object(obj) for obj in objects)
                + "</section>"
            )

    relationships = document.get("relationships", [])
    if relationships:
        rows = "".join(
            "<tr>"
            f"<td>{esc(item.get('source_id', ''))}</td>"
            f"<td>{esc(item.get('relationship', ''))}</td>"
            f"<td>{esc(item.get('target_id', ''))}</td>"
            "</tr>"
            for item in relationships
        )
        sections.append(
            "<section><h2>Relationships</h2><table><thead><tr>"
            "<th>Source</th><th>Relationship</th><th>Target</th>"
            f"</tr></thead><tbody>{rows}</tbody></table></section>"
        )

    return f"""<!doctype html>
<html lang=\"en\">
<head>
  <meta charset=\"utf-8\">
  <meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">
  <title>{esc(title)}</title>
  <style>
    :root {{ color-scheme: light dark; font-family: system-ui, sans-serif; }}
    body {{ margin: 0 auto; max-width: 1100px; padding: 2rem; line-height: 1.45; }}
    section {{ border-top: 1px solid #9ca3af; padding: 1.5rem 0; }}
    article {{ background: color-mix(in srgb, Canvas 94%, #4f46e5 6%); border-radius: .5rem; margin: 1rem 0; padding: 1rem; }}
    h1, h2, h3 {{ margin-top: 0; }}
    dl {{ display: grid; grid-template-columns: minmax(10rem, 1fr) 3fr; gap: .4rem 1rem; }}
    dt {{ font-weight: 700; text-transform: capitalize; }}
    dd {{ margin: 0; }}
    dd ul, dd dl {{ margin: 0; }}
    table {{ border-collapse: collapse; width: 100%; }}
    th, td {{ border: 1px solid #9ca3af; padding: .5rem; text-align: left; vertical-align: top; }}
    .muted {{ opacity: .7; }}
  </style>
</head>
<body>
  <header><h1>{esc(title)}</h1></header>
  <main>{''.join(sections) or '<p>No canonical model objects were found.</p>'}</main>
</body>
</html>
"""


def main() -> int:
    args = parse_args()
    model_path = Path(args.model)
    document = json.loads(model_path.read_text(encoding="utf-8"))
    output_path = (
        Path(args.output)
        if args.output
        else Path(__file__).resolve().parents[2] / "output" / f"{model_path.stem}.html"
    )
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(render_document(document), encoding="utf-8")
    print(f"Rendered {output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
