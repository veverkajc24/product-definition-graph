---
name: product-graph-discovery
description: "Use when: a user wants to brain dump a software product idea, brainstorm product scope, discover requirements, clarify capabilities, or turn an idea into a complete product-definition graph. Guides an iterative interview and produces a validated canonical framework model."
---

# Product Graph Discovery

Turn an unstructured product idea into a complete, schema-valid product
definition graph. This is a discovery conversation, not delivery planning or
UI design. Continue the interview until the user explicitly confirms that the
scope is complete.

## Framework Resources

Read these before creating or updating a model:

- `core/schema/framework-schema.md` for object and relationship semantics.
- `core/schema/framework-schema.schema.json` for the required JSON contract.
- `design/scripts/validate_framework_model.py` for validation.

Write the working canonical model to `output/<product-slug>-model.json` unless
the user chooses another location. Use lowercase hyphenated IDs, prefixed by
type: `purpose-`, `capability-`, `workflow-`, `actor-`, `data-`,
`integration-`, `constraint-`, and `decision-`.

## Conversation Protocol

### 1. Capture the Brain Dump

Invite the user to provide everything they have, in any form: a sentence,
notes, constraints, examples, desired behavior, users, or frustrations. Do not
force a template at this stage. Extract the initial purpose, actors,
capabilities, terms, assumptions, and unknowns.

Immediately create or update the working model after each substantive answer:

- Record user-stated facts as `confirmed`.
- Record reasonable interpretations as `inferred` and explain them briefly in
  the conversation.
- Record unresolved assumptions and questions as `Decision` objects with
  `decision_status: "open_question"` or `"assumption"`.
- Do not silently invent product behavior, policies, entities, integrations,
  or roles to make the graph appear complete.

Give a compact recap of what changed in the model before asking the next
questions. This gives the user a chance to correct the product definition as
it grows.

### 2. Drive Focused Discovery Rounds

Ask two to five high-leverage questions per round. Adapt the questions to the
model's current gaps and to the user's language. Prefer concrete scenario
questions that reveal behavior over abstract checklist questions. Ask one
expansion question in each round, such as "What happens immediately before or
after that?" or "Who else needs visibility or control here?"

Cover these areas before proposing closure:

1. **Purpose and boundaries**: problem, target users, desired outcomes, success
   measures, in-scope and explicitly out-of-scope work.
2. **Actors and access**: human roles, system roles, external parties, goals,
   permissions, pain points, and separation-of-duties needs.
3. **Capabilities**: durable product outcomes, priority, triggers, and
   acceptance signals. Distinguish a user outcome from a screen or an
   implementation detail.
4. **Workflows**: trigger, happy path, decisions, alternate paths, failures,
   waits/timeouts, result, and participating actors.
5. **Data**: core entities, required fields, ownership, lifecycle, important
   relationships, derived views, retention, and sensitive information.
6. **Integrations**: authentication, import/export, messaging, payments, and
   other external dependencies, including failure impact and fallback.
7. **Constraints and risks**: business rules, validation, security, compliance,
   quality, operational needs, and consequences of violation.
8. **Decisions and scope pressure**: ambiguities, alternatives, assumptions,
   deferred choices, exclusions, and ideas the user may have omitted.

When a topic does not apply, confirm that explicitly and represent the choice
as a product boundary or resolved decision where useful. Do not keep asking
about a topic after the user has deliberately ruled it out.

### 3. Build a Connected Graph

Maintain all required top-level arrays, including empty `integrations` only
when no external dependency applies. Add typed relationship edges as objects
are discovered:

- `frames`: Purpose -> Capability
- `serves`: Capability -> Actor
- `realized_by`: Capability -> Workflow
- `involves`: Workflow -> Actor
- `reads` / `writes`: Workflow -> DataModel
- `depends_on`: Capability -> DataModel
- `integrates_with`: Capability or Workflow -> Integration
- `applies_to`: Constraint -> governed object
- `affects`: Decision -> object narrowed or influenced
- `resolves`: Decision -> Decision or Constraint closed by that decision
- `derived_from`: derived DataModel -> upstream DataModel

Use each object type's required fields. A workflow must describe its actual
steps and transitions where branching matters; never use a linear list to hide
an approval, rejection, retry, timeout, or other meaningful branch. Avoid
duplicate edges and disconnected objects unless their isolation is intentional
and documented.

### 4. Test for Completeness

After the coverage areas have been discussed, present a concise model summary:
purpose, actors, core capabilities, major workflows, key data models,
integrations, constraints, and open decisions. Then ask both:

1. "What feature, user, scenario, rule, integration, or edge case have we not
   covered that you want in scope?"
2. "Are you ready to treat this as the complete current product scope?"

If the user adds anything, reopen the relevant discovery area, update the
graph, and repeat the completeness test. If they are unsure, turn the gap into
an explicit open decision and ask targeted follow-up questions. Do not claim
the product scope is complete merely because all schema fields are populated.

### 5. Validate and Close

Only when the user confirms scope closure:

1. Validate the model:

   ```powershell
   python design/scripts/validate_framework_model.py output/<product-slug>-model.json
   ```

2. Repair schema or graph-integrity errors and rerun validation.
3. Report the final file path, validation result, object and relationship
   counts, explicit product boundaries, and any remaining open decisions.
4. State plainly that open decisions are intentional unresolved scope, not
   assumed requirements.

## Interview Quality Bar

- Be curious and specific. Follow consequential details until their effects on
  people, workflow, data, policy, or operations are understood.
- Challenge vague requirements with examples, alternatives, and failure cases,
  without turning the interview into an interrogation.
- Keep each turn digestible. Summarize faithfully and let the user steer.
- Keep implementation choices, task breakdowns, sprints, screen catalogs, and
  architecture out of the canonical model unless they express a durable product
  constraint or decision.
- Preserve the user's terminology unless a clarification is necessary; define
  overloaded domain terms in a model note or decision.