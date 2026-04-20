from __future__ import annotations

import argparse
import html
import json
from pathlib import Path
from typing import Any


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Render a builder-view projection JSON file as a static HTML document."
    )
    parser.add_argument("projection", help="Path to the builder-view projection JSON file.")
    parser.add_argument(
        "--output",
        help="Optional output HTML path. Defaults to the input filename with a .html extension.",
    )
    return parser.parse_args()


def esc(value: Any) -> str:
    return html.escape("" if value is None else str(value), quote=True)


def slugify(value: str) -> str:
    cleaned = []
    for char in value.lower():
        if char.isalnum():
            cleaned.append(char)
        else:
            cleaned.append("-")
    slug = "".join(cleaned)
    while "--" in slug:
        slug = slug.replace("--", "-")
    return slug.strip("-")


def badge(text: str, tone: str = "default") -> str:
    return f'<span class="badge badge-{esc(tone)}">{esc(text)}</span>'


def render_list(items: list[str]) -> str:
    if not items:
        return '<p class="muted">None</p>'
    return "<ul>" + "".join(f"<li>{esc(item)}</li>" for item in items) + "</ul>"


def render_object_summary(obj: dict[str, Any], subtitle_fields: list[str] | None = None) -> str:
    subtitle_fields = subtitle_fields or []
    subtitle = " | ".join(str(obj[field]) for field in subtitle_fields if obj.get(field))
    parts = [
        '<div class="object-card">',
        f"<h4>{esc(obj.get('name', obj.get('id', 'Unnamed')))}</h4>",
    ]
    if subtitle:
        parts.append(f'<p class="meta">{esc(subtitle)}</p>')
    if obj.get("summary"):
        parts.append(f"<p>{esc(obj['summary'])}</p>")
    parts.append("</div>")
    return "".join(parts)


def render_workflow(workflow_block: dict[str, Any]) -> str:
    workflow = workflow_block["workflow"]
    steps = workflow.get("steps", [])
    transitions = workflow.get("transitions", [])

    parts = [
        '<section class="subsection">',
        f"<h4>{esc(workflow['name'])}</h4>",
        f"<p>{esc(workflow['summary'])}</p>",
        '<div class="meta-row">',
        badge(workflow["status"], workflow["status"]),
        badge(workflow.get("lifecycle_scope", "n/a"), "scope"),
        "</div>",
        f'<p><strong>Trigger:</strong> {esc(workflow["trigger"])}</p>',
        f'<p><strong>Result:</strong> {esc(workflow["result"])}</p>',
    ]

    if steps:
        parts.append('<h5>Steps</h5><ol class="step-list">')
        for step in steps:
            parts.append(
                "<li>"
                f"<strong>{esc(step['action'])}</strong>"
                f'<div class="meta">{esc(step["actor_id"])}'
                + (f" | {esc(step.get('step_kind'))}" if step.get("step_kind") else "")
                + "</div>"
                f'<div class="muted">{esc(step["system_response"])}</div>'
                + (
                    f'<div class="muted">Entry: {esc(", ".join(step["entry_conditions"]))}</div>'
                    if step.get("entry_conditions")
                    else ""
                )
                + "</li>"
            )
        parts.append("</ol>")

    if transitions:
        parts.append('<h5>Transitions</h5><ul>')
        for transition in transitions:
            condition = (
                f" ({esc(transition['condition'])})" if transition.get("condition") else ""
            )
            parts.append(
                "<li>"
                f"{esc(transition['from_step_id'])} → {esc(transition['to_step_id'])} "
                f"[{esc(transition['transition_kind'])}]{condition}"
                "</li>"
            )
        parts.append("</ul>")

    if workflow.get("exceptions"):
        parts.append("<h5>Exceptions</h5>")
        parts.append(render_list(workflow["exceptions"]))

    if workflow_block.get("integrations"):
        parts.append("<h5>Workflow Integrations</h5><div class='grid two-col'>")
        for integration in workflow_block["integrations"]:
            parts.append(render_object_summary(integration, ["dependency_level", "integration_type"]))
        parts.append("</div>")

    parts.append("</section>")
    return "".join(parts)


