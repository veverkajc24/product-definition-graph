from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from framework_tools import (  # noqa: E402
    ValidationErrorReport,
    build_builder_view_projection,
    load_json,
    validate_document,
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Project a validated ProductGraph model into a derived development handoff Markdown document."
    )
    parser.add_argument("model", help="Path to the canonical model JSON file.")
    parser.add_argument(
        "--schema",
        default="docs/framework-schema.schema.json",
        help="Path to the JSON Schema file. Defaults to docs/framework-schema.schema.json.",
    )
    parser.add_argument(
        "--output",
        help="Optional output Markdown path. Defaults to stdout.",
    )
    return parser.parse_args()


def bullet(items: list[str], fallback: str = "None specified.") -> str:
    if not items:
        return f"- {fallback}\n"
    return "".join(f"- {item}\n" for item in items)


def object_ref(obj: dict[str, Any]) -> str:
    return f"{obj['name']} (`{obj['id']}`)"


def status_label(obj: dict[str, Any]) -> str:
    return obj.get("status", "unknown")


def render_front_matter(document: dict[str, Any], model_path: str) -> str:
    metadata = document.get("metadata", {})
    name = metadata.get("name") or document["purpose"]["name"]
    return "\n".join(
        [
            f"# {name} Development Handoff",
            "",
            "> Derived artifact. Do not edit this document as canonical source.",
            "> Regenerate it from the validated ProductGraph model after canonical changes.",
            "",
            "## Source",
            "",
            f"- Model: `{model_path}`",
            f"- Schema version: `{document['schema_version']}`",
            f"- Document ID: `{metadata.get('document_id', 'not specified')}`",
            f"- Source summary: {metadata.get('summary', document['purpose']['summary'])}",
            "",
        ]
    )


def render_product_brief(document: dict[str, Any], projection: dict[str, Any]) -> str:
    purpose = document["purpose"]
    health = projection["global_frame"]["model_health"]
    lines = [
        "## Product Brief",
        "",
        f"**Product:** {purpose['name']}",
        "",
        f"**Summary:** {purpose['summary']}",
        "",
        f"**Problem:** {purpose['problem_statement']}",
        "",
        "**Target users:**",
        "",
        bullet(purpose.get("target_users", [])),
        "**Desired outcomes:**",
        "",
        bullet(purpose.get("desired_outcomes", [])),
        "**Product boundaries:**",
        "",
        bullet(purpose.get("product_boundaries", [])),
        "**Model health:**",
        "",
        f"- Canonical objects: {health['total_objects']}",
        f"- Draft or inferred objects: {health['draft_or_inferred_count']}",
        f"- Unresolved decisions: {health['unresolved_decision_count']}",
        f"- Capabilities missing workflows: {health['capability_missing_workflow_count']}",
        f"- Workflows missing data links: {health['workflow_missing_data_links_count']}",
        f"- Unlinked constraints: {health['unlinked_constraint_count']}",
        "",
    ]
    return "\n".join(lines)


def render_implementation_brief(document: dict[str, Any], projection: dict[str, Any]) -> str:
    purpose = document["purpose"]
    capability_names = [item["capability"]["name"] for item in projection["capability_slices"]]
    unresolved = [item for item in document["decisions"] if item["decision_status"] != "resolved"]
    lines = [
        "## Implementation Brief",
        "",
        f"Build the product behavior described by `{purpose['id']}` through the validated capability slices below.",
        "",
        "**Capability scope:**",
        "",
        bullet(capability_names),
        "**Implementation boundaries:**",
        "",
        bullet(purpose.get("product_boundaries", [])),
        "**Review focus before implementation:**",
        "",
        f"- Resolve or explicitly accept {len(unresolved)} unresolved decision(s).",
        "- Treat constraints as implementation requirements, validation rules, access rules, or operational checks.",
        "- Treat derived projections as generated artifacts, not editable product truth.",
        "- Re-run ProductGraph validation after any canonical model change.",
        "",
    ]
    return "\n".join(lines)


