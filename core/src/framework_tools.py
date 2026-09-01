from __future__ import annotations

import json
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

try:
    import jsonschema
except ImportError as exc:  # pragma: no cover - handled at runtime
    raise SystemExit(
        "Missing dependency: jsonschema. Install it with `python -m pip install --user jsonschema`."
    ) from exc


OBJECT_COLLECTIONS = (
    "capabilities",
    "workflows",
    "actors",
    "data_models",
    "integrations",
    "constraints",
    "decisions",
)

VALID_RELATIONSHIPS: dict[str, tuple[set[str], set[str]]] = {
    "frames": ({"Purpose"}, {"Capability"}),
    "serves": ({"Capability"}, {"Actor"}),
    "realized_by": ({"Capability"}, {"Workflow"}),
    "involves": ({"Workflow"}, {"Actor"}),
    "reads": ({"Workflow"}, {"DataModel"}),
    "writes": ({"Workflow"}, {"DataModel"}),
    "depends_on": ({"Capability"}, {"DataModel"}),
    "integrates_with": ({"Capability", "Workflow"}, {"Integration"}),
    "applies_to": ({"Constraint"}, {"Purpose", "Capability", "Workflow", "Actor", "DataModel", "Integration", "Constraint", "Decision"}),
    "affects": ({"Decision"}, {"Purpose", "Capability", "Workflow", "Actor", "DataModel", "Integration", "Constraint", "Decision"}),
    "resolves": ({"Decision"}, {"Decision", "Constraint"}),
    "derived_from": ({"DataModel"}, {"DataModel"}),
}


class ValidationErrorReport(Exception):
    def __init__(self, errors: list[str], warnings: list[str] | None = None) -> None:
        super().__init__("\n".join(errors))
        self.errors = errors
        self.warnings = warnings or []


def load_json(path: str | Path) -> dict[str, Any]:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def _format_schema_error(error: jsonschema.ValidationError) -> str:
    location = ".".join(str(part) for part in error.absolute_path) or "<root>"
    return f"{location}: {error.message}"


def index_objects(document: dict[str, Any]) -> dict[str, dict[str, Any]]:
    objects = {document["purpose"]["id"]: document["purpose"]}
    for collection in OBJECT_COLLECTIONS:
        for obj in document[collection]:
            object_id = obj["id"]
            if object_id in objects:
                raise ValidationErrorReport([f"Duplicate object id: {object_id}"])
            objects[object_id] = obj
    return objects


def _workflow_step_ids(workflow: dict[str, Any]) -> set[str]:
    step_ids: set[str] = set()
    duplicates: set[str] = set()
    for step in workflow["steps"]:
        step_id = step["id"]
        if step_id in step_ids:
            duplicates.add(step_id)
        step_ids.add(step_id)
    if duplicates:
        raise ValidationErrorReport(
            [f"{workflow['id']}: duplicate step ids: {', '.join(sorted(duplicates))}"]
        )
    return step_ids


