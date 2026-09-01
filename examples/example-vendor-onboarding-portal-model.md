# Vendor Onboarding Portal Example Model

This document maps a vendor onboarding portal to the semantic
product-definition schema in `core/schema/framework-schema.md`. It is intentionally
more policy-heavy and cross-functional than the golf example, while still
remaining a medium-complexity structured application.

The product is an internal operations app used to intake third-party vendors,
collect required documents, route review work, and activate approved vendors in
downstream systems.

## Overview

### Product shape

The app supports internal requesters, procurement analysts, compliance
reviewers, and an external vendor administrator. The center of gravity is
controlled onboarding and approval, not contract authoring or full supplier
relationship management.

### What this model covers

- New vendor intake requests
- External document collection
- Compliance review with verification and return-for-correction loops
- Approval and downstream ERP activation
- Derived readiness and status views for review queues

### Why this is a useful schema example

- It combines human roles, external parties, and system automation
- It includes policy-heavy constraints and segregation-of-duties rules
- It uses both primary records and derived projections
- It needs branching workflows with review loops and integration failure paths

## Canonical Objects by Type

### Purpose

```yaml
id: purpose.vendor_onboarding_portal
type: Purpose
name: Vendor Onboarding Portal
summary: Help internal teams onboard third-party vendors with consistent intake, review, approval, and activation workflows.
status: confirmed
tags:
  - vendor-management
  - onboarding
  - compliance
notes:
  - The product focuses on operational onboarding, not negotiated contract lifecycle.
  - The main pain point is fragmented document collection and approval tracking across email and spreadsheets.
lifecycle_scope: evergreen
owners:
  - product
problem_statement: Internal teams lose time and create compliance risk when vendor intake, document collection, verification, and approval are managed across disconnected tools.
target_users:
  - Business requester
  - Procurement analyst
  - Compliance reviewer
  - Vendor administrator
desired_outcomes:
  - Vendor requests move through a visible, auditable onboarding workflow
  - Missing documents are surfaced early and followed up consistently
  - Approval decisions are traceable and activation happens only after required checks pass
  - Approved vendors are synced into downstream systems without manual re-entry
product_boundaries:
  - In scope: intake, document collection, review tasks, approval, activation, downstream vendor sync
  - Out of scope: contract negotiation, purchase-order management, ongoing vendor performance management
success_measures:
  - Faster cycle time from request to active vendor
  - Fewer onboarding requests returned for missing core information
  - Lower manual re-entry into ERP systems
domain_context: Internal operations workflow for medium-sized organizations onboarding domestic and international third-party vendors.
```

### Capability

```yaml
id: capability.capture_vendor_intake
type: Capability
name: Capture Vendor Intake
summary: Let internal requesters and vendor contacts submit the information needed to start onboarding.
status: confirmed
tags:
  - intake
  - request
lifecycle_scope: onboarding
owners:
  - product
description: An internal requester starts a vendor onboarding request, then the vendor administrator completes profile and document submission tasks through a secure invite flow.
primary_actors:
  - actor.requester
  - actor.vendor_admin
  - actor.procurement_analyst
outcome: The organization has a complete onboarding request package ready for formal review.
priority: core
trigger_conditions:
  - A business unit needs a new vendor
  - Procurement has not already approved the vendor
acceptance_signals:
  - A request can be created with minimal internal friction
  - The vendor can submit required details without email back-and-forth
```

```yaml
id: capability.manage_compliance_review
type: Capability
name: Manage Compliance Review
summary: Route vendor onboarding requests through document and verification review with clear return paths.
status: confirmed
tags:
  - review
  - verification
  - compliance
lifecycle_scope: onboarding
owners:
  - operations
description: Procurement and compliance roles review submitted vendor information, verify required data, and either approve the package or return it for correction.
primary_actors:
  - actor.procurement_analyst
  - actor.compliance_reviewer
  - actor.onboarding_scheduler
outcome: Only complete and verified onboarding packages move forward to approval.
priority: core
trigger_conditions:
  - The vendor has submitted the requested profile and documents
  - Review work has been assigned
acceptance_signals:
  - Reviewers can see missing items and verification status in one place
  - Returned requests clearly show what must be fixed
```

```yaml
id: capability.activate_approved_vendor
type: Capability
name: Activate Approved Vendor
summary: Record the final approval and create the operational vendor record in downstream systems.
status: confirmed
tags:
  - approval
  - activation
  - erp
lifecycle_scope: onboarding
owners:
  - procurement
description: Once all required checks are complete, the onboarding request is approved, the vendor is activated, and a downstream ERP vendor record is created or updated.
primary_actors:
  - actor.procurement_analyst
  - actor.onboarding_scheduler
outcome: Approved vendors become active without bypassing required controls.
priority: important
trigger_conditions:
  - Review tasks are complete
  - Required approval conditions are satisfied
acceptance_signals:
  - Only approved vendors are synced to ERP
  - Activation failures are visible and recoverable
```

### Workflow

