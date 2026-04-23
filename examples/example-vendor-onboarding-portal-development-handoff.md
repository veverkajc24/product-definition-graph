# Vendor Onboarding Portal Example Model Development Handoff

> Derived artifact. Do not edit this document as canonical source.
> Regenerate it from the validated ProductGraph model after canonical changes.

## Source

- Model: `examples/example-vendor-onboarding-portal-model.json`
- Schema version: `2.0`
- Document ID: `example.vendor_onboarding_portal`
- Source summary: Normalized machine-readable example of a medium-complexity vendor onboarding portal mapped to the semantic product-definition schema.

## Product Brief

**Product:** Vendor Onboarding Portal

**Summary:** Help internal teams onboard third-party vendors with consistent intake, review, approval, and activation workflows.

**Problem:** Internal teams lose time and create compliance risk when vendor intake, document collection, verification, and approval are managed across disconnected tools.

**Target users:**

- Business requester
- Procurement analyst
- Compliance reviewer
- Vendor administrator

**Desired outcomes:**

- Vendor requests move through a visible, auditable onboarding workflow
- Missing documents are surfaced early and followed up consistently
- Approval decisions are traceable and activation happens only after required checks pass
- Approved vendors are synced into downstream systems without manual re-entry

**Product boundaries:**

- In scope: intake, document collection, review tasks, approval, activation, downstream vendor sync
- Out of scope: contract negotiation, purchase-order management, ongoing vendor performance management

**Model health:**

- Canonical objects: 31
- Draft or inferred objects: 3
- Unresolved decisions: 2
- Capabilities missing workflows: 0
- Workflows missing data links: 0
- Unlinked constraints: 0

## Implementation Brief

Build the product behavior described by `purpose.vendor_onboarding_portal` through the validated capability slices below.

**Capability scope:**

- Capture Vendor Intake
- Manage Compliance Review
- Activate Approved Vendor

**Implementation boundaries:**

- In scope: intake, document collection, review tasks, approval, activation, downstream vendor sync
- Out of scope: contract negotiation, purchase-order management, ongoing vendor performance management

**Review focus before implementation:**

- Resolve or explicitly accept 2 unresolved decision(s).
- Treat constraints as implementation requirements, validation rules, access rules, or operational checks.
- Treat derived projections as generated artifacts, not editable product truth.
- Re-run ProductGraph validation after any canonical model change.

## Capability Build Plan

### 1. Capture Vendor Intake (`capability.capture_vendor_intake`)

- Status: `confirmed`
- Priority: `core`
- Outcome: The organization has a complete onboarding request package ready for formal review.
- Readiness score: 83.3

**Acceptance signals:**

- A request can be created with minimal internal friction
- The vendor can submit required details without email back-and-forth

**Primary workflows:**

- Submit Vendor Request (`workflow.submit_vendor_request`): An internal requester starts onboarding and the external vendor submits the initial package.

**Actors:**

- Procurement Analyst (`actor.procurement_analyst`) (direct, workflow): Internal role responsible for intake completeness, final approval, and operational activation.
- Business Requester (`actor.requester`) (direct, workflow): Internal employee who initiates vendor onboarding for a business need.
- Vendor Administrator (`actor.vendor_admin`) (direct, workflow): External vendor representative who submits company information and required onboarding documents.
- Onboarding Scheduler (`actor.onboarding_scheduler`) (workflow): Background system participant that sends invites, creates review tasks, runs verifications, and retries downstream activation steps.

**Data context:**

- Compliance Document (`data.compliance_document`) [primary_entity]: direct dependency; written by workflow.submit_vendor_request
- Onboarding Request (`data.onboarding_request`) [primary_entity]: direct dependency; written by workflow.submit_vendor_request
- Vendor Category (`data.vendor_category`) [reference_entity]: read by workflow.submit_vendor_request
- Vendor Profile (`data.vendor_profile`) [primary_entity]: direct dependency; written by workflow.submit_vendor_request

**Constraints:**