def render_capability_plan(projection: dict[str, Any]) -> str:
    lines = ["## Capability Build Plan", ""]
    for index, slice_item in enumerate(projection["capability_slices"], start=1):
        capability = slice_item["capability"]
        readiness = slice_item["readiness"]
        lines.extend(
            [
                f"### {index}. {capability['name']} (`{capability['id']}`)",
                "",
                f"- Status: `{status_label(capability)}`",
                f"- Priority: `{capability.get('priority', 'not specified')}`",
                f"- Outcome: {capability['outcome']}",
                f"- Readiness score: {readiness['score']}",
                "",
                "**Acceptance signals:**",
                "",
                bullet(capability.get("acceptance_signals", [])),
                "**Primary workflows:**",
                "",
            ]
        )
        if slice_item["workflows"]:
            for workflow_block in slice_item["workflows"]:
                workflow = workflow_block["workflow"]
                lines.append(f"- {object_ref(workflow)}: {workflow['summary']}")
        else:
            lines.append("- No linked workflows.")
        lines.extend(["", "**Actors:**", ""])
        if slice_item["actors"]:
            for actor_block in slice_item["actors"]:
                actor = actor_block["actor"]
                link_notes = []
                if actor_block.get("linked_directly"):
                    link_notes.append("direct")
                if actor_block.get("linked_via_workflow"):
                    link_notes.append("workflow")
                suffix = f" ({', '.join(link_notes)})" if link_notes else ""
                lines.append(f"- {object_ref(actor)}{suffix}: {actor['summary']}")
        else:
            lines.append("- No linked actors.")
        lines.extend(["", "**Data context:**", ""])
        if slice_item["data_context"]:
            for item in slice_item["data_context"]:
                data_model = item["data_model"]
                usage = []
                if item.get("direct_dependency"):
                    usage.append("direct dependency")
                if item.get("read_by_workflows"):
                    usage.append(f"read by {', '.join(item['read_by_workflows'])}")
                if item.get("written_by_workflows"):
                    usage.append(f"written by {', '.join(item['written_by_workflows'])}")
                usage_text = "; ".join(usage) if usage else "linked context"
                lines.append(
                    f"- {object_ref(data_model)} [{data_model['model_kind']}]: {usage_text}"
                )
        else:
            lines.append("- No linked data models.")
        lines.extend(["", "**Constraints:**", ""])
        if slice_item["constraints"]:
            constraints_by_id: dict[str, dict[str, Any]] = {}
            for item in slice_item["constraints"]:
                constraint = item["constraint"]
                entry = constraints_by_id.setdefault(
                    constraint["id"],
                    {"constraint": constraint, "applies_to": []},
                )
                entry["applies_to"].append(item["applies_to"])
            for entry in constraints_by_id.values():
                constraint = entry["constraint"]
                applies_to = ", ".join(sorted(set(entry["applies_to"])))
                lines.append(
                    f"- {object_ref(constraint)} [{constraint['importance']}]: {constraint['statement']} Applies to: {applies_to}."
                )
        else:
            lines.append("- No linked constraints.")
        lines.extend(["", "**Decisions:**", ""])
        if slice_item["decisions"]:
            decisions_by_id: dict[str, dict[str, Any]] = {}
            for item in slice_item["decisions"]:
                decision = item["decision"]
                entry = decisions_by_id.setdefault(
                    decision["id"],
                    {"decision": decision, "touches": []},
                )
                entry["touches"].append(item["touches"])
            for entry in decisions_by_id.values():
                decision = entry["decision"]
                touches = ", ".join(sorted(set(entry["touches"])))
                lines.append(
                    f"- {object_ref(decision)} [{decision['decision_status']}]: {decision['statement']} Touches: {touches}."
                )
        else:
            lines.append("- No linked decisions.")
        lines.append("")
    return "\n".join(lines)