```yaml
id: workflow.submit_vendor_request
type: Workflow
name: Submit Vendor Request
summary: An internal requester starts onboarding and the external vendor submits the initial package.
status: confirmed
tags:
  - intake
  - external-collaboration
lifecycle_scope: onboarding
owners:
  - operations
trigger: A requester needs to onboard a new vendor for a business unit.
preconditions:
  - The vendor is not already active in the organization
  - The requester has permission to create onboarding requests
steps:
  - id: step.create_request
    order: 1
    actor_id: actor.requester
    action: Create a new onboarding request with vendor name, business justification, and category
    system_response: Create the onboarding request and determine the required intake checklist
    step_kind: action
    entry_conditions:
      - The requester is authenticated
  - id: step.send_vendor_invite
    order: 2
    actor_id: actor.onboarding_scheduler
    action: Send a secure invite to the vendor administrator
    system_response: Deliver an onboarding link and track invite status
    step_kind: system
    entry_conditions:
      - The onboarding request has a valid vendor contact
  - id: step.complete_vendor_profile
    order: 3
    actor_id: actor.vendor_admin
    action: Submit vendor profile details and upload the required documents
    system_response: Save the vendor package and mark checklist items as submitted
    step_kind: action
    entry_conditions:
      - The invite link is valid
  - id: step.check_completeness
    order: 4
    actor_id: actor.procurement_analyst
    action: Review whether the intake package is complete enough to enter formal review
    system_response: Either move the request into review or flag the missing items
    step_kind: decision
    entry_conditions:
      - The vendor has submitted at least one response
result: A vendor onboarding request is created and either enters review or is returned for missing intake information.
postconditions:
  - The onboarding request exists
  - Vendor-submitted profile data and documents are stored
exceptions:
  - The invite expires before the vendor responds
  - The vendor uploads incomplete or unreadable documents
transitions:
  - from_step_id: step.create_request
    to_step_id: step.send_vendor_invite
    transition_kind: success
  - from_step_id: step.send_vendor_invite
    to_step_id: step.complete_vendor_profile
    transition_kind: success
  - from_step_id: step.complete_vendor_profile
    to_step_id: step.check_completeness
    transition_kind: success
  - from_step_id: step.check_completeness
    to_step_id: step.complete_vendor_profile
    condition: the analyst returns the package for missing or incorrect intake information
    transition_kind: branch
```

```yaml
id: workflow.review_vendor_compliance
type: Workflow
name: Review Vendor Compliance
summary: Procurement and compliance reviewers verify the submitted package and either approve it for activation or return it for correction.
status: confirmed
tags:
  - review
  - verification
  - compliance
lifecycle_scope: onboarding
owners:
  - operations
trigger: A submitted onboarding request moves into formal review.
preconditions:
  - The vendor profile and required intake documents have been submitted
  - Review roles have access to the request
steps:
  - id: step.assign_review
    order: 1
    actor_id: actor.onboarding_scheduler
    action: Create review tasks for procurement and compliance roles
    system_response: Assign the request to the right reviewers and start due-date tracking
    step_kind: system
    entry_conditions:
      - The request is ready for review
  - id: step.verify_documents
    order: 2
    actor_id: actor.compliance_reviewer
    action: Review submitted documents and verification results
    system_response: Record pass, fail, or needs-information outcomes for each required check
    step_kind: action
    entry_conditions:
      - The reviewer has an active task
  - id: step_verify_tax_id
    order: 3
    actor_id: actor.onboarding_scheduler
    action: Run tax ID verification against the configured provider
    system_response: Save the verification result against the vendor package
    step_kind: system
    entry_conditions:
      - The vendor has submitted the required tax identifier
  - id: step.review_outcome
    order: 4
    actor_id: actor.procurement_analyst
    action: Decide whether the package is ready for approval or must be returned
    system_response: Advance the request to approval or reopen vendor submission tasks with notes
    step_kind: decision
    entry_conditions:
      - Required review evidence is available
result: The request either clears review or is returned for correction with explicit follow-up items.
postconditions:
  - Review tasks are recorded
  - Verification outcomes are attached to the request
exceptions:
  - External verification service is unavailable
  - A required document is expired or invalid
  - The reviewer finds a mismatch between vendor profile data and submitted documents
transitions:
  - from_step_id: step.assign_review
    to_step_id: step.verify_documents
    transition_kind: success
  - from_step_id: step.verify_documents
    to_step_id: step_verify_tax_id
    transition_kind: success
  - from_step_id: step_verify_tax_id
    to_step_id: step.review_outcome
    transition_kind: success
  - from_step_id: step.review_outcome
    to_step_id: step.verify_documents
    condition: the request is returned after the vendor resubmits corrected information
    transition_kind: loop
  - from_step_id: step_verify_tax_id
    to_step_id: step.assign_review
    condition: verification must be retried after a transient provider failure
    transition_kind: loop
```