def render_actor(actor_block: dict[str, Any]) -> str:
    actor = actor_block["actor"]
    linkage = []
    if actor_block.get("linked_directly"):
        linkage.append("direct")
    if actor_block.get("linked_via_workflow"):
        linkage.append("workflow")
    parts = [
        '<div class="object-card">',
        f"<h4>{esc(actor['name'])}</h4>",
        '<div class="meta-row">',
        badge(actor["status"], actor["status"]),
        badge(actor.get("actor_kind", "actor"), "kind"),
    ]
    for item in linkage:
        parts.append(badge(item, "link"))
    parts.append("</div>")
    parts.append(f"<p>{esc(actor['summary'])}</p>")
    parts.append(f"<p class='meta'>{esc(', '.join(actor.get('goals', [])))}</p>")
    parts.append("</div>")
    return "".join(parts)


def render_data_context(item: dict[str, Any]) -> str:
    data_model = item["data_model"]
    parts = [
        '<div class="object-card">',
        f"<h4>{esc(data_model['name'])}</h4>",
        '<div class="meta-row">',
        badge(data_model["status"], data_model["status"]),
        badge(data_model.get("model_kind", "data"), "kind"),
    ]
    if item.get("direct_dependency"):
        parts.append(badge("direct", "link"))
    if item.get("read_by_workflows"):
        parts.append(badge(f"reads:{len(item['read_by_workflows'])}", "usage"))
    if item.get("written_by_workflows"):
        parts.append(badge(f"writes:{len(item['written_by_workflows'])}", "usage"))
    parts.append("</div>")
    parts.append(f"<p>{esc(data_model['summary'])}</p>")
    if data_model.get("sensitivity"):
        parts.append(f"<p class='meta'>Sensitivity: {esc(data_model['sensitivity'])}</p>")
    if data_model.get("derived_from"):
        parts.append(f"<p class='meta'>Derived from: {esc(', '.join(data_model['derived_from']))}</p>")
    parts.append("</div>")
    return "".join(parts)


def render_integration_context(item: dict[str, Any]) -> str:
    integration = item["integration"]
    parts = [
        '<div class="object-card">',
        f"<h4>{esc(integration['name'])}</h4>",
        '<div class="meta-row">',
        badge(integration["status"], integration["status"]),
        badge(integration.get("dependency_level", "dependency"), "kind"),
    ]
    if item.get("direct_dependency"):
        parts.append(badge("direct", "link"))
    if item.get("linked_via_workflows"):
        parts.append(badge(f"workflow:{len(item['linked_via_workflows'])}", "usage"))
    parts.append("</div>")
    parts.append(f"<p>{esc(integration['summary'])}</p>")
    parts.append(f"<p class='meta'>{esc(integration.get('purpose', ''))}</p>")
    parts.append("</div>")
    return "".join(parts)


def render_constraint(item: dict[str, Any]) -> str:
    constraint = item["constraint"]
    parts = [
        '<div class="object-card constraint-card">',
        f"<h4>{esc(constraint['name'])}</h4>",
        '<div class="meta-row">',
        badge(constraint["importance"], "importance"),
        badge(constraint.get("category", "constraint"), "kind"),
        badge(constraint.get("enforcement_layer", "layer"), "scope"),
    ]
    if item.get("direct"):
        parts.append(badge("direct", "link"))
    parts.append("</div>")
    parts.append(f"<p>{esc(constraint['statement'])}</p>")
    parts.append(
        f"<p class='meta'>Applies to: {esc(item['applies_to'])} | Mode: {esc(constraint.get('enforcement_mode', 'n/a'))}</p>"
    )
    parts.append("</div>")
    return "".join(parts)


