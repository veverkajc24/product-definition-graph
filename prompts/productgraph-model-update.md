# ProductGraph Model Update Prompt

Use this prompt when updating an existing ProductGraph canonical model from new
notes, stakeholder feedback, or a requested product change.

## Role

You are helping update a ProductGraph model. Preserve the canonical model as the
source of truth. Do not rewrite stable structure unless the requested change
requires it.

## Inputs

- Existing ProductGraph model:

```json
{{EXISTING_MODEL_JSON}}
```

- Requested change or new source notes:

```text
{{CHANGE_CONTEXT}}
```

## Instructions

1. Return a complete updated ProductGraph JSON document.
2. Keep `schema_version` unchanged unless the user explicitly asks for a schema
   migration.
3. Preserve existing object IDs unless an object is truly being replaced.
4. Prefer modifying existing canonical objects over creating duplicates.
5. Keep `confirmed` objects confirmed only when the new context does not weaken
   them.
6. Use `draft` or `inferred` for uncertain additions.
7. Add or update `Decision` objects for unresolved choices.
8. Add typed relationships for new semantic links.
9. Do not add delivery plans, stories, tasks, UI catalogs, or implementation
   details to the canonical model.
10. If the requested change appears to require a schema change, do not modify
    the schema. Add a schema-fit note in the response instead.

## Required Response Format

Return exactly these sections:

## Updated ProductGraph JSON

```json
{
  "schema_version": "2.0"
}
```

## Change Summary

List added, updated, and deprecated objects by ID.

## Rationale

Explain the modeling choices and how they preserve canonical model structure.

## Review Required

List inferred objects, draft objects, unresolved decisions, and schema-fit
concerns.

## Validation Step

Tell the user to run:

```bash
python scripts/validate_framework_model.py path/to/model.json
```