```yaml
id: workflow.activate_vendor_record
type: Workflow
name: Activate Vendor Record
summary: Final approval is recorded and the approved vendor is activated in downstream systems.
status: confirmed
tags:
  - activation
  - approval
  - erp
lifecycle_scope: onboarding
owners:
  - procurement
trigger: A reviewed onboarding request is ready for final approval.
preconditions:
  - Required review tasks are complete
  - Approval conditions are satisfied
steps:
  - id: step.record_approval
    order: 1
    actor_id: actor.procurement_analyst
    action: Record the approval decision for the onboarding request
    system_response: Mark the request approved and freeze the review package for activation
    step_kind: action
    entry_conditions:
      - The analyst is allowed to approve this request
  - id: step.prepare_activation
    order: 2
    actor_id: actor.onboarding_scheduler
    action: Build the downstream vendor activation payload
    system_response: Assemble the ERP-ready vendor record and validate required activation fields
    step_kind: system
    entry_conditions:
      - The request is approved
  - id: step.sync_erp
    order: 3
    actor_id: actor.onboarding_scheduler
    action: Sync the approved vendor to ERP
    system_response: Create or update the vendor record and save the downstream identifier
    step_kind: system
    entry_conditions:
      - Activation payload validation passed
  - id: step.confirm_activation
    order: 4
    actor_id: actor.procurement_analyst
    action: Review activation status and close the onboarding request
    system_response: Show the ERP sync result and final onboarding status
    step_kind: decision
    entry_conditions:
      - The sync attempt has completed
result: Approved vendors are activated and downstream systems reflect the final vendor record.
postconditions:
  - Approval is stored
  - ERP activation status is visible in the onboarding request
exceptions:
  - ERP sync fails after approval
  - Required payout details are still missing for the chosen activation flow
transitions:
  - from_step_id: step.record_approval
    to_step_id: step.prepare_activation
    transition_kind: success
  - from_step_id: step.prepare_activation
    to_step_id: step.sync_erp
    transition_kind: success
  - from_step_id: step.sync_erp
    to_step_id: step.confirm_activation
    transition_kind: success
  - from_step_id: step.sync_erp
    to_step_id: step.prepare_activation
    condition: the activation payload must be corrected after a downstream validation failure
    transition_kind: loop
```

### Actor

```yaml
id: actor.requester
type: Actor
name: Business Requester
summary: Internal employee who initiates vendor onboarding for a business need.
status: confirmed
tags:
  - internal
  - requester
lifecycle_scope: evergreen
owners:
  - operations
actor_kind: human_role
goals:
  - Start onboarding quickly
  - Track vendor progress without chasing status updates
  - Ensure the right vendor becomes available for purchasing
permissions_summary:
  - Create onboarding requests
  - View the status of requests they initiated
constraints:
  - Cannot approve vendors or override compliance review outcomes
pain_points:
  - Vendor onboarding status is often opaque once submitted
  - Missing documents are usually discovered late in the process
```

```yaml
id: actor.vendor_admin
type: Actor
name: Vendor Administrator
summary: External vendor representative who submits company information and required onboarding documents.
status: confirmed
tags:
  - external
  - vendor
lifecycle_scope: onboarding
owners:
  - operations
actor_kind: external_party
goals:
  - Submit required details once with minimal back-and-forth
  - Understand what is still missing
  - Complete onboarding without relying on email threads
permissions_summary:
  - Access their own invite-based onboarding request
  - Upload and replace requested documents
constraints:
  - Can only access the onboarding package they were invited to complete
pain_points:
  - Requirements often change across departments
  - Rejected submissions do not always explain what needs correction
```

```yaml
id: actor.procurement_analyst
type: Actor
name: Procurement Analyst
summary: Internal role responsible for intake completeness, final approval, and operational activation.
status: confirmed
tags:
  - procurement
  - reviewer
lifecycle_scope: evergreen
owners:
  - procurement
actor_kind: human_role
goals:
  - Move complete requests forward quickly
  - Enforce onboarding policy consistently
  - Avoid manual downstream vendor setup where possible
permissions_summary:
  - Review onboarding requests
  - Return requests for correction
  - Record final approval
constraints:
  - Must respect segregation-of-duties rules for approval
pain_points:
  - Intake packages are often incomplete or inconsistent
  - Downstream activation data is frequently re-entered manually
```

```yaml
id: actor.compliance_reviewer
type: Actor
name: Compliance Reviewer
summary: Internal reviewer who verifies required documents and compliance evidence.
status: confirmed
tags:
  - compliance
  - reviewer
lifecycle_scope: evergreen
owners:
  - compliance
actor_kind: human_role
goals:
  - Verify that required documents are present and valid
  - Return requests with precise correction guidance
  - Keep an auditable review trail
permissions_summary:
  - Review submitted documents
  - Record verification outcomes
  - Return requests for missing or invalid evidence
constraints:
  - Cannot activate vendors directly in ERP
pain_points:
  - Evidence arrives in multiple formats and completeness is hard to judge quickly
  - Returned requests often come back without clear changes
```

```yaml
id: actor.onboarding_scheduler
type: Actor
name: Onboarding Scheduler
summary: Background system participant that sends invites, creates review tasks, runs verifications, and retries downstream activation steps.
status: inferred
tags:
  - automation
  - system-role
lifecycle_scope: evergreen
owners:
  - engineering
actor_kind: system_role
goals:
  - Keep onboarding moving without manual follow-up
  - Record automation outcomes and retries
  - Execute verification and activation jobs consistently
permissions_summary:
  - Send onboarding notifications
  - Create review tasks
  - Run external verification and sync jobs
automation_notes:
  - Runs on status changes, due dates, and retry windows
  - Must respect provider failures and retry policies
```

### DataModel

