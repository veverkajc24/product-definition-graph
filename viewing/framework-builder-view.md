# Framework Builder View

## Purpose

This document defines the primary builder-facing workspace that sits on top of
the machine-readable canonical model in `core/schema/framework-schema.schema.json`.

The design goal is to make the canonical model editable and comprehensible
without turning the builder view into a second source of truth. The view should
feel like a guided convergence workspace: the canonical graph stays small and
typed, while the workspace assembles the right linked context for the builder at
the moment they are defining or reviewing the product.

## Design Stance

- Keep the canonical schema stable and small.
- Treat the builder view as a projection over the graph, not a parallel model.
- Optimize for cognitive mode, not org chart role labels.
- Make `Capability` the primary binding unit for work in progress.
- Keep `Purpose` always visible as the global frame.
- Surface constraints, decisions, and unresolved gaps early rather than burying
  them in drill-down screens.

## Why This Is the Primary View

The schema declares the default builder reading order:

1. Purpose
2. Core Capabilities
3. Key Workflows
4. Relevant Actors
5. Important Data Models
6. Constraints and Decisions

That ordering is good for reading, but not enough for authoring. Builders do
not usually define an application by filling one object type at a time. They
move between intent, behavior, rules, data, and unknowns.

The primary builder view should therefore keep the reading order as the
top-level frame, but operationalize it through capability slices. A capability
is where user value, workflow behavior, data dependence, policy, and unresolved
questions naturally meet.

## Input Contract

The view consumes one canonical document with this minimum shape:

- `purpose`
- `capabilities[]`
- `workflows[]`
- `actors[]`
- `data_models[]`
- `integrations[]`
- `constraints[]`
- `decisions[]`
- `relationships[]`

The view should not infer structure from prose section order. It should derive
everything from object fields plus typed relationships.

## Projection Model

### 1. Global Frame

The workspace begins with a single global frame derived from `purpose`.

It should show:

- Product name and summary
- Problem statement
- Desired outcomes
- In-scope versus out-of-scope boundaries
- Success measures
- Overall model health

Overall model health is computed, not stored. The initial signals should be:

- count of `draft` or `inferred` objects
- count of `Decision` objects where `decision_status != resolved`
- count of capabilities with no linked workflow
- count of workflows with no `reads` or `writes` relationships
- count of constraints not linked to any object

### 2. Capability Slice Assembly

For each capability, assemble a builder slice from the graph:

- the capability object itself
- linked actors via `serves`
- linked workflows via `realized_by`
- linked data models via:
  - direct `depends_on`
  - workflow `reads`
  - workflow `writes`
- linked integrations via `integrates_with`
- linked constraints via `applies_to`
- linked decisions via `affects` or `resolves`

Indirect relationships should stay visible, but labeled as indirect. The builder
must be able to distinguish:

- directly attached to the capability
- attached through a workflow
- attached through a linked data model

### 3. Overlay Model

Constraints and decisions act as overlays. They should not be separated into a
late-stage appendix.

Each slice should show:

- active constraints
- unresolved decisions
- resolved decisions that materially narrowed the slice
- object lifecycle signals such as `draft`, `confirmed`, `inferred`

### 4. Completeness Model

The builder view should continuously score each capability slice for definition
completeness. The score is advisory, not canonical.

A capability is definition-ready when it has:

- one or more primary actors
- at least one workflow
- at least one data dependency, direct or indirect
- at least one constraint or an explicit marker that no special constraints
  apply
- no blocking open decisions
- at least one acceptance signal

## Primary Workspace Layout

The primary workspace should use a three-pane structure.

### Left Rail: Model Navigation

The left rail is a graph-aware navigator, not just a table of contents.

It should contain:

- Purpose
- Capabilities
- Workflows
- Actors
- Data Models
- Constraints
- Decisions

Each item should display compact status signals:

- lifecycle status
- unresolved decision count
- missing-link warnings
- priority for capabilities

Filters should include:

- object type
- lifecycle status
- lifecycle scope
- priority
- unresolved decisions only
- constraints only

### Center Pane: Capability-Centric Builder Canvas

The center pane is the primary working area.

Default state:

1. Global purpose frame at the top
2. Capability list directly below
3. Selected capability expands into a full slice

Each capability slice should render in this order:

1. Capability header
2. Workflow stack
3. Actor context
4. Data and integration context
5. Constraint overlay
6. Decision overlay
7. Acceptance and completeness footer

The builder should be able to move from one slice to the next without changing
pages. This preserves flow and supports comparison across capabilities.

### Right Pane: Context Inspector

The right pane shows focused detail for the current selection.

Depending on selection, it should show:

