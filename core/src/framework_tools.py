from __future__ import annotations

import json
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Iterable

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


def write_json(path: str | Path, payload: dict[str, Any]) -> None:
    Path(path).write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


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
    document: dict[str, Any],
    schema: dict[str, Any],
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

    for workflow in document["workflows"]:
        step_ids = _workflow_step_ids(workflow)
        for step in workflow["steps"]:
            actor_id = step["actor_id"]
            actor = objects.get(actor_id)
            if actor is None:
                errors.append(f"{workflow['id']} step {step['id']}: unknown actor_id {actor_id}")
            elif actor["type"] != "Actor":
                errors.append(
                    f"{workflow['id']} step {step['id']}: actor_id {actor_id} must reference an Actor"
                )
        for transition in workflow.get("transitions", []):
            if transition["from_step_id"] not in step_ids:
                errors.append(
                    f"{workflow['id']}: transition source {transition['from_step_id']} does not exist"
                )
            if transition["to_step_id"] not in step_ids:
                errors.append(
                    f"{workflow['id']}: transition target {transition['to_step_id']} does not exist"
                )

    for capability in document["capabilities"]:
        for actor_id in capability["primary_actors"]:
            actor = objects.get(actor_id)
            if actor is None:
                errors.append(f"{capability['id']}: unknown primary actor {actor_id}")
            elif actor["type"] != "Actor":
                errors.append(
                    f"{capability['id']}: primary actor {actor_id} must reference an Actor"
                )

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
            errors.append(
                f"{relationship['source_id']} cannot use relationship {relationship['relationship']} as a {source['type']}"
            )
        if target["type"] not in allowed_targets:
            errors.append(
                f"{relationship['target_id']} cannot be target of {relationship['relationship']} as a {target['type']}"
            )

        if relationship["relationship"] == "resolves":
            if source.get("decision_status") != "resolved":
                errors.append(
                    f"{relationship['source_id']} uses resolves but decision_status is {source.get('decision_status')}"
                )
        if relationship["relationship"] == "derived_from":
            derived_relationship_targets[source["id"]].add(target["id"])
            if source.get("model_kind") != "derived_projection":
                errors.append(
                    f"{relationship['source_id']} uses derived_from but model_kind is {source.get('model_kind')}"
                )

    for data_model in document["data_models"]:
        declared = set(data_model.get("derived_from", []))
        if declared and data_model.get("model_kind") != "derived_projection":
            errors.append(
                f"{data_model['id']} declares derived_from but model_kind is {data_model.get('model_kind')}"
            )
        for target_id in declared:
            target = objects.get(target_id)
            if target is None:
                errors.append(f"{data_model['id']}: unknown derived_from target {target_id}")
            elif target["type"] != "DataModel":
                errors.append(
                    f"{data_model['id']}: derived_from target {target_id} must reference a DataModel"
                )
        if declared != derived_relationship_targets.get(data_model["id"], set()):
            if declared or derived_relationship_targets.get(data_model["id"]):
                errors.append(
                    f"{data_model['id']}: derived_from field does not match derived_from relationships"
                )

    serves_targets: dict[str, set[str]] = defaultdict(set)
    for relationship in document["relationships"]:
        if relationship["relationship"] == "serves":
            serves_targets[relationship["source_id"]].add(relationship["target_id"])
    for capability in document["capabilities"]:
        declared = set(capability["primary_actors"])
        linked = serves_targets.get(capability["id"], set())
        if declared - linked:
            warnings.append(
                f"{capability['id']}: primary actors missing serves relationships: {', '.join(sorted(declared - linked))}"
            )

    for decision in document["decisions"]:
        if decision["decision_status"] == "resolved" and not decision.get("resolution"):
            errors.append(f"{decision['id']}: resolved decisions must include resolution")
        if decision["decision_status"] != "resolved" and decision.get("resolution"):
            warnings.append(
                f"{decision['id']}: non-resolved decision includes resolution text"
            )

    if errors:
        raise ValidationErrorReport(errors, warnings)

    return objects, warnings