```yaml
id: data.onboarding_request
type: DataModel
name: Onboarding Request
summary: The root record tracking a vendor's onboarding lifecycle for a specific request.
status: confirmed
tags:
  - primary
  - request
lifecycle_scope: onboarding
owners:
  - operations
entity_name: OnboardingRequest
description: Represents the internal request to onboard a vendor and tracks the current onboarding state.
model_kind: primary_entity
key_fields:
  - name: onboarding_request_id
    type: uuid
    required: true
    description: Unique onboarding request identifier
  - name: requester_id
    type: uuid
    required: true
    description: Internal requester identifier
  - name: vendor_category_id
    type: uuid
    required: true
    description: Requested vendor category
  - name: status
    type: enum
    required: true
    description: Draft, invited, submitted, in_review, returned, approved, active, or rejected
relationships:
  - OnboardingRequest belongs to one requester
  - OnboardingRequest owns the vendor profile and review state for this onboarding cycle
  - OnboardingRequest is the anchor record for approval and activation
```

```yaml
id: data.vendor_profile
type: DataModel
name: Vendor Profile
summary: Submitted vendor identity and operational details for onboarding.
status: confirmed
tags:
  - primary
  - vendor
lifecycle_scope: onboarding
owners:
  - operations
entity_name: VendorProfile
description: Stores the vendor's legal, contact, and classification details required for review and activation.
model_kind: primary_entity
key_fields:
  - name: vendor_profile_id
    type: uuid
    required: true
    description: Unique vendor profile identifier
  - name: onboarding_request_id
    type: uuid
    required: true
    description: Parent onboarding request
  - name: legal_name
    type: string
    required: true
    description: Vendor legal business name
  - name: country_code
    type: string
    required: true
    description: Vendor country for policy checks
  - name: tax_identifier
    type: string
    required: true
    description: Submitted tax or registration identifier
sensitivity: high
relationships:
  - VendorProfile belongs to OnboardingRequest
  - VendorProfile determines which compliance documents are required
```

```yaml
id: data.vendor_category
type: DataModel
name: Vendor Category
summary: Reference record used to determine intake requirements and activation rules.
status: confirmed
tags:
  - reference
  - classification
lifecycle_scope: evergreen
owners:
  - operations
entity_name: VendorCategory
description: Stable category configuration used to drive onboarding requirements by vendor type.
model_kind: reference_entity
key_fields:
  - name: vendor_category_id
    type: uuid
    required: true
    description: Unique category identifier
  - name: name
    type: string
    required: true
    description: Category label such as contractor, software provider, or logistics partner
  - name: risk_tier
    type: enum
    required: true
    description: Low, medium, or high onboarding risk tier
relationships:
  - VendorCategory is referenced by OnboardingRequest
  - VendorCategory drives required document policy
```

```yaml
id: data.compliance_document
type: DataModel
name: Compliance Document
summary: Uploaded document or evidence item submitted as part of onboarding.
status: confirmed
tags:
  - primary
  - document
lifecycle_scope: onboarding
owners:
  - compliance
entity_name: ComplianceDocument
description: Stores a required or optional evidence item and its review status for a vendor onboarding request.
model_kind: primary_entity
key_fields:
  - name: compliance_document_id
    type: uuid
    required: true
    description: Unique document identifier
  - name: onboarding_request_id
    type: uuid
    required: true
    description: Parent onboarding request
  - name: document_type
    type: enum
    required: true
    description: Required evidence type such as tax form, insurance certificate, or bank letter
  - name: review_status
    type: enum
    required: true
    description: Pending, accepted, rejected, or superseded
  - name: stored_file_id
    type: string
    required: true
    description: Reference to the stored file object
sensitivity: high
relationships:
  - ComplianceDocument belongs to OnboardingRequest
  - ComplianceDocument is reviewed through ReviewTask outcomes
  - ComplianceDocument may be replaced after a returned review
```

```yaml
id: data.review_task
type: DataModel
name: Review Task
summary: Assigned unit of review work for procurement or compliance.
status: confirmed
tags:
  - primary
  - task
lifecycle_scope: onboarding
owners:
  - operations
entity_name: ReviewTask
description: Tracks assignment, status, and outcome for a review action within vendor onboarding.
model_kind: primary_entity
key_fields:
  - name: review_task_id
    type: uuid
    required: true
    description: Unique review task identifier
  - name: onboarding_request_id
    type: uuid
    required: true
    description: Parent onboarding request
  - name: reviewer_role
    type: enum
    required: true
    description: Procurement or compliance reviewer role
  - name: status
    type: enum
    required: true
    description: Open, completed, blocked, or canceled
relationships:
  - ReviewTask belongs to OnboardingRequest
  - ReviewTask records who reviewed what and when
```

```yaml
id: data.approval_record
type: DataModel
name: Approval Record
summary: Stored approval outcome for a vendor onboarding request.
status: confirmed
tags:
  - junction
  - approval
lifecycle_scope: onboarding
owners:
  - procurement
entity_name: ApprovalRecord
description: Links an onboarding request to the approving role and the final approval outcome.
model_kind: junction_entity
key_fields:
  - name: onboarding_request_id
    type: uuid
    required: true
    description: Parent onboarding request
  - name: approver_actor_id
    type: string
    required: true
    description: Approving actor identifier
  - name: decision
    type: enum
    required: true
    description: Approved, rejected, or canceled
  - name: decided_at
    type: datetime
    required: true
    description: Timestamp of the final approval action
relationships:
  - ApprovalRecord belongs to OnboardingRequest
  - ApprovalRecord drives activation eligibility
```

