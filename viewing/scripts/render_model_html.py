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


CHIP_FIELDS = {
    "status",
    "lifecycle_scope",
    "priority",
    "integration_type",
    "dependency_level",
    "category",
    "enforcement_layer",
    "importance",
    "decision_status",
    "confidence",
    "model_kind",
}


def render_chip(value: Any, field_name: str = "") -> str:
    chip_kind = esc(str(value).replace("_", "-"))
    label = esc(str(value).replace("_", " "))
    return f'<span class="chip chip-{esc(field_name)} chip-{chip_kind}">{label}</span>'


def render_value(value: Any, field_name: str = "") -> str:
    if field_name in CHIP_FIELDS and isinstance(value, str):
        return render_chip(value, field_name)
    if isinstance(value, list):
        if not value:
            return "<span class=\"muted\">None</span>"
        if field_name == "tags":
            return '<div class="chip-list">' + "".join(render_chip(item, "tag") for item in value) + "</div>"
        return "<ul>" + "".join(f"<li>{render_value(item)}</li>" for item in value) + "</ul>"
    if isinstance(value, dict):
        return "<dl>" + "".join(
            f"<dt>{esc(key)}</dt><dd>{render_value(item)}</dd>"
            for key, item in value.items()
        ) + "</dl>"
    if isinstance(value, bool):
        return esc("yes" if value else "no")
    return esc(value)


def render_workflow_details(workflow: dict[str, Any]) -> str:
    step_names = {
        step["id"]: step.get("action", step["id"])
        for step in workflow.get("steps", [])
    }
    step_rows = "".join(
        "<tr>"
        f"<td>{esc(step.get('order', ''))}</td>"
        f"<td>{esc(step.get('action', ''))}</td>"
        f"<td>{esc(step.get('system_response', ''))}</td>"
        f"<td>{render_chip(step['step_kind'], 'step-kind') if step.get('step_kind') else ''}</td>"
        "</tr>"
        for step in workflow.get("steps", [])
    )
    transition_rows = "".join(
        "<tr>"
        f"<td>{esc(step_names.get(transition.get('from_step_id', ''), 'Unknown step'))}</td>"
        f"<td>{esc(step_names.get(transition.get('to_step_id', ''), 'Unknown step'))}</td>"
        f"<td>{esc(transition.get('condition') or 'Happy path')}</td>"
        f"<td>{render_chip(transition['transition_kind'], 'transition-kind') if transition.get('transition_kind') else ''}</td>"
        "</tr>"
        for transition in workflow.get("transitions", [])
    )
    steps = (
        '<section class="detail-section"><h4>Steps</h4><table class="detail-table"><thead><tr>'
        "<th>Step</th><th>Action</th><th>System response</th><th>Kind</th>"
        f"</tr></thead><tbody>{step_rows}</tbody></table></section>"
        if step_rows
        else ""
    )
    transitions = (
        '<section class="detail-section"><h4>Transitions</h4><table class="detail-table"><thead><tr>'
        f"<th>From</th><th>To</th><th>When</th><th>Flow</th></tr></thead><tbody>{transition_rows}</tbody></table></section>"
        if transition_rows
        else ""
    )
    return steps + transitions


def render_key_fields(data_model: dict[str, Any]) -> str:
    rows = "".join(
        "<tr>"
        f"<td>{esc(field.get('name', ''))}</td>"
        f"<td>{render_chip(field['type'], 'field-type') if field.get('type') else ''}</td>"
        f"<td>{render_chip('required' if field.get('required') else 'optional', 'required')}</td>"
        f"<td>{esc(field.get('description', ''))}</td>"
        "</tr>"
        for field in data_model.get("key_fields", [])
    )
    return (
        '<section class="detail-section"><h4>Key fields</h4><table class="detail-table"><thead><tr>'
        f"<th>Name</th><th>Type</th><th>Required</th><th>Description</th></tr></thead><tbody>{rows}</tbody></table></section>"
        if rows
        else ""
    )