- Required Documents By Category (`constraint.required_documents_by_category`) [critical]: A vendor onboarding request may not move to final approval until all required documents for the selected vendor category and country have been submitted and accepted. Applies to: capability.capture_vendor_intake, data.compliance_document, workflow.submit_vendor_request.
- Segregation Of Duties (`constraint.segregation_of_duties`) [high]: A user who records a compliance review outcome for a vendor onboarding request must not also record the final approval for that same request unless an explicit exception workflow is used. Applies to: actor.procurement_analyst.
- Document Retention Policy (`constraint.document_retention`) [medium]: Submitted onboarding documents and review evidence must be retained for the configured policy period and remain restricted to authorized internal roles. Applies to: data.compliance_document.

**Decisions:**

- Tax Verification Timing (`decision.tax_verification_timing`) [proposed]: Should automated tax verification run immediately after vendor submission or only after a reviewer confirms intake completeness? Touches: actor.onboarding_scheduler.
- Vendor Self-Service Edit Window (`decision.vendor_self_service_edits`) [resolved]: Can the vendor continue editing profile and document data after the initial submission? Touches: data.compliance_document, workflow.submit_vendor_request.

### 2. Manage Compliance Review (`capability.manage_compliance_review`)

- Status: `confirmed`
- Priority: `core`
- Outcome: Only complete and verified onboarding packages move forward to approval.
- Readiness score: 83.3

**Acceptance signals:**

- Reviewers can see missing items and verification status in one place
- Returned requests clearly show what must be fixed

**Primary workflows:**

- Review Vendor Compliance (`workflow.review_vendor_compliance`): Procurement and compliance reviewers verify the submitted package and either approve it for activation or return it for correction.

**Actors:**

- Compliance Reviewer (`actor.compliance_reviewer`) (direct, workflow): Internal reviewer who verifies required documents and compliance evidence.
- Onboarding Scheduler (`actor.onboarding_scheduler`) (direct, workflow): Background system participant that sends invites, creates review tasks, runs verifications, and retries downstream activation steps.
- Procurement Analyst (`actor.procurement_analyst`) (direct, workflow): Internal role responsible for intake completeness, final approval, and operational activation.

**Data context:**

- Compliance Document (`data.compliance_document`) [primary_entity]: read by workflow.review_vendor_compliance
- Onboarding Request (`data.onboarding_request`) [primary_entity]: read by workflow.review_vendor_compliance
- Review Task (`data.review_task`) [primary_entity]: direct dependency; written by workflow.review_vendor_compliance
- Vendor Profile (`data.vendor_profile`) [primary_entity]: read by workflow.review_vendor_compliance
- Vendor Status Snapshot (`data.vendor_status_snapshot`) [derived_projection]: direct dependency; written by workflow.review_vendor_compliance

**Constraints:**

- Required Documents By Category (`constraint.required_documents_by_category`) [critical]: A vendor onboarding request may not move to final approval until all required documents for the selected vendor category and country have been submitted and accepted. Applies to: data.compliance_document.
- Segregation Of Duties (`constraint.segregation_of_duties`) [high]: A user who records a compliance review outcome for a vendor onboarding request must not also record the final approval for that same request unless an explicit exception workflow is used. Applies to: actor.procurement_analyst.
- Verified Tax ID Before Activation (`constraint.verified_tax_id_before_activation`) [high]: A vendor must have a passed or explicitly reviewed tax ID verification result before the ERP activation step can complete. Applies to: workflow.review_vendor_compliance.
- Document Retention Policy (`constraint.document_retention`) [medium]: Submitted onboarding documents and review evidence must be retained for the configured policy period and remain restricted to authorized internal roles. Applies to: data.compliance_document, data.review_task.

**Decisions:**

- Tax Verification Timing (`decision.tax_verification_timing`) [proposed]: Should automated tax verification run immediately after vendor submission or only after a reviewer confirms intake completeness? Touches: actor.onboarding_scheduler, integration.tax_id_verification, workflow.review_vendor_compliance.
- Vendor Self-Service Edit Window (`decision.vendor_self_service_edits`) [resolved]: Can the vendor continue editing profile and document data after the initial submission? Touches: data.compliance_document, workflow.review_vendor_compliance.