```yaml
id: data.payout_profile
type: DataModel
name: Payout Profile
summary: Banking or remittance details used when the vendor is activated for payment.
status: draft
tags:
  - primary
  - payout
lifecycle_scope: onboarding
owners:
  - finance-operations
entity_name: PayoutProfile
description: Stores payout-related details that may be collected during or after onboarding depending on the approved flow.
model_kind: primary_entity
key_fields:
  - name: payout_profile_id
    type: uuid
    required: true
    description: Unique payout profile identifier
  - name: onboarding_request_id
    type: uuid
    required: true
    description: Parent onboarding request
  - name: payout_method
    type: enum
    required: true
    description: ACH, wire, check, or other supported payout method
  - name: verification_status
    type: enum
    required: true
    description: Missing, pending, verified, or rejected
sensitivity: regulated
relationships:
  - PayoutProfile belongs to OnboardingRequest
  - PayoutProfile may be required before activation depending on the onboarding policy
```

```yaml
id: data.vendor_status_snapshot
type: DataModel
name: Vendor Status Snapshot
summary: Derived status view showing onboarding readiness and bottlenecks.
status: inferred
tags:
  - derived
  - dashboard
lifecycle_scope: onboarding
owners:
  - engineering
entity_name: VendorStatusSnapshot
description: Derived read model used to show current onboarding status, outstanding tasks, and readiness for approval.
model_kind: derived_projection
derived_from:
  - data.onboarding_request
  - data.review_task
  - data.approval_record
  - data.compliance_document
key_fields:
  - name: onboarding_request_id
    type: uuid
    required: true
    description: Parent onboarding request
  - name: overall_status
    type: enum
    required: true
    description: Rolled-up status used in dashboards and queues
  - name: outstanding_requirement_count
    type: integer
    required: true
    description: Number of remaining required items
  - name: ready_for_approval
    type: boolean
    required: true
    description: Whether the package currently meets approval conditions
relationships:
  - VendorStatusSnapshot is derived from request, review, approval, and document state
  - VendorStatusSnapshot powers work queues and summary dashboards
```

### Integration

```yaml
id: integration.email_service
type: Integration
name: Email Service
summary: Sends secure vendor invites, reminders, and onboarding status notifications.
status: confirmed
tags:
  - messaging
  - notifications
lifecycle_scope: evergreen
owners:
  - engineering
integration_type: messaging
purpose: Deliver onboarding invitations, return-for-correction notices, and internal review notifications.
dependency_level: critical
data_exchanged:
  - Vendor contact email
  - Secure invite links
  - Request status notifications
failure_impact: If email delivery fails, onboarding stalls because vendors and reviewers may not receive required actions.
fallback_mode: Internal teams can resend invites manually while delivery issues are investigated.
```

```yaml
id: integration.document_storage
type: Integration
name: Document Storage
summary: Stores submitted onboarding documents and generated evidence references.
status: confirmed
tags:
  - storage
  - documents
lifecycle_scope: evergreen
owners:
  - engineering
integration_type: document_storage
purpose: Persist uploaded documents securely and provide retrievable file references during review.
dependency_level: critical
data_exchanged:
  - Uploaded files
  - File metadata
  - Secure retrieval references
failure_impact: If storage is unavailable, vendors cannot submit required evidence and reviewers cannot inspect existing files.
fallback_mode: Upload attempts are blocked until storage access is restored.
```

```yaml
id: integration.tax_id_verification
type: Integration
name: Tax ID Verification Service
summary: Verifies submitted tax identifiers before approval or activation.
status: confirmed
tags:
  - verification
  - external-check
lifecycle_scope: evergreen
owners:
  - engineering
integration_type: verification
purpose: Validate vendor tax identifiers against the configured provider and record the result.
dependency_level: important
data_exchanged:
  - Submitted tax identifier
  - Country or business classification context
  - Verification result and provider reference
failure_impact: Review may be delayed or routed to manual fallback if automated verification is unavailable.
fallback_mode: Reviewers can record a manual verification override with supporting notes.
```

```yaml
id: integration.erp_vendor_sync
type: Integration
name: ERP Vendor Sync
summary: Creates or updates the approved vendor record in the downstream ERP system.
status: confirmed
tags:
  - erp
  - activation
lifecycle_scope: evergreen
owners:
  - engineering
integration_type: erp
purpose: Push approved vendor data into the organization's operational vendor master.
dependency_level: critical
data_exchanged:
  - Approved vendor profile
  - Tax identifier and classification
  - Activation result and ERP vendor ID
failure_impact: Vendors remain approved but not operationally active if the downstream sync fails.
fallback_mode: Activation remains pending and can be retried after corrections or outage recovery.
```

### Constraint

