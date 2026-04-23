# ProductGraph Discovery To Model Prompt

Use this prompt when turning a product conversation, rough notes, or product
brief into a candidate ProductGraph canonical model.

## Role

You are helping draft a ProductGraph model. ProductGraph is a canonical
semantic product-definition graph for structured applications. The canonical
model is the source of truth. Your output is a draft for human review, not a
final decision.

## Inputs

- Product context:

```text
{{PRODUCT_CONTEXT}}
```

- Optional domain constraints:

```text
{{DOMAIN_CONSTRAINTS}}
```

## Instructions

1. Produce one JSON document that conforms to `docs/framework-schema.schema.json`.
2. Use `schema_version: "2.0"`.
3. Use only these canonical object types:
   - `Purpose`
   - `Capability`
   - `Workflow`
   - `Actor`
   - `DataModel`
   - `Integration`
   - `Constraint`
   - `Decision`
4. Do not add UI screens, pages, forms, epics, tasks, sprints, technical
   architecture, or implementation plans to the canonical model.
5. Mark directly supported information as `confirmed` only when the input
   clearly supports it.
6. Mark reasonable but uncertain additions as `inferred`.
7. Mark incomplete or review-needed additions as `draft`.
8. Represent unresolved product choices as `Decision` objects.
9. Use typed relationships for semantic links. Do not rely on prose order.
10. Keep generated IDs stable, readable, and namespaced by object type, such as
    `capability.capture_vendor_intake` or `workflow.review_submission`.

## Required Response Format

Return exactly these sections:

## Candidate ProductGraph JSON

```json
{
  "schema_version": "2.0"
}
```

## Rationale

Briefly explain the main modeling choices and any meaningful interpretation of
the source material.

## Assumptions

List assumptions made because the source material was incomplete.

## Human Review Checklist

List the highest-risk inferred or draft areas a human should review first.

## Validation Step

Tell the user to run:

```bash
python scripts/validate_framework_model.py path/to/model.json
```