def _sorted_relationships(
    relationships: Iterable[dict[str, Any]],
    relation_name: str,
) -> list[dict[str, Any]]:
    return sorted(
        (rel for rel in relationships if rel["relationship"] == relation_name),
        key=lambda rel: (rel["source_id"], rel["target_id"]),
    )


def build_builder_view_projection(document: dict[str, Any]) -> dict[str, Any]:
    objects = index_objects(document)
    outbound: dict[str, list[dict[str, Any]]] = defaultdict(list)
    inbound: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for relationship in document["relationships"]:
        outbound[relationship["source_id"]].append(relationship)
        inbound[relationship["target_id"]].append(relationship)

    unresolved_decisions = [
        decision for decision in document["decisions"] if decision["decision_status"] != "resolved"
    ]
    capability_to_workflows = {
        capability["id"]: [
            objects[rel["target_id"]]
            for rel in _sorted_relationships(outbound[capability["id"]], "realized_by")
        ]
        for capability in document["capabilities"]
    }

    workflow_missing_data_links = 0
    for workflow in document["workflows"]:
        links = [
            rel for rel in outbound[workflow["id"]] if rel["relationship"] in {"reads", "writes"}
        ]
        if not links:
            workflow_missing_data_links += 1

    unlinked_constraints = 0
    for constraint in document["constraints"]:
        if not outbound[constraint["id"]]:
            unlinked_constraints += 1

    navigation = {
        "purpose": {
            "id": document["purpose"]["id"],
            "name": document["purpose"]["name"],
            "status": document["purpose"]["status"],
        },
        "capabilities": [],
        "workflows": [],
        "actors": [],
        "data_models": [],
        "constraints": [],
        "decisions": [],
    }

    for collection_name, nav_key in (
        ("workflows", "workflows"),
        ("actors", "actors"),
        ("data_models", "data_models"),
        ("constraints", "constraints"),
        ("decisions", "decisions"),
    ):
        for obj in sorted(document[collection_name], key=lambda item: item["name"]):
            entry = {
                "id": obj["id"],
                "name": obj["name"],
                "status": obj["status"],
                "lifecycle_scope": obj.get("lifecycle_scope"),
            }
            if collection_name == "decisions":
                entry["decision_status"] = obj["decision_status"]
            if collection_name == "constraints":
                entry["importance"] = obj["importance"]
            if collection_name == "data_models":
                entry["model_kind"] = obj["model_kind"]
            navigation[nav_key].append(entry)

    slices: list[dict[str, Any]] = []
    for capability_obj in sorted(
        document["capabilities"],
        key=lambda item: (
            {"core": 0, "important": 1, "optional": 2}.get(item.get("priority", "optional"), 9),
            item["name"],
        ),
    ):
        direct_actor_ids = [
            rel["target_id"] for rel in _sorted_relationships(outbound[capability_obj["id"]], "serves")
        ]
        workflows = capability_to_workflows[capability_obj["id"]]
        workflow_ids = {workflow["id"] for workflow in workflows}

        workflow_actor_ids: set[str] = set()
        data_usage: dict[str, dict[str, Any]] = {}
        integration_usage: dict[str, dict[str, Any]] = {}

        for workflow in workflows:
            for rel in outbound[workflow["id"]]:
                if rel["relationship"] == "involves":
                    workflow_actor_ids.add(rel["target_id"])
                if rel["relationship"] in {"reads", "writes"}:
                    usage = data_usage.setdefault(
                        rel["target_id"],
                        {
                            "source": objects[rel["target_id"]],
                            "direct_dependency": False,
                            "read_by_workflows": [],
                            "written_by_workflows": [],
                        },
                    )
                    key = "read_by_workflows" if rel["relationship"] == "reads" else "written_by_workflows"
                    usage[key].append(workflow["id"])
                if rel["relationship"] == "integrates_with":
                    usage = integration_usage.setdefault(
                        rel["target_id"],
                        {
                            "source": objects[rel["target_id"]],
                            "linked_via": set(),
                            "direct_dependency": False,
                        },
                    )
                    usage["linked_via"].add(workflow["id"])

        for rel in outbound[capability_obj["id"]]:
            if rel["relationship"] == "depends_on":
                usage = data_usage.setdefault(
                    rel["target_id"],
                    {
                        "source": objects[rel["target_id"]],
                        "direct_dependency": False,
                        "read_by_workflows": [],
                        "written_by_workflows": [],
                    },
                )
                usage["direct_dependency"] = True
            if rel["relationship"] == "integrates_with":
                usage = integration_usage.setdefault(
                    rel["target_id"],
                    {
                        "source": objects[rel["target_id"]],
                        "linked_via": set(),
                        "direct_dependency": False,
                    },
                )
                usage["direct_dependency"] = True

        actor_ids = []
        seen_actor_ids: set[str] = set()
        for actor_id in list(direct_actor_ids) + sorted(workflow_actor_ids):
            if actor_id not in seen_actor_ids:
                actor_ids.append(actor_id)
                seen_actor_ids.add(actor_id)

        slice_object_ids = {
            capability_obj["id"],
            *workflow_ids,
            *actor_ids,
            *data_usage.keys(),
            *integration_usage.keys(),
        }

        constraints: list[dict[str, Any]] = []
        decisions: list[dict[str, Any]] = []
        for object_id in list(slice_object_ids):
            for rel in inbound[object_id]:
                source = objects[rel["source_id"]]
                if rel["relationship"] == "applies_to" and source["type"] == "Constraint":
                    constraints.append(
                        {
                            "constraint_id": source["id"],
                            "applies_to": object_id,
                            "object_type": objects[object_id]["type"],
                            "direct": object_id == capability_obj["id"],
                            "constraint": source,
                        }
                    )
                if rel["relationship"] in {"affects", "resolves"} and source["type"] == "Decision":
                    decisions.append(
                        {
                            "decision_id": source["id"],
                            "relationship": rel["relationship"],
                            "touches": object_id,
                            "object_type": objects[object_id]["type"],
                            "direct": object_id == capability_obj["id"],
                            "decision": source,
                        }
                    )

        dedup_constraints: dict[tuple[str, str], dict[str, Any]] = {}
        for item in constraints:
            dedup_constraints[(item["constraint_id"], item["applies_to"])] = item
        constraints = sorted(
            dedup_constraints.values(),
            key=lambda item: (
                {"critical": 0, "high": 1, "medium": 2, "low": 3}.get(
                    item["constraint"]["importance"], 9
                ),
                item["constraint"]["name"],
                item["applies_to"],
            ),
        )

        dedup_decisions: dict[tuple[str, str, str], dict[str, Any]] = {}
        for item in decisions:
            dedup_decisions[(item["decision_id"], item["relationship"], item["touches"])] = item
        decisions = sorted(
            dedup_decisions.values(),
            key=lambda item: (
                item["decision"]["decision_status"] == "resolved",
                item["decision"]["name"],
                item["touches"],
            ),
        )

        blocking_decisions = [
            item
            for item in decisions
            if item["decision"]["decision_status"] in {"open_question", "proposed"}
        ]
        blocking_decision_ids = sorted({item["decision_id"] for item in blocking_decisions})
        unresolved_decision_ids = sorted(
            {
                item["decision_id"]
                for item in decisions
                if item["decision"]["decision_status"] != "resolved"
            }
        )
        readiness_checks = {
            "has_primary_actors": bool(capability_obj["primary_actors"]),
            "has_workflow": bool(workflows),
            "has_data_dependency": bool(data_usage),
            "has_constraint_context": bool(constraints),
            "has_acceptance_signals": bool(capability_obj.get("acceptance_signals")),
            "has_no_blocking_open_decisions": not blocking_decisions,
        }
        readiness_score = round(
            100
            * sum(1 for passed in readiness_checks.values() if passed)
            / len(readiness_checks),
            1,
        )

        slices.append(
            {
                "capability": capability_obj,
                "readiness": {
                    "score": readiness_score,
                    "checks": readiness_checks,
                    "blocking_decision_ids": blocking_decision_ids,
                    "unresolved_decision_ids": unresolved_decision_ids,
                },
                "workflows": [
                    {
                        "workflow": workflow,
                        "actors": [
                            objects[rel["target_id"]]
                            for rel in _sorted_relationships(outbound[workflow["id"]], "involves")
                        ],
                        "data_reads": [
                            objects[rel["target_id"]]
                            for rel in _sorted_relationships(outbound[workflow["id"]], "reads")
                        ],
                        "data_writes": [
                            objects[rel["target_id"]]
                            for rel in _sorted_relationships(outbound[workflow["id"]], "writes")
                        ],
                        "integrations": [
                            objects[rel["target_id"]]
                            for rel in _sorted_relationships(
                                outbound[workflow["id"]], "integrates_with"
                            )
                        ],
                    }
                    for workflow in workflows
                ],
                "actors": [
                    {
                        "actor": objects[actor_id],
                        "linked_directly": actor_id in direct_actor_ids,
                        "linked_via_workflow": actor_id in workflow_actor_ids,
                    }
                    for actor_id in actor_ids
                ],
                "data_context": [
                    {
                        "data_model": usage["source"],
                        "direct_dependency": usage["direct_dependency"],
                        "read_by_workflows": sorted(usage["read_by_workflows"]),
                        "written_by_workflows": sorted(usage["written_by_workflows"]),
                    }
                    for _, usage in sorted(data_usage.items(), key=lambda item: item[1]["source"]["name"])
                ],
                "integration_context": [
                    {
                        "integration": usage["source"],
                        "direct_dependency": usage["direct_dependency"],
                        "linked_via_workflows": sorted(usage["linked_via"]),
                    }
                    for _, usage in sorted(
                        integration_usage.items(), key=lambda item: item[1]["source"]["name"]
                    )
                ],
                "constraints": constraints,
                "decisions": decisions,
            }
        )

    for slice_item in sorted(
        slices,
        key=lambda item: (
            {"core": 0, "important": 1, "optional": 2}.get(
                item["capability"].get("priority", "optional"), 9
            ),
            item["capability"]["name"],
        ),
    ):
        navigation["capabilities"].append(
            {
                "id": slice_item["capability"]["id"],
                "name": slice_item["capability"]["name"],
                "status": slice_item["capability"]["status"],
                "priority": slice_item["capability"].get("priority"),
                "lifecycle_scope": slice_item["capability"].get("lifecycle_scope"),
                "unresolved_decisions": sum(
                    1 for _ in slice_item["readiness"]["unresolved_decision_ids"]
                ),
                "missing_links": {
                    "workflow": not slice_item["readiness"]["checks"]["has_workflow"],
                    "data": not slice_item["readiness"]["checks"]["has_data_dependency"],
                },
            }
        )

    all_objects = [document["purpose"], *[obj for key in OBJECT_COLLECTIONS for obj in document[key]]]
    health = {
        "total_objects": len(all_objects),
        "object_counts": dict(Counter(obj["type"] for obj in all_objects)),
        "draft_or_inferred_count": sum(
            1 for obj in all_objects if obj["status"] in {"draft", "inferred"}
        ),
        "unresolved_decision_count": len(unresolved_decisions),
        "capability_missing_workflow_count": sum(
            1 for capability in document["capabilities"] if not capability_to_workflows[capability["id"]]
        ),
        "workflow_missing_data_links_count": workflow_missing_data_links,
        "unlinked_constraint_count": unlinked_constraints,
    }

    return {
        "projection_version": "1.0",
        "projection_type": "builder_view",
        "source_schema_version": document["schema_version"],
        "source_document": {
            "metadata": document.get("metadata", {}),
            "purpose_id": document["purpose"]["id"],
        },
        "global_frame": {
            "purpose": document["purpose"],
            "model_health": health,
        },
        "navigation": navigation,
        "capability_slices": slices,
    }