### 3. Activate Approved Vendor (`capability.activate_approved_vendor`)

- Status: `confirmed`
- Priority: `important`
- Outcome: Approved vendors become active without bypassing required controls.
- Readiness score: 83.3

**Acceptance signals:**

- Only approved vendors are synced to ERP
- Activation failures are visible and recoverable

**Primary workflows:**

- Activate Vendor Record (`workflow.activate_vendor_record`): Final approval is recorded and the approved vendor is activated in downstream systems.

**Actors:**

- Onboarding Scheduler (`actor.onboarding_scheduler`) (direct, workflow): Background system participant that sends invites, creates review tasks, runs verifications, and retries downstream activation steps.
- Procurement Analyst (`actor.procurement_analyst`) (direct, workflow): Internal role responsible for intake completeness, final approval, and operational activation.

**Data context:**

- Approval Record (`data.approval_record`) [junction_entity]: direct dependency; written by workflow.activate_vendor_record
- Onboarding Request (`data.onboarding_request`) [primary_entity]: read by workflow.activate_vendor_record
- Payout Profile (`data.payout_profile`) [primary_entity]: direct dependency; read by workflow.activate_vendor_record
- Vendor Profile (`data.vendor_profile`) [primary_entity]: read by workflow.activate_vendor_record
- Vendor Status Snapshot (`data.vendor_status_snapshot`) [derived_projection]: direct dependency; written by workflow.activate_vendor_record

**Constraints:**

- Segregation Of Duties (`constraint.segregation_of_duties`) [high]: A user who records a compliance review outcome for a vendor onboarding request must not also record the final approval for that same request unless an explicit exception workflow is used. Applies to: actor.procurement_analyst, workflow.activate_vendor_record.
- Verified Tax ID Before Activation (`constraint.verified_tax_id_before_activation`) [high]: A vendor must have a passed or explicitly reviewed tax ID verification result before the ERP activation step can complete. Applies to: workflow.activate_vendor_record.

**Decisions:**

- Payout Profile Timing (`decision.payout_profile_timing`) [open_question]: Should payout profile details be collected before approval or after the vendor is already approved? Touches: capability.activate_approved_vendor, data.payout_profile, workflow.activate_vendor_record.
- Tax Verification Timing (`decision.tax_verification_timing`) [proposed]: Should automated tax verification run immediately after vendor submission or only after a reviewer confirms intake completeness? Touches: actor.onboarding_scheduler.

## Workflow Summary

### Submit Vendor Request (`workflow.submit_vendor_request`)

- Status: `confirmed`
- Trigger: A requester needs to onboard a new vendor for a business unit.
- Result: A vendor onboarding request is created and either enters review or is returned for missing intake information.

**Steps:**

- `step.create_request` [action]: Create a new onboarding request with vendor name, business justification, and category -> Create the onboarding request and determine the required intake checklist
- `step.send_vendor_invite` [system]: Send a secure invite to the vendor administrator -> Deliver an onboarding link and track invite status
- `step.complete_vendor_profile` [action]: Submit vendor profile details and upload the required documents -> Save the vendor package and mark checklist items as submitted
- `step.check_completeness` [decision]: Review whether the intake package is complete enough to enter formal review -> Either move the request into review or flag the missing items

**Transitions:**

- `step.create_request` -> `step.send_vendor_invite` (success)
- `step.send_vendor_invite` -> `step.complete_vendor_profile` (success)
- `step.complete_vendor_profile` -> `step.check_completeness` (success)
- `step.check_completeness` -> `step.complete_vendor_profile` (branch) when the analyst returns the package for missing or incorrect intake information

**Exceptions:**

- The invite expires before the vendor responds
- The vendor uploads incomplete or unreadable documents

### Review Vendor Compliance (`workflow.review_vendor_compliance`)

- Status: `confirmed`
- Trigger: A submitted onboarding request moves into formal review.
- Result: The request either clears review or is returned for correction with explicit follow-up items.

**Steps:**