def render_workflow_summary(document: dict[str, Any]) -> str:
    lines = ["## Workflow Summary", ""]
    for workflow in document["workflows"]:
        lines.extend(
            [
                f"### {workflow['name']} (`{workflow['id']}`)",
                "",
                f"- Status: `{status_label(workflow)}`",
                f"- Trigger: {workflow['trigger']}",
                f"- Result: {workflow['result']}",
                "",
                "**Steps:**",
                "",
            ]
        )
        for step in sorted(workflow["steps"], key=lambda item: item.get("order", 9999)):
            step_kind = f" [{step['step_kind']}]" if step.get("step_kind") else ""
            lines.append(
                f"- `{step['id']}`{step_kind}: {step['action']} -> {step['system_response']}"
            )
        if workflow.get("transitions"):
            lines.extend(["", "**Transitions:**", ""])
            for transition in workflow["transitions"]:
                condition = f" when {transition['condition']}" if transition.get("condition") else ""
                lines.append(
                    f"- `{transition['from_step_id']}` -> `{transition['to_step_id']}` "
                    f"({transition['transition_kind']}){condition}"
                )
        if workflow.get("exceptions"):
            lines.extend(["", "**Exceptions:**", ""])
            lines.append(bullet(workflow["exceptions"]).rstrip())
        lines.append("")
    return "\n".join(lines)


def render_data_summary(document: dict[str, Any]) -> str:
    groups = {
        "primary_entity": "Primary Entities",
        "junction_entity": "Junction Entities",
        "derived_projection": "Derived Projections",
        "reference_entity": "Reference Entities",
    }
    lines = ["## Data Model Summary", ""]
    for model_kind, heading in groups.items():
        models = [item for item in document["data_models"] if item["model_kind"] == model_kind]
        lines.extend([f"### {heading}", ""])
        if not models:
            lines.extend(["- None specified.", ""])
            continue
        for data_model in sorted(models, key=lambda item: item["name"]):
            sensitivity = data_model.get("sensitivity", "not specified")
            lines.append(f"- {object_ref(data_model)}: {data_model['summary']} Sensitivity: `{sensitivity}`.")
            if data_model.get("derived_from"):
                lines.append(f"  Derived from: {', '.join(data_model['derived_from'])}.")
            if data_model.get("key_fields"):
                field_names = ", ".join(field["name"] for field in data_model["key_fields"])
                lines.append(f"  Key fields: {field_names}.")
        lines.append("")
    return "\n".join(lines)


def render_integrations(document: dict[str, Any]) -> str:
    lines = ["## Integration Summary", ""]
    if not document["integrations"]:
        return "\n".join([*lines, "- None specified.", ""])
    for integration in sorted(document["integrations"], key=lambda item: item["name"]):
        lines.extend(
            [
                f"### {integration['name']} (`{integration['id']}`)",
                "",
                f"- Status: `{status_label(integration)}`",
                f"- Type: `{integration['integration_type']}`",
                f"- Dependency level: `{integration['dependency_level']}`",
                f"- Purpose: {integration['purpose']}",
                f"- Failure impact: {integration.get('failure_impact', 'Not specified.')}",
                f"- Fallback mode: {integration.get('fallback_mode', 'Not specified.')}",
                "",
            ]
        )
    return "\n".join(lines)