def validate_document(
    document: dict[str, Any], schema: dict[str, Any]
) -> tuple[dict[str, dict[str, Any]], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    validator = jsonschema.Draft202012Validator(schema)
    for error in sorted(validator.iter_errors(document), key=lambda item: list(item.absolute_path)):
        errors.append(_format_schema_error(error))
    if errors:
        raise ValidationErrorReport(errors)

    objects = index_objects(document)
    relationship_pairs = Counter(
        (rel["source_id"], rel["relationship"], rel["target_id"])
        for rel in document["relationships"]
    )
    for (source_id, relationship, target_id), count in relationship_pairs.items():
        if count > 1:
            warnings.append(
                f"Duplicate relationship {source_id} {relationship} {target_id} appears {count} times."
            )

    connected_object_ids = {
        object_id
        for relationship in document["relationships"]
        for object_id in (relationship["source_id"], relationship["target_id"])
    }
    orphaned_object_ids = sorted(set(objects) - connected_object_ids)
    if orphaned_object_ids:
        warnings.append(
            "Objects without canonical relationships: " + ", ".join(orphaned_object_ids)
        )

    for workflow in document["workflows"]:
        step_ids = _workflow_step_ids(workflow)
        for step in workflow["steps"]:
            actor = objects.get(step["actor_id"])
            if actor is None:
                errors.append(f"{workflow['id']} step {step['id']}: unknown actor_id {step['actor_id']}")
            elif actor["type"] != "Actor":
                errors.append(f"{workflow['id']} step {step['id']}: actor_id {step['actor_id']} must reference an Actor")
        for transition in workflow.get("transitions", []):
            if transition["from_step_id"] not in step_ids:
                errors.append(f"{workflow['id']}: transition source {transition['from_step_id']} does not exist")
            if transition["to_step_id"] not in step_ids:
                errors.append(f"{workflow['id']}: transition target {transition['to_step_id']} does not exist")

    for capability in document["capabilities"]:
        for actor_id in capability["primary_actors"]:
            actor = objects.get(actor_id)
            if actor is None:
                errors.append(f"{capability['id']}: unknown primary actor {actor_id}")
            elif actor["type"] != "Actor":
                errors.append(f"{capability['id']}: primary actor {actor_id} must reference an Actor")

    derived_relationship_targets: dict[str, set[str]] = defaultdict(set)
    for relationship in document["relationships"]:
        source = objects.get(relationship["source_id"])
        target = objects.get(relationship["target_id"])
        if source is None:
            errors.append(f"Unknown relationship source {relationship['source_id']}")
            continue
        if target is None:
            errors.append(f"Unknown relationship target {relationship['target_id']}")
            continue
        allowed_sources, allowed_targets = VALID_RELATIONSHIPS[relationship["relationship"]]
        if source["type"] not in allowed_sources:
            errors.append(f"{relationship['source_id']} cannot use relationship {relationship['relationship']} as a {source['type']}")
        if target["type"] not in allowed_targets:
            errors.append(f"{relationship['target_id']} cannot be target of {relationship['relationship']} as a {target['type']}")
        if relationship["relationship"] == "resolves" and source.get("decision_status") != "resolved":
            errors.append(f"{relationship['source_id']} uses resolves but decision_status is {source.get('decision_status')}")
        if relationship["relationship"] == "derived_from":
            derived_relationship_targets[source["id"]].add(target["id"])
            if source.get("model_kind") != "derived_projection":
                errors.append(f"{relationship['source_id']} uses derived_from but model_kind is {source.get('model_kind')}")

    for data_model in document["data_models"]:
        declared = set(data_model.get("derived_from", []))
        if declared and data_model.get("model_kind") != "derived_projection":
            errors.append(f"{data_model['id']} declares derived_from but model_kind is {data_model.get('model_kind')}")
        for target_id in declared:
            target = objects.get(target_id)
            if target is None:
                errors.append(f"{data_model['id']}: unknown derived_from target {target_id}")
            elif target["type"] != "DataModel":
                errors.append(f"{data_model['id']}: derived_from target {target_id} must reference a DataModel")
        if declared != derived_relationship_targets.get(data_model["id"], set()):
            if declared or derived_relationship_targets.get(data_model["id"]):
                errors.append(f"{data_model['id']}: derived_from field does not match derived_from relationships")

    serves_targets: dict[str, set[str]] = defaultdict(set)
    for relationship in document["relationships"]:
        if relationship["relationship"] == "serves":
            serves_targets[relationship["source_id"]].add(relationship["target_id"])
    for capability in document["capabilities"]:
        declared = set(capability["primary_actors"])
        linked = serves_targets.get(capability["id"], set())
        if declared - linked:
            warnings.append(f"{capability['id']}: primary actors missing serves relationships: {', '.join(sorted(declared - linked))}")

    for decision in document["decisions"]:
        if decision["decision_status"] == "resolved" and not decision.get("resolution"):
            errors.append(f"{decision['id']}: resolved decisions must include resolution")
        if decision["decision_status"] != "resolved" and decision.get("resolution"):
            warnings.append(f"{decision['id']}: non-resolved decision includes resolution text")

    if errors:
        raise ValidationErrorReport(errors, warnings)
    return objects, warnings