- full object metadata
- inbound and outbound relationships
- related notes
- lifecycle context
- extension payloads
- edit history when available in a future module

For workflows, the inspector should also render:

- step list
- transitions
- exception paths
- entry, pre, and post conditions

## Slice Anatomy

### Capability Header

Show:

- name
- summary
- description
- priority
- lifecycle status
- primary actors
- trigger conditions
- outcome

The header should also show a compact readiness strip:

- workflows linked or missing
- data linked or missing
- constraints linked or missing
- open decisions count
- acceptance signals present or missing

### Workflow Stack

Render each linked workflow as a compact flow card.

Each card should show:

- trigger
- result
- ordered steps
- explicit transitions
- exceptions

The workflow card should support two modes:

- compact narrative mode for fast reading
- branch map mode for transition inspection

### Actor Context

Show only actors relevant to the selected capability slice.

Group them by `actor_kind`:

- human roles
- system roles
- external parties

Each actor card should emphasize:

- goals
- permissions summary
- constraints
- pain points or automation notes

### Data and Integration Context

Data models and integrations should be shown in two separate groups.

For data models, show:

- model kind
- summary
- key fields
- sensitivity
- whether the slice reads, writes, or only depends on the model semantically

For derived projections, also show:

- upstream source models
- whether the slice is a writer, reader, or both

For integrations, show:

- integration type
- dependency level
- purpose
- fallback mode
- failure impact

### Constraint Overlay

Constraints should be visible inline with the objects they govern.

Each constraint card should show:

- statement
- category
- enforcement layer
- importance
- enforcement mode
- rationale

The UI should support two display modes:

- inline overlay within the capability slice
- grouped risk sidebar for scanning all active constraints

### Decision Overlay

Decision cards should be visually distinct from constraints.

Each decision card should show:

- statement
- `decision_status`
- lifecycle status of the record itself
- confidence
- owner
- due context
- alternatives
- resolution when present

The builder should be able to filter slices by:

- open questions
- proposed decisions
- resolved decisions

## Interaction Model

### Editing

Edits happen on canonical objects, never on rendered prose.

The builder view should support:

- inline field editing
- relationship creation through typed pickers
- object creation from within a slice
- drag-to-link for valid relationship types

When a user creates a new object from a slice, the view should pre-link it to
the current capability where possible.

Examples:

- create workflow from a capability
- create constraint from a workflow or data model
- create decision from a constraint or capability

### Cross-Highlighting

Hover or selection in one pane should highlight linked objects in the others.

Examples:

- selecting a workflow highlights the actors and data models it touches
- selecting a decision highlights all affected objects
- selecting a derived projection highlights its upstream models

### Mode Switching

The product may later expose multiple views, but the primary builder workspace
should support lightweight mode shifts without losing context.

Initial mode toggles should be:

- `Definition`: normal builder workspace
- `Risk`: constraints and decisions emphasized
- `Readiness`: completeness signals emphasized
- `Graph`: relationship density emphasized

These are display modes over the same projection, not separate models.

## Default Ordering Rules

- Capabilities sort by `priority` then by `name`
- Workflows sort by the capability relationship order if explicitly stored later;
  otherwise by `name`
- Constraints sort by `importance`
- Decisions sort unresolved first, then by `confidence`
- Data models group by `model_kind` in this order:
  - `primary_entity`
  - `junction_entity`
  - `derived_projection`
  - `reference_entity`

## Empty and Error States

The builder view should guide completion rather than fail silently.

If a capability is missing a workflow:

- show a visible warning
- offer a one-click create-workflow action

If a workflow has no data relationships:

- warn that data behavior is unspecified

If a decision is open and blocks a capability:

- mark the slice as not definition-ready

If an object is referenced in relationships but missing from the document:

- flag the broken reference in the inspector and navigation rail

## Example: Golf League Manager Projection

For the golf league manager model, the primary builder view should open with:

- global frame for `purpose.golf_league_manager`
- three capability slices:
  - `capability.capture_attendance_responses`
  - `capability.coordinate_reminders`
  - `capability.finalize_round_results`

The first slice should show:

- member and organizer actor cards
- RSVP workflow and reminder-adjacent context
- event and attendance response data
- cutoff and privacy constraints
- reminder channel decision where relevant

The third slice should visibly surface that score entry ownership is still open,
which means the scoring slice is not fully definition-ready even though the rest
of the model is strong.

## Schema Impact

No core schema changes are required for this builder view.

The only additional assumptions are representation-level:

- the machine-readable document provides one root `purpose`
- relationships are explicit records instead of being inferred from document
  order
- view health and completeness indicators are derived, not stored as canonical
  truth

That keeps the schema stable while giving the builder workspace enough
structure to guide convergence.