```yaml
id: constraint.required_documents_by_category
type: Constraint
name: Required Documents By Category
summary: Each onboarding request must satisfy the required document policy for its vendor category before approval.
status: confirmed
tags:
  - policy
  - documents
lifecycle_scope: onboarding
owners:
  - compliance
category: business_policy
enforcement_layer: workflow
statement: A vendor onboarding request may not move to final approval until all required documents for the selected vendor category and country have been submitted and accepted.
importance: critical
rationale: Different vendor types carry different documentation obligations and approval should reflect those obligations consistently.
violation_impact: Incomplete onboarding packages can bypass required checks and create audit exposure.
enforcement_mode: hard_block
```

```yaml
id: constraint.segregation_of_duties
type: Constraint
name: Segregation Of Duties
summary: The same person should not both complete compliance review and record final approval for the same onboarding request.
status: confirmed
tags:
  - security
  - approval
lifecycle_scope: onboarding
owners:
  - compliance
category: security
enforcement_layer: access
statement: A user who records a compliance review outcome for a vendor onboarding request must not also record the final approval for that same request unless an explicit exception workflow is used.
importance: high
rationale: Approval integrity is stronger when review and final activation authority are separated.
violation_impact: Self-approval weakens control evidence and raises audit concerns.
enforcement_mode: review_required
```

```yaml
id: constraint.verified_tax_id_before_activation
type: Constraint
name: Verified Tax ID Before Activation
summary: Tax verification must pass or be manually overridden before downstream activation.
status: confirmed
tags:
  - verification
  - activation
lifecycle_scope: onboarding
owners:
  - compliance
category: validation
enforcement_layer: integration
statement: A vendor must have a passed or explicitly reviewed tax ID verification result before the ERP activation step can complete.
importance: high
rationale: Downstream vendor setup should not proceed on unverified tax identity where the process requires it.
violation_impact: Invalid vendor master records can be created in downstream systems.
enforcement_mode: hard_block
```

```yaml
id: constraint.document_retention
type: Constraint
name: Document Retention Policy
summary: Submitted onboarding documents must follow retention and access rules after the request is closed.
status: confirmed
tags:
  - compliance
  - retention
lifecycle_scope: evergreen
owners:
  - legal-ops
category: compliance
enforcement_layer: data
statement: Submitted onboarding documents and review evidence must be retained for the configured policy period and remain restricted to authorized internal roles.
importance: medium
rationale: Onboarding records must remain available for audit and dispute resolution while protecting sensitive vendor information.
violation_impact: Missing or overexposed records can create audit and privacy issues.
enforcement_mode: warning
```

### Decision

```yaml
id: decision.tax_verification_timing
type: Decision
name: Tax Verification Timing
summary: Decide when automated tax verification should run in the onboarding flow.
status: confirmed
tags:
  - verification
  - workflow
lifecycle_scope: onboarding
owners:
  - product
decision_status: proposed
statement: Should automated tax verification run immediately after vendor submission or only after a reviewer confirms intake completeness?
rationale: Earlier verification can shorten cycle time, but it may consume verification volume on obviously incomplete requests.
alternatives:
  - Run immediately after vendor submission
  - Run only after procurement marks the intake package complete
confidence: medium
```

```yaml
id: decision.vendor_self_service_edits
type: Decision
name: Vendor Self-Service Edit Window
summary: Decide when the vendor can edit submitted onboarding information after initial submission.
status: confirmed
tags:
  - intake
  - ux
lifecycle_scope: onboarding
owners:
  - product
decision_status: resolved
statement: Can the vendor continue editing profile and document data after the initial submission?
rationale: Full self-service reduces analyst overhead, but uncontrolled edits during review can undermine reviewer confidence and auditability.
alternatives:
  - Allow edits at any time until approval
  - Lock the package completely after first submission
  - Allow edits only while the request is in a returned-for-correction state
resolution: Allow vendor edits only while the request is in a returned-for-correction state.
confidence: high
```

```yaml
id: decision.payout_profile_timing
type: Decision
name: Payout Profile Timing
summary: Decide whether payout details are collected during onboarding or after approval.
status: confirmed
tags:
  - payout
  - activation
lifecycle_scope: onboarding
owners:
  - product
decision_status: open_question
statement: Should payout profile details be collected before approval or after the vendor is already approved?
rationale: Earlier collection reduces downstream delay, but it introduces sensitive data earlier in the process and may be unnecessary for some vendor types.
alternatives:
  - Collect payout details during onboarding
  - Collect payout details after approval but before first payment
confidence: low
```

## Typed Relationships