def render_object(
    obj: dict[str, Any],
    relationships: list[dict[str, Any]],
    object_types: dict[str, str],
) -> str:
    title = obj.get("name") or obj.get("id") or "Unnamed object"
    summary = obj.get("summary")
    object_id = str(obj.get("id", ""))
    object_type = obj.get("type")
    hidden_fields = {"id", "name", "summary"}
    detail_html = ""
    if object_type == "Workflow":
        hidden_fields.update({"steps", "transitions"})
        detail_html = render_workflow_details(obj)
    elif object_type == "DataModel":
        hidden_fields.update({"key_fields", "relationships"})
        detail_html = render_key_fields(obj)
    fields = "".join(
        f"<tr><th scope=\"row\">{esc(key.replace('_', ' '))}</th><td>{render_value(value, key)}</td></tr>"
        for key, value in obj.items()
        if key not in hidden_fields
    )
    summary_html = f"<p>{esc(summary)}</p>" if summary else ""
    related = []
    for relationship in relationships:
        source_id = str(relationship.get("source_id", ""))
        target_id = str(relationship.get("target_id", ""))
        if object_id not in {source_id, target_id}:
            continue
        related_id = target_id if object_id == source_id else source_id
        related_type = object_types.get(related_id)
        if related_type:
            related.append(
                f'<button class="relationship-link" type="button" data-target-tab="{esc(related_type)}" '
                f'data-target-id="{esc(related_id)}">{esc(relationship.get("relationship", "related"))}: '
                f'{esc(related_id)}</button>'
            )
    related_html = (
        '<footer class="object-links"><span>Connected</span>' + "".join(related) + "</footer>"
        if related
        else ""
    )
    return (
        f'<details class="object-card" id="object-{esc(object_id)}" open><summary><h3>{esc(title)}</h3>'
        f'<span class="card-toggle" aria-hidden="true"></span></summary><div class="card-content">'
        f"{summary_html}<table class=\"properties\"><tbody>{fields}</tbody></table>{detail_html}{related_html}</div></details>"
    )


