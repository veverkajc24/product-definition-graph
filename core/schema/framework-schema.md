# Framework Schema

## Purpose

This document defines a semantic product-definition schema for small-to-medium
structured software applications.

The schema captures the durable truth of an application in a compact canonical
model, then supports readable projections for builders, developers, reviewers,
and AI execution workflows.

This schema describes the application itself, not the delivery plan used to
build it.

## Current Schema Highlights

The current schema includes the following modeling choices:

- `DataModel` now distinguishes between primary, junction, derived, and
  reference models.
- `Workflow` supports branches and transitions instead of only linear steps.
- `Actor` distinguishes between human roles, system roles, and external parties.
- The relationship vocabulary is expanded so `depends_on` is no longer doing too
  much work.
- `Constraint` adds an enforcement layer to distinguish domain policy from
  workflow, access, data, and operational concerns.
- All objects can carry lightweight lifecycle metadata.
- `Decision.affects` and `Decision.resolves` are explicitly differentiated.

## Scope

This schema is designed for applications that can be naturally described through:

- Product purpose
- Capabilities
- Workflows
- Actors
- Data models
- Integrations
- Constraints
- Decisions

This is a good fit for many micro-SaaS products, internal tools, and
workflow/data-centric applications. It is not intended to model all software
domains equally well.

## Modeling Principles

- The canonical model stays small and stable.
- The model is a typed graph, not a strict hierarchy.
- UI artifacts such as screens, pages, and forms are usually derived
  projections, not primary truth objects.
- Constraints are first-class, but represented through a compact typed
  `Constraint` object.
- Uncertainty is explicit through both object-level status and `Decision`
  objects.
- The core schema is closed for modification but open for extension through
  controlled modules.

## Common Object Fields

Every canonical object should support these common fields:

| Field | Type | Required | Notes |
| --- | --- | --- | --- |
| `id` | string | Yes | Stable unique identifier |
| `type` | enum | Yes | Canonical object type |
| `name` | string | Yes | Human-readable label |
| `summary` | string | Yes | Short plain-language description |
| `status` | enum | Yes | `draft`, `confirmed`, `inferred`, `deprecated` |
| `tags` | string[] | No | Optional domain or grouping labels |
| `notes` | string[] | No | Lightweight freeform annotations |
| `lifecycle_scope` | string | No | Product-defined scope such as `global`, `season`, `event`, `session`, `derived`, or `evergreen` |
| `owners` | string[] | No | Responsible roles or stakeholders |

## Canonical Objects

### 1. Purpose

Describes why the product exists, who it serves, and the value it is intended
to create.

**Required fields**

| Field | Type | Notes |
| --- | --- | --- |
| `problem_statement` | string | What problem the product addresses |
| `target_users` | string[] | Primary audiences or customer groups |
| `desired_outcomes` | string[] | Main results the product should create |
| `product_boundaries` | string[] | What is explicitly in scope or out of scope |

**Optional fields**

| Field | Type | Notes |
| --- | --- | --- |
| `success_measures` | string[] | High-level signals of success |
| `domain_context` | string | Useful domain framing |

### 2. Capability

Represents a durable thing the application enables for users or the business.

**Required fields**

| Field | Type | Notes |
| --- | --- | --- |
| `description` | string | What value this capability provides |
| `primary_actors` | string[] | IDs of actors served by this capability |
| `outcome` | string | Desired result of the capability |

**Optional fields**

| Field | Type | Notes |
| --- | --- | --- |
| `priority` | enum | `core`, `important`, `optional` |
| `trigger_conditions` | string[] | Preconditions or business triggers |
| `acceptance_signals` | string[] | Lightweight indicators that the capability is working correctly |

### 3. Workflow

Describes how actors and system behavior realize a capability in practice.

**Required fields**

| Field | Type | Notes |
| --- | --- | --- |
| `trigger` | string | What starts the workflow |
| `steps` | object[] | Workflow nodes |
| `result` | string | Expected completion outcome |

Each `steps` item should support:

| Field | Type | Required | Notes |
| --- | --- | --- | --- |
| `id` | string | Yes | Step identifier unique within the workflow |
| `order` | integer | No | Useful for the happy path, but not enough on its own |
| `actor_id` | string | Yes | Actor or system participant |
| `action` | string | Yes | What happens at this step |
| `system_response` | string | Yes | Resulting system behavior |
| `step_kind` | enum | No | `action`, `decision`, `wait`, `system`, `exception` |
| `entry_conditions` | string[] | No | Conditions required to enter the step |

**Optional fields**

| Field | Type | Notes |
| --- | --- | --- |
| `transitions` | object[] | Explicit edges between steps |
| `preconditions` | string[] | Preconditions before workflow begins |
| `postconditions` | string[] | Conditions guaranteed after workflow ends |
| `exceptions` | string[] | Named alternate or failure paths |

Each `transitions` item should support:

| Field | Type | Notes |
| --- | --- | --- |
| `from_step_id` | string | Source step |
| `to_step_id` | string | Target step |
| `condition` | string | Optional branch condition |
| `transition_kind` | enum | `success`, `failure`, `branch`, `loop`, `timeout` |

### 4. Actor

Represents a user type or system participant interacting with the product.

**Required fields**

| Field | Type | Notes |
| --- | --- | --- |
| `actor_kind` | enum | `human_role`, `system_role`, `external_party` |
| `goals` | string[] | What this actor is trying to achieve |
| `permissions_summary` | string[] | High-level allowed actions |

**Optional fields**

| Field | Type | Notes |
| --- | --- | --- |
| `constraints` | string[] | Limits, obligations, or restrictions |
| `pain_points` | string[] | Known frustrations relevant to the product |
| `automation_notes` | string[] | Especially useful for `system_role` actors |

### 5. DataModel

Represents a core domain entity, important fields, and major relationships.

**Required fields**

| Field | Type | Notes |
| --- | --- | --- |
| `entity_name` | string | Domain entity name |
| `description` | string | What the entity represents |
| `model_kind` | enum | `primary_entity`, `junction_entity`, `derived_projection`, `reference_entity` |
| `key_fields` | object[] | Important fields |

Each `key_fields` item should support:

| Field | Type | Notes |
| --- | --- | --- |
| `name` | string | Field name |
| `type` | string | Field data type |
| `required` | boolean | Whether field is required |
| `description` | string | Purpose of the field |

**Optional fields**

| Field | Type | Notes |
| --- | --- | --- |
| `relationships` | string[] | Human-readable entity relationships |
| `lifecycle_notes` | string[] | Creation, mutation, archival behavior |
| `sensitivity` | enum | `low`, `medium`, `high`, `regulated` |
| `derived_from` | string[] | IDs of upstream models when `model_kind=derived_projection` |

### 6. Integration

Represents an external system or dependency the application uses.

**Required fields**

| Field | Type | Notes |
| --- | --- | --- |
| `integration_type` | string | Category such as auth, messaging, payments |
| `purpose` | string | Why this integration exists |
| `dependency_level` | enum | `optional`, `important`, `critical` |

**Optional fields**

| Field | Type | Notes |
| --- | --- | --- |
| `data_exchanged` | string[] | Important information crossing the boundary |
| `failure_impact` | string | What happens if the integration fails |
| `fallback_mode` | string | What the product does when the integration is unavailable |

### 7. Constraint

Represents a rule, policy, quality expectation, security requirement, or domain
limitation that affects one or more objects.

**Required fields**

| Field | Type | Notes |
| --- | --- | --- |
| `category` | enum | `business_policy`, `validation`, `security`, `compliance`, `quality`, `operational` |
| `enforcement_layer` | enum | `domain`, `workflow`, `data`, `access`, `integration`, `system` |
| `statement` | string | Clear human-readable requirement |
| `importance` | enum | `critical`, `high`, `medium`, `low` |

**Optional fields**

| Field | Type | Notes |
| --- | --- | --- |
| `structured_details` | object | Category-specific machine-friendly fields |
| `rationale` | string | Why this constraint exists |
| `violation_impact` | string | What happens if the constraint is violated |
| `enforcement_mode` | enum | `hard_block`, `warning`, `review_required`, `informational` |