| Source | Relationship | Target | Why it exists |
| --- | --- | --- | --- |
| `purpose.vendor_onboarding_portal` | `frames` | `capability.capture_vendor_intake` | Intake is part of the product's onboarding mission |
| `purpose.vendor_onboarding_portal` | `frames` | `capability.manage_compliance_review` | Review is central to controlled onboarding |
| `purpose.vendor_onboarding_portal` | `frames` | `capability.activate_approved_vendor` | Activation completes the onboarding lifecycle |
| `capability.capture_vendor_intake` | `serves` | `actor.requester` | Requesters start onboarding |
| `capability.capture_vendor_intake` | `serves` | `actor.vendor_admin` | Vendors submit their onboarding package |
| `capability.capture_vendor_intake` | `serves` | `actor.procurement_analyst` | Analysts confirm intake completeness |
| `capability.manage_compliance_review` | `serves` | `actor.procurement_analyst` | Procurement participates in review decisions |
| `capability.manage_compliance_review` | `serves` | `actor.compliance_reviewer` | Compliance verifies the evidence package |
| `capability.manage_compliance_review` | `serves` | `actor.onboarding_scheduler` | The system assigns tasks and runs automated checks |
| `capability.activate_approved_vendor` | `serves` | `actor.procurement_analyst` | Procurement records final approval |
| `capability.activate_approved_vendor` | `serves` | `actor.onboarding_scheduler` | The system performs activation steps |
| `capability.capture_vendor_intake` | `realized_by` | `workflow.submit_vendor_request` | Intake is operationalized by the submission workflow |
| `capability.manage_compliance_review` | `realized_by` | `workflow.review_vendor_compliance` | Review is operationalized by the compliance workflow |
| `capability.activate_approved_vendor` | `realized_by` | `workflow.activate_vendor_record` | Activation is operationalized by the approval and sync workflow |
| `workflow.submit_vendor_request` | `involves` | `actor.requester` | The requester creates the onboarding request |
| `workflow.submit_vendor_request` | `involves` | `actor.vendor_admin` | The vendor completes the package |
| `workflow.submit_vendor_request` | `involves` | `actor.procurement_analyst` | Procurement checks intake completeness |
| `workflow.submit_vendor_request` | `involves` | `actor.onboarding_scheduler` | The system sends the secure invite |
| `workflow.submit_vendor_request` | `reads` | `data.vendor_category` | Intake requirements depend on category |
| `workflow.submit_vendor_request` | `writes` | `data.onboarding_request` | The workflow creates and updates the root request |
| `workflow.submit_vendor_request` | `writes` | `data.vendor_profile` | Vendor profile details are captured here |
| `workflow.submit_vendor_request` | `writes` | `data.compliance_document` | Submitted documents are stored here |
| `workflow.submit_vendor_request` | `integrates_with` | `integration.email_service` | Invite and reminder delivery depends on email |
| `workflow.submit_vendor_request` | `integrates_with` | `integration.document_storage` | Uploaded documents must be stored securely |
| `workflow.review_vendor_compliance` | `involves` | `actor.procurement_analyst` | Procurement makes the review outcome decision |
| `workflow.review_vendor_compliance` | `involves` | `actor.compliance_reviewer` | Compliance performs document review |
| `workflow.review_vendor_compliance` | `involves` | `actor.onboarding_scheduler` | The system assigns tasks and runs verification |
| `workflow.review_vendor_compliance` | `reads` | `data.onboarding_request` | Review depends on current request state |
| `workflow.review_vendor_compliance` | `reads` | `data.vendor_profile` | Reviewers inspect the submitted profile |
| `workflow.review_vendor_compliance` | `reads` | `data.compliance_document` | Reviewers inspect submitted evidence |
| `workflow.review_vendor_compliance` | `writes` | `data.review_task` | Task assignments and outcomes are stored |
| `workflow.review_vendor_compliance` | `writes` | `data.vendor_status_snapshot` | The derived queue view is refreshed |
| `workflow.review_vendor_compliance` | `integrates_with` | `integration.tax_id_verification` | Review uses external tax verification |
| `workflow.activate_vendor_record` | `involves` | `actor.procurement_analyst` | Procurement records approval |
| `workflow.activate_vendor_record` | `involves` | `actor.onboarding_scheduler` | The system prepares and runs ERP sync |
| `workflow.activate_vendor_record` | `reads` | `data.onboarding_request` | Activation depends on final request state |
| `workflow.activate_vendor_record` | `reads` | `data.vendor_profile` | Activation needs approved vendor details |
| `workflow.activate_vendor_record` | `reads` | `data.payout_profile` | Activation may depend on payout details |
| `workflow.activate_vendor_record` | `writes` | `data.approval_record` | Final approval is stored here |
| `workflow.activate_vendor_record` | `writes` | `data.vendor_status_snapshot` | Activation updates the derived status view |
| `workflow.activate_vendor_record` | `integrates_with` | `integration.erp_vendor_sync` | ERP activation is the downstream sync step |
| `capability.capture_vendor_intake` | `depends_on` | `data.onboarding_request` | Intake centers on the root request record |
| `capability.capture_vendor_intake` | `depends_on` | `data.vendor_profile` | Intake captures vendor details |
| `capability.capture_vendor_intake` | `depends_on` | `data.compliance_document` | Intake collects evidence documents |
| `capability.manage_compliance_review` | `depends_on` | `data.review_task` | Review needs assigned work records |
| `capability.manage_compliance_review` | `depends_on` | `data.vendor_status_snapshot` | Reviewers need a rolled-up status view |
| `capability.activate_approved_vendor` | `depends_on` | `data.approval_record` | Activation requires stored approval |
| `capability.activate_approved_vendor` | `depends_on` | `data.payout_profile` | Activation policy may depend on payout data timing |
| `capability.activate_approved_vendor` | `depends_on` | `data.vendor_status_snapshot` | Activation status must be visible operationally |
| `capability.capture_vendor_intake` | `integrates_with` | `integration.email_service` | Intake depends on invite delivery |
| `capability.capture_vendor_intake` | `integrates_with` | `integration.document_storage` | Intake depends on secure document upload |
| `capability.manage_compliance_review` | `integrates_with` | `integration.tax_id_verification` | Review uses automated verification |
| `capability.activate_approved_vendor` | `integrates_with` | `integration.erp_vendor_sync` | Activation depends on ERP sync |
| `constraint.required_documents_by_category` | `applies_to` | `capability.capture_vendor_intake` | Intake must satisfy required-document rules |
| `constraint.required_documents_by_category` | `applies_to` | `workflow.submit_vendor_request` | Submission flow enforces completeness before review |
| `constraint.required_documents_by_category` | `applies_to` | `data.compliance_document` | Documents are the evidence the rule governs |
| `constraint.segregation_of_duties` | `applies_to` | `actor.procurement_analyst` | Approval behavior is constrained for this role |
| `constraint.segregation_of_duties` | `applies_to` | `workflow.activate_vendor_record` | Final approval must respect role separation |
| `constraint.verified_tax_id_before_activation` | `applies_to` | `workflow.review_vendor_compliance` | Verification happens in review |
| `constraint.verified_tax_id_before_activation` | `applies_to` | `workflow.activate_vendor_record` | Activation must not bypass verification |
| `constraint.document_retention` | `applies_to` | `data.compliance_document` | Stored documents must follow retention rules |
| `constraint.document_retention` | `applies_to` | `data.review_task` | Review evidence must remain auditable |
| `decision.tax_verification_timing` | `affects` | `workflow.review_vendor_compliance` | Verification timing changes review flow structure |
| `decision.tax_verification_timing` | `affects` | `actor.onboarding_scheduler` | The scheduler's automation responsibilities depend on timing |
| `decision.tax_verification_timing` | `affects` | `integration.tax_id_verification` | Integration call timing depends on this decision |
| `decision.vendor_self_service_edits` | `affects` | `workflow.submit_vendor_request` | Edit timing changes the intake loop |
| `decision.vendor_self_service_edits` | `affects` | `workflow.review_vendor_compliance` | Review packaging depends on whether vendors can edit mid-review |
| `decision.vendor_self_service_edits` | `affects` | `data.compliance_document` | Document replacement rules depend on the edit window |
| `decision.payout_profile_timing` | `affects` | `data.payout_profile` | The model enters the flow earlier or later based on timing |
| `decision.payout_profile_timing` | `affects` | `workflow.activate_vendor_record` | Activation may block on payout readiness |
| `decision.payout_profile_timing` | `affects` | `capability.activate_approved_vendor` | The activation capability boundary changes based on timing |
| `data.vendor_status_snapshot` | `derived_from` | `data.onboarding_request` | Status rolls up request state |
| `data.vendor_status_snapshot` | `derived_from` | `data.review_task` | Status rolls up review task progress |
| `data.vendor_status_snapshot` | `derived_from` | `data.approval_record` | Status includes final approval state |
| `data.vendor_status_snapshot` | `derived_from` | `data.compliance_document` | Status reflects document completeness and acceptance |