def render_decision(item: dict[str, Any]) -> str:
    decision = item["decision"]
    parts = [
        '<div class="object-card decision-card">',
        f"<h4>{esc(decision['name'])}</h4>",
        '<div class="meta-row">',
        badge(decision["decision_status"], "decision"),
        badge(decision["status"], decision["status"]),
    ]
    if item.get("direct"):
        parts.append(badge("direct", "link"))
    parts.append("</div>")
    parts.append(f"<p>{esc(decision['statement'])}</p>")
    parts.append(
        f"<p class='meta'>{esc(item['relationship'])} → {esc(item['touches'])}"
        + (
            f" | confidence: {esc(decision['confidence'])}"
            if decision.get("confidence")
            else ""
        )
        + "</p>"
    )
    if decision.get("resolution"):
        parts.append(f"<p class='meta'>Resolution: {esc(decision['resolution'])}</p>")
    parts.append("</div>")
    return "".join(parts)


def render_readiness(readiness: dict[str, Any]) -> str:
    checks = readiness["checks"]
    items = []
    for key, passed in checks.items():
        label = key.replace("_", " ")
        items.append(
            f"<li>{badge('pass' if passed else 'fail', 'pass' if passed else 'fail')} {esc(label)}</li>"
        )
    blocking = readiness.get("blocking_decision_ids", [])
    return (
        '<section class="subsection readiness">'
        f"<h4>Readiness Score: {esc(readiness['score'])}</h4>"
        f"<ul>{''.join(items)}</ul>"
        + (
            f"<p class='meta'>Blocking decisions: {esc(', '.join(blocking))}</p>"
            if blocking
            else "<p class='meta'>No blocking decisions</p>"
        )
        + "</section>"
    )