def render_document(document: dict[str, Any]) -> str:
    metadata = document.get("metadata", {})
    title = metadata.get("name") or document.get("purpose", {}).get("name") or "Product Definition"
    relationships = document.get("relationships", [])
    groups: list[tuple[str, str, list[dict[str, Any]]]] = []
    if document.get("purpose"):
        groups.append(("purpose", "Purpose", [document["purpose"]]))
    groups.extend((key, label, document.get(key, [])) for key, label in COLLECTIONS)
    object_types = {
        str(item.get("id")): key
        for key, _, objects in groups
        for item in objects
        if item.get("id")
    }
    tabs = "".join(
        f'<button class="tab" role="tab" id="tab-{esc(key)}" aria-controls="panel-{esc(key)}" '
        f'aria-selected="{"true" if index == 0 else "false"}" data-tab="{esc(key)}">'
        f'{esc(label)} <span>{len(objects)}</span></button>'
        for index, (key, label, objects) in enumerate(groups)
    )
    panels = "".join(
        f'<section class="tab-panel{" active" if index == 0 else ""}" role="tabpanel" '
        f'id="panel-{esc(key)}" aria-labelledby="tab-{esc(key)}" data-panel="{esc(key)}">'
        f'<div class="panel-intro"><div><h2>{esc(label)}</h2><span>{len(objects)} objects</span></div>'
        f'<button class="card-actions" type="button" data-card-toggle aria-expanded="true">Collapse all</button></div>'
        + "".join(render_object(obj, relationships, object_types) for obj in objects)
        + "</section>"
        for index, (key, label, objects) in enumerate(groups)
    )
    graph_nodes = [
        {"id": item.get("id"), "name": item.get("name") or item.get("id"), "type": key}
        for key, _, objects in groups
        for item in objects
        if item.get("id")
    ]
    graph_data = json.dumps({"nodes": graph_nodes, "links": relationships}).replace("</", "<\\/")

    return f"""<!doctype html>
<html lang=\"en\">
<head>
  <meta charset=\"utf-8\">
  <meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">
  <title>{esc(title)}</title>
  <style>
    :root {{ font-family: "Segoe UI Variable", "Aptos", sans-serif; color: #13243b; background: #dcecff; }}
    * {{ box-sizing: border-box; }} body {{ margin: 0; min-height: 100vh; background: radial-gradient(circle at 8% 0%, #fff9e8 0 13%, transparent 37%), radial-gradient(circle at 98% 5%, #b8efe3 0 7%, transparent 30%), linear-gradient(135deg, #dcecff, #e9f1ff 45%, #d9f5eb); line-height: 1.45; }}
    .shell {{ width: min(1440px, calc(100% - 2rem)); margin: 1rem auto 3rem; }}
    header, .workspace {{ background: rgba(255,255,255,.52); border: 1px solid rgba(255,255,255,.82); box-shadow: 0 18px 55px rgba(44,82,125,.16), inset 0 1px rgba(255,255,255,.85); backdrop-filter: blur(24px) saturate(1.3); }}
    header {{ padding: 2.2rem 2.5rem; border-radius: 16px 16px 0 0; }} h1 {{ margin: 0; font-size: clamp(2rem, 4vw, 3.5rem); line-height: 1.05; letter-spacing: 0; }} .eyebrow, .object-id {{ color: #34638a; font-size: .74rem; font-weight: 700; letter-spacing: .08em; text-transform: uppercase; }}
    .workspace {{ border-radius: 0 0 16px 16px; overflow: hidden; }} .tabs {{ display: flex; gap: .35rem; padding: .7rem; overflow-x: auto; border-bottom: 1px solid rgba(62,107,145,.18); }}
    button {{ font: inherit; }} .tab {{ border: 0; border-radius: 7px; padding: .7rem .8rem; color: #2d526f; background: transparent; white-space: nowrap; cursor: pointer; font-weight: 650; }} .tab:hover, .tab[aria-selected="true"] {{ color: #102a43; background: rgba(255,255,255,.72); box-shadow: 0 2px 10px rgba(44,82,125,.1); }} .tab span {{ display: inline-grid; place-items: center; min-width: 1.35rem; height: 1.35rem; margin-left: .25rem; border-radius: 999px; background: #d4e6f6; font-size: .72rem; }}
    main {{ padding: 1.5rem; }} .tab-panel {{ display: none; }} .tab-panel.active {{ display: block; }} .panel-intro {{ display: flex; align-items: center; justify-content: space-between; gap: 1rem; margin: 0 0 1rem; }} h2 {{ margin: 0; font-size: 1.4rem; }} .panel-intro span {{ color: #53718a; font-size: .85rem; }} .card-actions {{ flex: 0 0 auto; border: 1px solid rgba(49,109,143,.25); border-radius: 6px; padding: .45rem .7rem; color: #1f5b72; background: rgba(255,255,255,.62); cursor: pointer; font-size: .8rem; font-weight: 650; }} .card-actions:hover {{ background: rgba(217,247,240,.76); }}
    .object-card {{ margin: .85rem 0; border: 1px solid rgba(255,255,255,.78); border-radius: 8px; background: rgba(255,255,255,.54); box-shadow: inset 0 1px rgba(255,255,255,.8), 0 8px 24px rgba(43,76,109,.08); scroll-margin-top: 1rem; }} .object-card:target {{ outline: 2px solid #2a9d8f; }} .object-card summary {{ display: flex; align-items: center; justify-content: space-between; gap: 1rem; padding: 1.15rem; cursor: pointer; list-style: none; }} .object-card summary::-webkit-details-marker {{ display: none; }} h3 {{ margin: 0; font-size: 1.1rem; }} .card-toggle {{ width: .7rem; height: .7rem; flex: 0 0 auto; border-right: 2px solid #315b79; border-bottom: 2px solid #315b79; transform: rotate(45deg) translateY(-.18rem); transition: transform .18s ease; }} .object-card[open] .card-toggle {{ transform: rotate(225deg) translate(-.18rem, -.18rem); }} .card-content {{ padding: 0 1.15rem 1.15rem; }} .card-content > p {{ margin: 0 0 1rem; color: #34536b; }}
    .properties, .detail-table {{ width: 100%; border-collapse: collapse; overflow: hidden; border: 1px solid rgba(62,107,145,.16); border-radius: 6px; }} .properties th, .properties td, .detail-table th, .detail-table td {{ padding: .6rem .75rem; border-bottom: 1px solid rgba(62,107,145,.12); text-align: left; vertical-align: top; }} .properties tr:last-child th, .properties tr:last-child td, .detail-table tr:last-child td {{ border-bottom: 0; }} .properties th {{ width: 30%; color: #315b79; background: rgba(213,233,247,.42); font-weight: 700; text-transform: capitalize; }} .detail-table th {{ color: #315b79; background: rgba(213,233,247,.42); font-size: .78rem; text-transform: uppercase; }} .properties td {{ min-width: 0; }} .properties ul, .properties dl {{ margin: 0; padding-left: 1.2rem; }} .detail-section {{ margin-top: 1rem; }} .detail-section h4 {{ margin: 0 0 .45rem; color: #315b79; font-size: .88rem; }} .chip-list {{ display: flex; flex-wrap: wrap; gap: .35rem; }} .chip {{ display: inline-block; border-radius: 999px; padding: .18rem .48rem; color: #21445e; background: #dbeaf5; font-size: .75rem; font-weight: 700; line-height: 1.2; text-transform: capitalize; }} .chip-tag {{ color: #6a4c14; background: #f8e6b5; }} .chip-status-confirmed, .chip-decision-status-resolved, .chip-required {{ color: #17664f; background: #ccefe1; }} .chip-status-draft, .chip-confidence-low, .chip-optional {{ color: #805117; background: #fae3b7; }} .chip-status-inferred, .chip-decision-status-open-question {{ color: #60518b; background: #e4ddf7; }} .chip-priority-core, .chip-importance-high, .chip-dependency-level-critical {{ color: #973c2b; background: #f9d3ca; }} .chip-priority-important, .chip-importance-medium, .chip-dependency-level-important {{ color: #255c87; background: #d3eaf8; }} .muted {{ color: #6f8494; }}
    .object-links {{ display: flex; flex-wrap: wrap; align-items: center; gap: .35rem; margin-top: 1rem; padding-top: .8rem; border-top: 1px solid rgba(62,107,145,.15); }} .object-links > span {{ color: #53718a; font-size: .75rem; font-weight: 700; text-transform: uppercase; }} .relationship-link {{ max-width: 100%; overflow: hidden; border: 1px solid rgba(49,109,143,.22); border-radius: 999px; padding: .22rem .5rem; color: #1f5b72; background: rgba(217,247,240,.7); font-size: .72rem; text-overflow: ellipsis; white-space: nowrap; cursor: pointer; }}
    .graph-panel {{ min-height: 720px; }} .graph-toolbar {{ display: flex; align-items: center; justify-content: space-between; gap: 1rem; margin-bottom: .75rem; color: #53718a; font-size: .85rem; }} .graph-controls {{ display: flex; align-items: center; gap: .4rem; }} .graph-controls button {{ display: grid; width: 2rem; height: 2rem; place-items: center; border: 1px solid rgba(49,109,143,.25); border-radius: 6px; color: #1f5b72; background: rgba(255,255,255,.62); cursor: pointer; font-size: 1.2rem; font-weight: 700; }} .graph-controls button:hover {{ background: rgba(217,247,240,.76); }} .graph-canvas {{ width: 100%; height: 640px; overflow: hidden; border: 1px solid rgba(255,255,255,.86); border-radius: 8px; background: rgba(255,255,255,.38); touch-action: none; }} .graph-canvas svg {{ display: block; width: 100%; height: 100%; cursor: grab; }} .graph-canvas svg.panning {{ cursor: grabbing; }} .edge {{ stroke: #6385a4; stroke-opacity: .48; stroke-width: 1.5; }} .node {{ cursor: grab; }} .node:active {{ cursor: grabbing; }} .node circle {{ stroke: rgba(255,255,255,.92); stroke-width: 2; }} .node text {{ fill: #142c43; font-size: 12px; font-weight: 700; text-anchor: middle; pointer-events: none; }} .node .type {{ fill: #476981; font-size: 9px; font-weight: 600; }}
    @media (max-width: 640px) {{ .shell {{ width: calc(100% - 1rem); margin-top: .5rem; }} header {{ padding: 1.5rem; }} main {{ padding: 1rem; }} .properties th {{ width: 38%; }} .graph-panel {{ min-height: 520px; }} .graph-canvas {{ height: 460px; }} }}
  </style>
</head>
<body>
    <div class="shell">
        <header><div class="eyebrow">Canonical product definition</div><h1>{esc(title)}</h1></header>
        <div class="workspace">
            <nav class="tabs" role="tablist" aria-label="Product definition views">{tabs}<button class="tab" role="tab" id="tab-graph" aria-controls="panel-graph" aria-selected="false" data-tab="graph">Connection map</button></nav>
            <main>{panels}<section class="tab-panel graph-panel" role="tabpanel" id="panel-graph" aria-labelledby="tab-graph" data-panel="graph"><div class="graph-toolbar"><div><h2>Connection map</h2><span>Drag nodes to arrange the view</span></div><div class="graph-controls"><button type="button" data-graph-zoom="out" aria-label="Zoom out" title="Zoom out">-</button><button type="button" data-graph-zoom="reset" aria-label="Fit graph" title="Fit graph">Fit</button><button type="button" data-graph-zoom="in" aria-label="Zoom in" title="Zoom in">+</button></div></div><div class="graph-canvas"><svg role="img" aria-label="Interactive product relationship graph"></svg></div></section></main>
        </div>
    </div>
    <script id="graph-data" type="application/json">{graph_data}</script>
    <script>
        const tabs = document.querySelectorAll('.tab');
        const panels = document.querySelectorAll('.tab-panel');
        function activateTab(tabName) {{
            tabs.forEach((tab) => tab.setAttribute('aria-selected', tab.dataset.tab === tabName));
            panels.forEach((panel) => panel.classList.toggle('active', panel.dataset.panel === tabName));
            if (tabName === 'graph') renderGraph();
        }}
        tabs.forEach((tab) => tab.addEventListener('click', () => activateTab(tab.dataset.tab)));
        document.querySelectorAll('.relationship-link').forEach((link) => link.addEventListener('click', () => {{
            activateTab(link.dataset.targetTab);
            requestAnimationFrame(() => document.getElementById(`object-${{link.dataset.targetId}}`)?.scrollIntoView({{ behavior: 'smooth', block: 'start' }}));
        }}));
        document.querySelectorAll('[data-card-toggle]').forEach((button) => button.addEventListener('click', () => {{
            const cards = button.closest('.tab-panel').querySelectorAll('.object-card');
            const shouldExpand = Array.from(cards).some((card) => !card.open);
            cards.forEach((card) => {{ card.open = shouldExpand; }});
            button.textContent = shouldExpand ? 'Collapse all' : 'Expand all';
            button.setAttribute('aria-expanded', String(shouldExpand));
        }}));
        let graphRendered = false;
        function renderGraph() {{
            if (graphRendered) return;
            graphRendered = true;
            const data = JSON.parse(document.getElementById('graph-data').textContent);
            const svg = document.querySelector('.graph-canvas svg');
            const width = 1200, height = 640, centerX = width / 2, centerY = height / 2;
            let zoom = .62, cameraX = centerX, cameraY = centerY;
            const setZoom = () => {{
                const viewWidth = width / zoom, viewHeight = height / zoom;
                svg.setAttribute('viewBox', `${{cameraX - viewWidth / 2}} ${{cameraY - viewHeight / 2}} ${{viewWidth}} ${{viewHeight}}`);
            }};
            document.querySelectorAll('[data-graph-zoom]').forEach((button) => button.addEventListener('click', () => {{
                const direction = button.dataset.graphZoom;
                if (direction === 'reset') {{ zoom = .62; cameraX = centerX; cameraY = centerY; }}
                else zoom = direction === 'in' ? Math.min(2.5, zoom * 1.25) : Math.max(.2, zoom / 1.25);
                setZoom();
            }}));
            svg.addEventListener('wheel', (event) => {{
                event.preventDefault();
                const rect = svg.getBoundingClientRect();
                const horizontal = (event.clientX - rect.left) / rect.width;
                const vertical = (event.clientY - rect.top) / rect.height;
                const viewWidth = width / zoom, viewHeight = height / zoom;
                const anchorX = cameraX - viewWidth / 2 + horizontal * viewWidth;
                const anchorY = cameraY - viewHeight / 2 + vertical * viewHeight;
                zoom = Math.max(.2, Math.min(2.5, zoom * (event.deltaY < 0 ? 1.12 : 1 / 1.12)));
                const nextWidth = width / zoom, nextHeight = height / zoom;
                cameraX = anchorX - (horizontal - .5) * nextWidth;
                cameraY = anchorY - (vertical - .5) * nextHeight;
                setZoom();
            }}, {{ passive: false }});
            svg.addEventListener('pointerdown', (event) => {{
                if (event.target !== svg && event.target.parentNode !== svg) return;
                event.preventDefault(); svg.setPointerCapture(event.pointerId); svg.classList.add('panning');
                const startX = event.clientX, startY = event.clientY, initialX = cameraX, initialY = cameraY;
                const move = (moveEvent) => {{
                    const rect = svg.getBoundingClientRect();
                    cameraX = initialX - (moveEvent.clientX - startX) * (width / zoom) / rect.width;
                    cameraY = initialY - (moveEvent.clientY - startY) * (height / zoom) / rect.height;
                    setZoom();
                }};
                const end = () => {{ svg.classList.remove('panning'); svg.removeEventListener('pointermove', move); }};
                svg.addEventListener('pointermove', move); svg.addEventListener('pointerup', end, {{ once: true }}); svg.addEventListener('pointercancel', end, {{ once: true }});
            }});
            setZoom();
            const typeOrder = ['purpose', 'capabilities', 'workflows', 'actors', 'data_models', 'integrations', 'constraints', 'decisions'];
            const colors = {{ purpose: '#e76f51', capabilities: '#e9b44c', workflows: '#46a0a0', actors: '#4d80b3', data_models: '#ba6b9a', integrations: '#6878aa', constraints: '#8a8697', decisions: '#71936c' }};
            const nodesById = new Map(data.nodes.map((node) => [node.id, node]));
            typeOrder.forEach((type, typeIndex) => {{
                const nodes = data.nodes.filter((node) => node.type === type);
                const radius = typeIndex === 0 ? 0 : 82 + typeIndex * 66;
                nodes.forEach((node, index) => {{
                    const angle = -Math.PI / 2 + (index / Math.max(nodes.length, 1)) * Math.PI * 2;
                    node.x = centerX + Math.cos(angle) * radius; node.y = centerY + Math.sin(angle) * radius;
                }});
            }});
            const edges = document.createElementNS('http://www.w3.org/2000/svg', 'g');
            const nodeLayer = document.createElementNS('http://www.w3.org/2000/svg', 'g'); svg.append(edges, nodeLayer);
            const redraw = () => {{
                edges.replaceChildren();
                data.links.forEach((link) => {{ const source = nodesById.get(link.source_id), target = nodesById.get(link.target_id); if (source && target) {{ const line = document.createElementNS(svg.namespaceURI, 'line'); line.setAttribute('class', 'edge'); line.setAttribute('x1', source.x); line.setAttribute('y1', source.y); line.setAttribute('x2', target.x); line.setAttribute('y2', target.y); edges.append(line); }} }});
                nodeLayer.replaceChildren();
                data.nodes.forEach((node) => {{ const group = document.createElementNS(svg.namespaceURI, 'g'); group.setAttribute('class', 'node'); group.setAttribute('transform', `translate(${{node.x}} ${{node.y}})`); const circle = document.createElementNS(svg.namespaceURI, 'circle'); circle.setAttribute('r', node.type === 'purpose' ? '33' : '25'); circle.setAttribute('fill', colors[node.type]); const label = document.createElementNS(svg.namespaceURI, 'text'); label.setAttribute('y', '-2'); label.textContent = node.name.length > 17 ? `${{node.name.slice(0, 16)}}...` : node.name; const type = document.createElementNS(svg.namespaceURI, 'text'); type.setAttribute('class', 'type'); type.setAttribute('y', '12'); type.textContent = node.type.replace('_', ' '); group.append(circle, label, type); group.addEventListener('pointerdown', (event) => dragNode(event, node)); nodeLayer.append(group); }});
            }};
            function dragNode(event, node) {{
                event.preventDefault(); event.stopPropagation(); svg.setPointerCapture(event.pointerId);
                const move = (moveEvent) => {{ const point = svg.createSVGPoint(); point.x = moveEvent.clientX; point.y = moveEvent.clientY; const position = point.matrixTransform(svg.getScreenCTM().inverse()); node.x = Math.max(32, Math.min(width - 32, position.x)); node.y = Math.max(32, Math.min(height - 32, position.y)); redraw(); }};
                const end = () => {{ svg.removeEventListener('pointermove', move); svg.removeEventListener('pointerup', end); }};
                svg.addEventListener('pointermove', move); svg.addEventListener('pointerup', end, {{ once: true }});
            }}
            redraw();
        }}
    </script>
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