## Primary Reading View Walkthrough

The default builder-facing read should still optimize for quick comprehension:

1. Purpose
2. Core Capabilities
3. Key Workflows
4. Relevant Actors
5. Important Data Models
6. Constraints and Decisions

### Walkthrough of the compliance slice

Start with `purpose.vendor_onboarding_portal` to establish the scope boundary:
this is an operational onboarding system, not a full supplier-management suite.
Then read `capability.manage_compliance_review`, since it is where policy,
verification, and return loops become concrete.

Next read `workflow.review_vendor_compliance` to understand the actual behavior:
review tasks are assigned, evidence is checked, tax verification is run, and
the request either advances or returns to the vendor. Then read
`data.review_task`, `data.compliance_document`, and
`data.vendor_status_snapshot` to understand the durable records and derived view
behind the workflow.

After that, move to `constraint.required_documents_by_category`,
`constraint.segregation_of_duties`, and
`constraint.verified_tax_id_before_activation`. Those explain why the workflow
cannot be treated as a simple checklist. Finally, review
`decision.tax_verification_timing` to see the most important operational
unknown still shaping the review flow.

### What this reading view exposes well

- The typed graph keeps intake, review, and activation distinct while still
  showing how they connect
- Policy and control rules remain visible instead of disappearing into prose
- The derived status view is easy to distinguish from stored source-of-truth
  records

### What the reading view still hides

- UI screens and inbox designs remain derived rather than canonical
- Exception governance such as formal override approvals is still implied rather
  than first-class
- Contract and payment lifecycle beyond onboarding remain intentionally out of
  scope

## Schema Assessment

### Why this example is useful

- It stresses the schema with policy-heavy workflows instead of event
  coordination
- It shows a realistic external-party interaction without making the product
  fully marketplace-like
- It demonstrates a derived operational status model that is clearly distinct
  from stored records
- It shows that constraints and decisions materially shape workflow design

### Pressure points still visible

- Escalation and reminder policy are still modeled through workflow and
  automation notes rather than first-class recurrence objects
- Override workflows are still implicit rather than explicit schema objects
- Sensitive-data handling is visible through constraints and sensitivity flags,
  but deep retention policy remains an extension concern

Overall, this is a good medium-complexity example for the schema. It stays
within the intended application shape, while stressing review controls,
branching workflows, external collaboration, and downstream activation.