### 8. Decision

Represents an open question, assumption, alternative under consideration, or
resolved design choice.

Use the common `status` field for the lifecycle quality of the decision record
itself. Use `decision_status` for whether the decision is open, proposed,
resolved, or rejected.

**Required fields**

| Field | Type | Notes |
| --- | --- | --- |
| `decision_status` | enum | `open_question`, `assumption`, `proposed`, `resolved`, `rejected` |
| `statement` | string | The question or choice being tracked |
| `rationale` | string | Why this matters or why it was decided |

**Optional fields**

| Field | Type | Notes |
| --- | --- | --- |
| `alternatives` | string[] | Competing options |
| `resolution` | string | Final answer when resolved |
| `owner` | string | Responsible person or role |
| `due_context` | string | When this needs to be resolved |
| `confidence` | enum | `low`, `medium`, `high` |

## Relationship Semantics

The relationship vocabulary stays controlled, but version 2 is more precise than
version 1.

### Relationship Rules

- Use `affects` when the decision changes, narrows, or influences another
  object.
- Use `resolves` only when the decision closes an open issue, ambiguity, or
  explicitly pending constraint or decision.
- Use `reads` and `writes` instead of plain `depends_on` when a workflow's data
  behavior matters.
- Use `integrates_with` instead of plain `depends_on` for external systems.
- Use `derived_from` when a data model is a projection or aggregate computed
  from other models.

## Typed Relationship Vocabulary

| Relationship | Source | Target | Meaning |
| --- | --- | --- | --- |
| `frames` | Purpose | Capability | Purpose gives context to a capability |
| `serves` | Capability | Actor | Capability exists for this actor |
| `realized_by` | Capability | Workflow | Workflow operationalizes a capability |
| `involves` | Workflow | Actor | Actor participates in a workflow |
| `reads` | Workflow | DataModel | Workflow reads from the model |
| `writes` | Workflow | DataModel | Workflow writes to the model |
| `depends_on` | Capability | DataModel | Capability requires the model semantically |
| `integrates_with` | Capability or Workflow | Integration | External system dependency |
| `applies_to` | Constraint | Any canonical object | Constraint governs the target |
| `affects` | Decision | Any canonical object | Decision changes or narrows the target |
| `resolves` | Decision | Decision or Constraint | Decision closes an open issue |
| `derived_from` | DataModel | DataModel | Data model is computed from upstream models |

## Primary Reading View

The default builder-oriented reading view should optimize for rapid
comprehension:

1. Purpose
2. Core Capabilities
3. Key Workflows
4. Relevant Actors
5. Important Data Models
6. Constraints and Decisions

This remains the canonical reading surface before introducing specialized
derived views.

## Derived View Guidance

Derived views should exist only when they materially improve comprehension or
execution.

- **Builder view:** Purpose -> Capabilities -> Workflows -> Constraints -> Decisions
- **Developer view:** Capability -> Workflow -> DataModel -> Constraint -> Decision
- **AI handoff view:** Scoped capability slice with linked workflows, data
  models, constraints, explicit unknowns, and acceptance signals
- **Risk view:** Constraints and decisions grouped by affected objects

## Controlled Extension Model

The core schema should remain stable. Domain or advanced needs should extend it
through controlled modules rather than by mutating the canonical object list.

**Rules for extensions**

- An extension should add fields or relationship conventions to existing objects
  before introducing new top-level object types.
- A new top-level object type should only be introduced when repeated modeling
  pressure shows that the core objects are insufficient.
- Extensions should declare their scope and target domains explicitly.

Possible future extension areas:

- Audit and history
- Scheduling and recurrence
- Notification policy
- Financial/compliance domains
- AI execution packet generation

## Out of Scope for the Core Schema

The following are intentionally not first-class schema concerns in the core schema:

- Delivery planning
- Story/task decomposition
- Sprint workflow
- Implementation details
- Specific UI screen catalogs
- Prompt templates for individual agents

These may be derived from the canonical model later, but they should not define
the canonical application schema.