def render_constraints_and_decisions(document: dict[str, Any]) -> str:
    lines = ["## Constraints And Open Decisions", "", "### Constraints", ""]
    if document["constraints"]:
        for constraint in sorted(
            document["constraints"],
            key=lambda item: (
                {"critical": 0, "high": 1, "medium": 2, "low": 3}.get(item["importance"], 9),
                item["name"],
            ),
        ):
            lines.append(
                f"- {object_ref(constraint)} [{constraint['importance']}, {constraint['enforcement_layer']}]: {constraint['statement']}"
            )
    else:
        lines.append("- None specified.")
    lines.extend(["", "### Open Or Unresolved Decisions", ""])
    unresolved = [item for item in document["decisions"] if item["decision_status"] != "resolved"]
    if unresolved:
        for decision in sorted(unresolved, key=lambda item: (item["decision_status"], item["name"])):
            confidence = decision.get("confidence", "not specified")
            lines.append(
                f"- {object_ref(decision)} [{decision['decision_status']}, confidence: {confidence}]: {decision['statement']}"
            )
    else:
        lines.append("- None.")
    lines.extend(["", "### Resolved Decisions", ""])
    resolved = [item for item in document["decisions"] if item["decision_status"] == "resolved"]
    if resolved:
        for decision in sorted(resolved, key=lambda item: item["name"]):
            lines.append(
                f"- {object_ref(decision)}: {decision.get('resolution', 'Resolved with no resolution text.')}"
            )
    else:
        lines.append("- None.")
    lines.append("")
    return "\n".join(lines)


def render_agent_packet(document: dict[str, Any], projection: dict[str, Any]) -> str:
    unresolved = [item for item in document["decisions"] if item["decision_status"] != "resolved"]
    lines = [
        "## AI Coding-Agent Handoff Packet",
        "",
        "Use this packet as derived implementation context. The canonical model remains the source of truth.",
        "",
        "### Instructions",
        "",
        "- Build from capability slices, not from object-type sections alone.",
        "- Do not mutate the canonical model unless explicitly asked.",
        "- Treat constraints as implementation requirements or acceptance checks.",
        "- Treat unresolved decisions as blockers or explicit assumptions before coding dependent behavior.",
        "- Preserve derived projections as generated artifacts.",
        "- Re-run ProductGraph validation after any canonical model change.",
        "",
        "### Suggested Build Order",
        "",
    ]
    for index, slice_item in enumerate(projection["capability_slices"], start=1):
        capability = slice_item["capability"]
        blockers = slice_item["readiness"].get("blocking_decision_ids", [])
        blocker_text = f" Blocking decisions: {', '.join(blockers)}." if blockers else ""
        lines.append(f"{index}. {capability['name']} (`{capability['id']}`).{blocker_text}")
    lines.extend(["", "### Decisions To Resolve Before Committing Dependent Behavior", ""])
    if unresolved:
        for decision in unresolved:
            lines.append(f"- `{decision['id']}`: {decision['statement']}")
    else:
        lines.append("- None.")
    lines.append("")
    return "\n".join(lines)


def render_handoff(document: dict[str, Any], projection: dict[str, Any], model_path: str) -> str:
    sections = [
        render_front_matter(document, model_path),
        render_product_brief(document, projection),
        render_implementation_brief(document, projection),
        render_capability_plan(projection),
        render_workflow_summary(document),
        render_data_summary(document),
        render_integrations(document),
        render_constraints_and_decisions(document),
        render_agent_packet(document, projection),
    ]
    return "\n\n".join(section.rstrip() for section in sections) + "\n"


def main() -> int:
    args = parse_args()
    document = load_json(args.model)
    schema = load_json(args.schema)

    try:
        validate_document(document, schema)
    except ValidationErrorReport as exc:
        print("Development handoff aborted because validation failed.", file=sys.stderr)
        for error in exc.errors:
            print(f"- {error}", file=sys.stderr)
        if exc.warnings:
            print("Warnings:", file=sys.stderr)
            for warning in exc.warnings:
                print(f"- {warning}", file=sys.stderr)
        return 1

    projection = build_builder_view_projection(document)
    handoff = render_handoff(document, projection, Path(args.model).as_posix())

    if args.output:
        Path(args.output).write_text(handoff, encoding="utf-8")
    else:
        print(handoff, end="")

    return 0


if __name__ == "__main__":
    sys.exit(main())