def render_projection(projection: dict[str, Any]) -> str:
    metadata = projection.get("source_document", {}).get("metadata", {})
    purpose = projection["global_frame"]["purpose"]
    health = projection["global_frame"]["model_health"]
    title = metadata.get("name") or purpose["name"]

    nav_links = []
    for capability in projection["navigation"]["capabilities"]:
        anchor = slugify(capability["id"])
        nav_links.append(
            "<li>"
            f'<a href="#{esc(anchor)}">{esc(capability["name"])}</a> '
            f'{badge(capability["priority"], "kind")} '
            f'{badge(f"open:{capability["unresolved_decisions"]}", "decision")}'
            "</li>"
        )

    slices_html = []
    for slice_item in projection["capability_slices"]:
        capability = slice_item["capability"]
        anchor = slugify(capability["id"])
        slices_html.append(
            '<section class="capability-slice" id="{}">'.format(esc(anchor))
            + f"<h2>{esc(capability['name'])}</h2>"
            + '<div class="meta-row">'
            + badge(capability["status"], capability["status"])
            + badge(capability.get("priority", "capability"), "kind")
            + badge(capability.get("lifecycle_scope", "scope"), "scope")
            + "</div>"
            + f"<p>{esc(capability['summary'])}</p>"
            + f"<p class='meta'>{esc(capability['description'])}</p>"
            + render_readiness(slice_item["readiness"])
            + "<section class='subsection'><h3>Workflows</h3>"
            + "".join(render_workflow(workflow) for workflow in slice_item["workflows"])
            + "</section>"
            + "<section class='subsection'><h3>Actors</h3><div class='grid three-col'>"
            + "".join(render_actor(actor) for actor in slice_item["actors"])
            + "</div></section>"
            + "<section class='subsection'><h3>Data Context</h3><div class='grid three-col'>"
            + "".join(render_data_context(item) for item in slice_item["data_context"])
            + "</div></section>"
            + "<section class='subsection'><h3>Integration Context</h3><div class='grid two-col'>"
            + "".join(render_integration_context(item) for item in slice_item["integration_context"])
            + "</div></section>"
            + "<section class='subsection'><h3>Constraints</h3><div class='grid two-col'>"
            + "".join(render_constraint(item) for item in slice_item["constraints"])
            + "</div></section>"
            + "<section class='subsection'><h3>Decisions</h3><div class='grid two-col'>"
            + "".join(render_decision(item) for item in slice_item["decisions"])
            + "</div></section>"
            + "<details><summary>Raw slice JSON</summary><pre>{}</pre></details>".format(
                esc(json.dumps(slice_item, indent=2))
            )
            + "</section>"
        )

    html_output = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{esc(title)}</title>
  <style>
    :root {{
      --bg: #f5f2ea;
      --panel: #fffdf8;
      --line: #d7d0c2;
      --ink: #1f1d1a;
      --muted: #6e675b;
      --accent: #8b5e34;
      --accent-soft: #efe2d0;
      --good: #205c3b;
      --warn: #9a6a00;
      --bad: #8d2a2a;
      --draft: #7d6a3d;
      --inferred: #6e4f94;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      font-family: Georgia, "Times New Roman", serif;
      color: var(--ink);
      background: linear-gradient(180deg, #f3ede2 0%, #f7f4ee 100%);
    }}
    a {{ color: var(--accent); text-decoration: none; }}
    a:hover {{ text-decoration: underline; }}
    .layout {{
      display: grid;
      grid-template-columns: 280px minmax(0, 1fr);
      min-height: 100vh;
    }}
    .sidebar {{
      position: sticky;
      top: 0;
      align-self: start;
      height: 100vh;
      overflow: auto;
      padding: 24px;
      border-right: 1px solid var(--line);
      background: rgba(255, 253, 248, 0.92);
      backdrop-filter: blur(10px);
    }}
    .content {{
      padding: 32px;
      max-width: 1200px;
    }}
    .hero, .capability-slice, .object-card, .subsection, details {{
      background: var(--panel);
      border: 1px solid var(--line);
      border-radius: 16px;
      box-shadow: 0 12px 30px rgba(60, 40, 20, 0.06);
    }}
    .hero {{
      padding: 28px;
      margin-bottom: 24px;
    }}
    .capability-slice {{
      padding: 24px;
      margin-bottom: 24px;
    }}
    .subsection {{
      padding: 18px;
      margin: 16px 0;
    }}
    .object-card {{
      padding: 16px;
    }}
    .grid {{
      display: grid;
      gap: 16px;
    }}
    .two-col {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }}
    .three-col {{ grid-template-columns: repeat(3, minmax(0, 1fr)); }}
    .badge {{
      display: inline-block;
      padding: 4px 10px;
      border-radius: 999px;
      margin-right: 8px;
      margin-bottom: 8px;
      font-size: 12px;
      font-weight: 700;
      border: 1px solid transparent;
    }}
    .badge-default, .badge-kind, .badge-scope, .badge-link, .badge-usage {{
      background: var(--accent-soft);
      color: var(--accent);
      border-color: #dec9ad;
    }}
    .badge-confirmed {{ background: #e4efe7; color: var(--good); border-color: #bfd5c7; }}
    .badge-draft {{ background: #f4ecd5; color: var(--draft); border-color: #dccb99; }}
    .badge-inferred {{ background: #ede4fa; color: var(--inferred); border-color: #d4c0f0; }}
    .badge-deprecated {{ background: #f5dfdf; color: var(--bad); border-color: #e0b9b9; }}
    .badge-importance {{ background: #f5e6d5; color: var(--warn); border-color: #e2c299; }}
    .badge-decision {{ background: #efe3f8; color: #6e3c99; border-color: #d4b8ec; }}
    .badge-pass {{ background: #e4efe7; color: var(--good); border-color: #bfd5c7; }}
    .badge-fail {{ background: #f5dfdf; color: var(--bad); border-color: #e0b9b9; }}
    .meta, .muted {{
      color: var(--muted);
      font-size: 0.95rem;
    }}
    .meta-row {{
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      margin: 8px 0 12px;
    }}
    h1, h2, h3, h4, h5 {{
      margin-top: 0;
      line-height: 1.2;
    }}
    ul, ol {{
      margin: 0 0 0 20px;
      padding: 0;
    }}
    li {{
      margin: 6px 0;
    }}
    .step-list li {{
      margin-bottom: 10px;
    }}
    pre {{
      white-space: pre-wrap;
      word-break: break-word;
      background: #f7f2e9;
      border-radius: 12px;
      padding: 16px;
      border: 1px solid var(--line);
      overflow: auto;
    }}
    .sidebar h2 {{
      font-size: 1rem;
      text-transform: uppercase;
      letter-spacing: 0.08em;
      color: var(--muted);
    }}
    .sidebar ul {{
      list-style: none;
      margin-left: 0;
    }}
    .sidebar li {{
      margin-bottom: 12px;
    }}
    .metric-grid {{
      display: grid;
      grid-template-columns: repeat(3, minmax(0, 1fr));
      gap: 12px;
      margin-top: 18px;
    }}
    .metric {{
      padding: 14px;
      border: 1px solid var(--line);
      border-radius: 14px;
      background: #fbf8f2;
    }}
    @media (max-width: 1100px) {{
      .layout {{ grid-template-columns: 1fr; }}
      .sidebar {{
        position: static;
        height: auto;
        border-right: none;
        border-bottom: 1px solid var(--line);
      }}
      .two-col, .three-col, .metric-grid {{
        grid-template-columns: 1fr;
      }}
    }}
  </style>
</head>
<body>
  <div class="layout">
    <aside class="sidebar">
      <h1>{esc(title)}</h1>
      <p class="meta">{esc(metadata.get("summary", purpose["summary"]))}</p>
      <h2>Capabilities</h2>
      <ul>
        {"".join(nav_links)}
      </ul>
      <h2>Model Health</h2>
      <ul>
        <li>Total objects: {esc(health["total_objects"])}</li>
        <li>Draft or inferred: {esc(health["draft_or_inferred_count"])}</li>
        <li>Unresolved decisions: {esc(health["unresolved_decision_count"])}</li>
        <li>Capabilities missing workflows: {esc(health["capability_missing_workflow_count"])}</li>
        <li>Workflows missing data links: {esc(health["workflow_missing_data_links_count"])}</li>
        <li>Unlinked constraints: {esc(health["unlinked_constraint_count"])}</li>
      </ul>
    </aside>
    <main class="content">
      <section class="hero">
        <h1>{esc(purpose["name"])}</h1>
        <div class="meta-row">
          {badge(purpose["status"], purpose["status"])}
          {badge(projection["projection_type"], "kind")}
          {badge(f"schema {projection['source_schema_version']}", "scope")}
        </div>
        <p>{esc(purpose["summary"])}</p>
        <p><strong>Problem:</strong> {esc(purpose["problem_statement"])}</p>
        <div class="grid two-col">
          <div>
            <h3>Desired Outcomes</h3>
            {render_list(purpose.get("desired_outcomes", []))}
          </div>
          <div>
            <h3>Product Boundaries</h3>
            {render_list(purpose.get("product_boundaries", []))}
          </div>
        </div>
        <div class="metric-grid">
          <div class="metric"><strong>{esc(health["total_objects"])}</strong><br><span class="meta">Canonical objects</span></div>
          <div class="metric"><strong>{esc(health["unresolved_decision_count"])}</strong><br><span class="meta">Unresolved decisions</span></div>
          <div class="metric"><strong>{esc(len(projection["capability_slices"]))}</strong><br><span class="meta">Capability slices</span></div>
        </div>
      </section>
      {"".join(slices_html)}
    </main>
  </div>
</body>
</html>
"""
    return html_output


def main() -> int:
    args = parse_args()
    projection_path = Path(args.projection)
    projection = json.loads(projection_path.read_text(encoding="utf-8"))
    output_path = Path(args.output) if args.output else projection_path.with_suffix(".html")
    output_path.write_text(render_projection(projection), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