- `step.assign_review` [system]: Create review tasks for procurement and compliance roles -> Assign the request to the right reviewers and start due-date tracking
- `step.verify_documents` [action]: Review submitted documents and verification results -> Record pass, fail, or needs-information outcomes for each required check
- `step_verify_tax_id` [system]: Run tax ID verification against the configured provider -> Save the verification result against the vendor package
- `step.review_outcome` [decision]: Decide whether the package is ready for approval or must be returned -> Advance the request to approval or reopen vendor submission tasks with notes

**Transitions:**

- `step.assign_review` -> `step.verify_documents` (success)
- `step.verify_documents` -> `step_verify_tax_id` (success)
- `step_verify_tax_id` -> `step.review_outcome` (success)
- `step.review_outcome` -> `step.verify_documents` (loop) when the request is returned after the vendor resubmits corrected information
- `step_verify_tax_id` -> `step.assign_review` (loop) when verification must be retried after a transient provider failure

**Exceptions:**

- External verification service is unavailable
- A required document is expired or invalid
- The reviewer finds a mismatch between vendor profile data and submitted documents

### Activate Vendor Record (`workflow.activate_vendor_record`)

- Status: `confirmed`
- Trigger: A reviewed onboarding request is ready for final approval.
- Result: Approved vendors are activated and downstream systems reflect the final vendor record.

**Steps:**

- `step.record_approval` [action]: Record the approval decision for the onboarding request -> Mark the request approved and freeze the review package for activation
- `step.prepare_activation` [system]: Build the downstream vendor activation payload -> Assemble the ERP-ready vendor record and validate required activation fields
- `step.sync_erp` [system]: Sync the approved vendor to ERP -> Create or update the vendor record and save the downstream identifier
- `step.confirm_activation` [decision]: Review activation status and close the onboarding request -> Show the ERP sync result and final onboarding status

**Transitions:**

- `step.record_approval` -> `step.prepare_activation` (success)
- `step.prepare_activation` -> `step.sync_erp` (success)
- `step.sync_erp` -> `step.confirm_activation` (success)
- `step.sync_erp` -> `step.prepare_activation` (loop) when the activation payload must be corrected after a downstream validation failure

**Exceptions:**

- ERP sync fails after approval
- Required payout details are still missing for the chosen activation flow

## Data Model Summary

### Primary Entities

- Compliance Document (`data.compliance_document`): Uploaded document or evidence item submitted as part of onboarding. Sensitivity: `high`.
  Key fields: compliance_document_id, onboarding_request_id, document_type, review_status, stored_file_id.
- Onboarding Request (`data.onboarding_request`): The root record tracking a vendor's onboarding lifecycle for a specific request. Sensitivity: `not specified`.
  Key fields: onboarding_request_id, requester_id, vendor_category_id, status.
- Payout Profile (`data.payout_profile`): Banking or remittance details used when the vendor is activated for payment. Sensitivity: `regulated`.
  Key fields: payout_profile_id, onboarding_request_id, payout_method, verification_status.
- Review Task (`data.review_task`): Assigned unit of review work for procurement or compliance. Sensitivity: `not specified`.
  Key fields: review_task_id, onboarding_request_id, reviewer_role, status.
- Vendor Profile (`data.vendor_profile`): Submitted vendor identity and operational details for onboarding. Sensitivity: `high`.
  Key fields: vendor_profile_id, onboarding_request_id, legal_name, country_code, tax_identifier.

### Junction Entities

- Approval Record (`data.approval_record`): Stored approval outcome for a vendor onboarding request. Sensitivity: `not specified`.
  Key fields: onboarding_request_id, approver_actor_id, decision, decided_at.

### Derived Projections

- Vendor Status Snapshot (`data.vendor_status_snapshot`): Derived status view showing onboarding readiness and bottlenecks. Sensitivity: `not specified`.
  Derived from: data.onboarding_request, data.review_task, data.approval_record, data.compliance_document.
  Key fields: onboarding_request_id, overall_status, outstanding_requirement_count, ready_for_approval.

### Reference Entities

- Vendor Category (`data.vendor_category`): Reference record used to determine intake requirements and activation rules. Sensitivity: `not specified`.
  Key fields: vendor_category_id, name, risk_tier.

## Integration Summary

### Document Storage (`integration.document_storage`)

- Status: `confirmed`
- Type: `document_storage`
- Dependency level: `critical`
- Purpose: Persist uploaded documents securely and provide retrievable file references during review.
- Failure impact: If storage is unavailable, vendors cannot submit required evidence and reviewers cannot inspect existing files.
- Fallback mode: Upload attempts are blocked until storage access is restored.

### ERP Vendor Sync (`integration.erp_vendor_sync`)

- Status: `confirmed`
- Type: `erp`
- Dependency level: `critical`
- Purpose: Push approved vendor data into the organization's operational vendor master.
- Failure impact: Vendors remain approved but not operationally active if the downstream sync fails.
- Fallback mode: Activation remains pending and can be retried after corrections or outage recovery.

### Email Service (`integration.email_service`)

- Status: `confirmed`
- Type: `messaging`
- Dependency level: `critical`
- Purpose: Deliver onboarding invitations, return-for-correction notices, and internal review notifications.
- Failure impact: If email delivery fails, onboarding stalls because vendors and reviewers may not receive required actions.
- Fallback mode: Internal teams can resend invites manually while delivery issues are investigated.

### Tax ID Verification Service (`integration.tax_id_verification`)

- Status: `confirmed`
- Type: `verification`
- Dependency level: `important`
- Purpose: Validate vendor tax identifiers against the configured provider and record the result.
- Failure impact: Review may be delayed or routed to manual fallback if automated verification is unavailable.
- Fallback mode: Reviewers can record a manual verification override with supporting notes.

## Constraints And Open Decisions

### Constraints

- Required Documents By Category (`constraint.required_documents_by_category`) [critical, workflow]: A vendor onboarding request may not move to final approval until all required documents for the selected vendor category and country have been submitted and accepted.
- Segregation Of Duties (`constraint.segregation_of_duties`) [high, access]: A user who records a compliance review outcome for a vendor onboarding request must not also record the final approval for that same request unless an explicit exception workflow is used.
- Verified Tax ID Before Activation (`constraint.verified_tax_id_before_activation`) [high, integration]: A vendor must have a passed or explicitly reviewed tax ID verification result before the ERP activation step can complete.
- Document Retention Policy (`constraint.document_retention`) [medium, data]: Submitted onboarding documents and review evidence must be retained for the configured policy period and remain restricted to authorized internal roles.

### Open Or Unresolved Decisions

- Payout Profile Timing (`decision.payout_profile_timing`) [open_question, confidence: low]: Should payout profile details be collected before approval or after the vendor is already approved?
- Tax Verification Timing (`decision.tax_verification_timing`) [proposed, confidence: medium]: Should automated tax verification run immediately after vendor submission or only after a reviewer confirms intake completeness?

### Resolved Decisions

- Vendor Self-Service Edit Window (`decision.vendor_self_service_edits`): Allow vendor edits only while the request is in a returned-for-correction state.

## AI Coding-Agent Handoff Packet

Use this packet as derived implementation context. The canonical model remains the source of truth.

### Instructions

- Build from capability slices, not from object-type sections alone.
- Do not mutate the canonical model unless explicitly asked.
- Treat constraints as implementation requirements or acceptance checks.
- Treat unresolved decisions as blockers or explicit assumptions before coding dependent behavior.
- Preserve derived projections as generated artifacts.
- Re-run ProductGraph validation after any canonical model change.

### Suggested Build Order

1. Capture Vendor Intake (`capability.capture_vendor_intake`). Blocking decisions: decision.tax_verification_timing.
2. Manage Compliance Review (`capability.manage_compliance_review`). Blocking decisions: decision.tax_verification_timing.
3. Activate Approved Vendor (`capability.activate_approved_vendor`). Blocking decisions: decision.payout_profile_timing, decision.tax_verification_timing.

### Decisions To Resolve Before Committing Dependent Behavior

- `decision.tax_verification_timing`: Should automated tax verification run immediately after vendor submission or only after a reviewer confirms intake completeness?
- `decision.payout_profile_timing`: Should payout profile details be collected before approval or after the vendor is already approved?
