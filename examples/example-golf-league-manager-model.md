# Golf League Manager Example Model

This document maps the golf league manager application to the schema in
`core/schema/framework-schema.md`. It uses typed objects, a controlled relationship
vocabulary, and branching workflows.

The product is still a small weekly league coordination app. The core loop is:
publish events, collect RSVPs, send reminders, lock the field, publish pairings,
record scores, and update the season leaderboard.

## Overview

### Product shape

The app supports a single league organizer, a roster of regular members, and a
few supporting system and external participants. The center of gravity is
attendance and event closeout, not tee-time commerce or club administration.

### What this model covers

- Season setup and event scheduling
- RSVP collection and attendance locking
- Reminder escalation for missing responses
- Pairings and result capture after play
- Derived season leaderboard views

### Why this is a useful schema example

- It needs both primary records and derived views.
- It has a real junction-style attendance record.
- It includes a workflow with explicit branches and transitions.
- It separates human roles, system roles, and external parties.

## Canonical Objects by Type

### Purpose

```yaml
id: purpose.golf_league_manager
type: Purpose
name: Golf League Manager
summary: Help a weekly golf league organizer coordinate attendance, pairings, scores, and standings with less manual follow-up.
status: confirmed
tags:
  - golf
  - league-operations
  - recurring-events
notes:
  - The product is optimized for small to mid-sized recreational leagues.
  - The main pain point is coordination overhead, not score calculation itself.
lifecycle_scope: evergreen
owners:
  - product
problem_statement: League organizers waste time chasing RSVPs, reminding missing players, publishing pairings, and updating standings by hand.
target_users:
  - League organizer
  - League member
  - Scorekeeper
  - Course contact
desired_outcomes:
  - Attendance is visible before each event closes
  - Reminders go out before cutoff without manual chasing
  - Pairings and tee sheets are easy to publish
  - Scores and standings stay current after each round
product_boundaries:
  - In scope: seasons, events, attendance, reminders, pairings, scores, standings
  - Out of scope: golf handicap system replacement, club billing, tee-time marketplace
success_measures:
  - Fewer manual reminder messages
  - More RSVP completion before cutoff
  - Faster event finalization after play
domain_context: Weekly recreational golf league coordination for 20 to 100 members.
```

### Capability

```yaml
id: capability.capture_attendance_responses
type: Capability
name: Capture Attendance Responses
summary: Let members respond to an event and give organizers a live attendance picture.
status: confirmed
tags:
  - attendance
  - rsvp
lifecycle_scope: event
owners:
  - product
description: Members can confirm, decline, or tentatively accept an event invite, and the organizer can see the current response state at any time.
primary_actors:
  - actor.member
  - actor.organizer
outcome: The league knows who is coming before the event lock window closes.
priority: core
trigger_conditions:
  - A future event is published
  - Attendance remains open
acceptance_signals:
  - Member responses are visible within seconds
  - The organizer can see missing responses in one roster view
```

```yaml
id: capability.coordinate_reminders
type: Capability
name: Coordinate Reminder Escalation
summary: Automatically remind members who have not responded and surface unresolved cases to the organizer.
status: confirmed
tags:
  - reminders
  - notifications
lifecycle_scope: event
owners:
  - operations
description: The system identifies missing or stale responses, sends reminders, and escalates the remaining gaps before cutoff.
primary_actors:
  - actor.scheduler
  - actor.organizer
outcome: Attendance gaps shrink before the event locks.
priority: core
trigger_conditions:
  - The reminder window opens
  - Attendance still has unresolved responses
acceptance_signals:
  - Reminder messages are delivered on schedule
  - The organizer sees a short list of unresolved members
```

```yaml
id: capability.finalize_round_results
type: Capability
name: Finalize Round Results
summary: Lock the field, publish pairings, capture scores, and update the season leaderboard.
status: confirmed
tags:
  - scoring
  - standings
lifecycle_scope: event
owners:
  - league-ops
description: Once attendance closes, the organizer can publish pairings and later record results so derived standings stay current.
primary_actors:
  - actor.organizer
  - actor.scorekeeper
outcome: Event results are captured and the leaderboard is updated consistently.
priority: important
trigger_conditions:
  - Attendance cutoff has passed
  - The round is complete
acceptance_signals:
  - Pairings are frozen after publish
  - Scores roll up into the leaderboard without manual spreadsheets
```

### Workflow

```yaml
id: workflow.manage_rsvp_window
type: Workflow
name: Manage RSVP Window
summary: A member responds to an event before cutoff, and the organizer monitors the live response state.
status: confirmed
tags:
  - attendance
  - event-flow
lifecycle_scope: event
owners:
  - operations
trigger: Organizer publishes a league event with an open RSVP window.
preconditions:
  - The event exists
  - The event is still open for responses
steps:
  - id: step.open_event
    order: 1
    actor_id: actor.member
    action: Open the event invite from the dashboard or reminder email
    system_response: Show event date, course, cutoff time, and RSVP options
    step_kind: action
    entry_conditions:
      - The member has access to the event
  - id: step.submit_response
    order: 2
    actor_id: actor.member
    action: Submit confirmed, declined, tentative, or no-response update
    system_response: Save the attendance response and update the roster counts
    step_kind: action
    entry_conditions:
      - RSVP window is still open
  - id: step.review_roster
    order: 3
    actor_id: actor.organizer
    action: Review the event roster and response gaps
    system_response: Show confirmed, tentative, declined, and missing responses in one view
    step_kind: decision
    entry_conditions:
      - The organizer is viewing the event
result: The organizer has a current attendance picture for the event.
postconditions:
  - Attendance responses are saved
  - The roster reflects the latest response state
exceptions:
  - Member tries to respond after cutoff
  - Organizer manually overrides an attendance state
transitions:
  - from_step_id: step.open_event
    to_step_id: step.submit_response
    transition_kind: success
  - from_step_id: step.submit_response
    to_step_id: step.review_roster
    transition_kind: success
  - from_step_id: step.submit_response
    to_step_id: step.open_event
    condition: member reopens the invite to change their response before cutoff
    transition_kind: loop
```

```yaml
id: workflow.escalate_missing_responses
type: Workflow
name: Escalate Missing Responses
summary: The system reminds unconfirmed members and flags remaining gaps for the organizer.
status: confirmed
tags:
  - reminders
  - automation
lifecycle_scope: event
owners:
  - operations
trigger: The scheduled reminder checkpoint is reached before event start.
preconditions:
  - The event still has open attendance
  - Messaging integrations are available
steps:
  - id: step.find_missing
    order: 1
    actor_id: actor.scheduler
    action: Find members with no response or stale tentative responses
    system_response: Build a reminder recipient list from attendance data
    step_kind: system
    entry_conditions:
      - The reminder checkpoint is active
  - id: step.send_reminder
    order: 2
    actor_id: actor.scheduler
    action: Send a reminder message by email or SMS if enabled
    system_response: Log the delivery attempt and link the reminder back to the event
    step_kind: system
    entry_conditions:
      - At least one recipient needs a reminder
  - id: step.escalate_to_organizer
    order: 3
    actor_id: actor.organizer
    action: Review unresolved responses after the reminder run
    system_response: Show the remaining non-responders and manual follow-up options
    step_kind: decision
    entry_conditions:
      - Some responses are still unresolved
result: Unconfirmed members are reminded and the organizer knows which responses still need attention.
postconditions:
  - Reminder delivery is recorded
  - Remaining unresolved responses are visible to the organizer
exceptions:
  - Email delivery fails
  - SMS is disabled for the league
  - A member has opted out of reminders
transitions:
  - from_step_id: step.find_missing
    to_step_id: step.send_reminder
    transition_kind: success
  - from_step_id: step.send_reminder
    to_step_id: step.escalate_to_organizer
    condition: unresolved responses remain after the reminder
    transition_kind: branch
  - from_step_id: step.send_reminder
    to_step_id: step.find_missing
    condition: a retry window is configured after a delivery failure
    transition_kind: loop
```

```yaml
id: workflow.finalize_event_results
type: Workflow
name: Finalize Event Results
summary: The organizer locks attendance, pairings are published, scores are entered, and the leaderboard updates.
status: confirmed
tags:
  - scoring
  - closeout
lifecycle_scope: event
owners:
  - league-ops
trigger: The round is complete and the event moves to closeout.
preconditions:
  - The event has ended
  - Attendance is locked
steps:
  - id: step.lock_field
    order: 1
    actor_id: actor.organizer
    action: Lock attendance and publish pairings
    system_response: Prevent additional RSVP changes and freeze the roster
    step_kind: action
    entry_conditions:
      - The cutoff has passed or the organizer is closing the event early
  - id: step.enter_scores
    order: 2
    actor_id: actor.scorekeeper
    action: Enter hole-by-hole or total scores
    system_response: Save scorecards and validate that each pairing has a complete result
    step_kind: action
    entry_conditions:
      - The pairings are visible
  - id: step.recalculate_leaderboard
    order: 3
    actor_id: actor.scheduler
    action: Recalculate standings from the latest scorecards
    system_response: Update the derived leaderboard rows for the season
    step_kind: system
    entry_conditions:
      - At least one scorecard has been saved
result: Scores and standings are current for the league.
postconditions:
  - Scores are stored
  - The leaderboard reflects the newest round
exceptions:
  - A scorecard is incomplete
  - A pairing is missing a player result
  - The organizer reopens the event for correction
transitions:
  - from_step_id: step.lock_field
    to_step_id: step.enter_scores
    transition_kind: success
  - from_step_id: step.enter_scores
    to_step_id: step.recalculate_leaderboard
    transition_kind: success
  - from_step_id: step.enter_scores
    to_step_id: step.lock_field
    condition: the organizer reopens attendance before final scoring is complete
    transition_kind: branch
```

### Actor

```yaml
id: actor.organizer
type: Actor
name: League Organizer
summary: Person responsible for setting up events, monitoring attendance, and closing out each round.
status: confirmed
tags:
  - league-admin
  - human-role
lifecycle_scope: evergreen
owners:
  - operations
actor_kind: human_role
goals:
  - See who is coming before cutoff
  - Avoid manual reminder chasing
  - Finalize pairings and results on time
permissions_summary:
  - Create and edit events
  - View all attendance and scores
  - Send manual reminders
constraints:
  - Must manage the league within the configured attendance cutoff policy
pain_points:
  - Members reply in email, text, and chat today
  - Final attendance counts are often incomplete until the last minute
```

```yaml
id: actor.member
type: Actor
name: League Member
summary: Regular player who responds to events and submits scores for their own round.
status: confirmed
tags:
  - golfer
  - human-role
lifecycle_scope: evergreen
owners:
  - operations
actor_kind: human_role
goals:
  - RSVP quickly
  - Know pairings and tee time details
  - Review season standings
permissions_summary:
  - View assigned events
  - Submit attendance response
  - View personal score history
constraints:
  - Can only edit their own attendance and score submissions
pain_points:
  - Event reminders get lost in email threads
  - It is hard to know whether an RSVP was received
```

```yaml
id: actor.scorekeeper
type: Actor
name: Scorekeeper
summary: Human role that records scores when the organizer delegates closeout work.
status: inferred
tags:
  - scoring
  - human-role
lifecycle_scope: event
owners:
  - league-ops
actor_kind: human_role
goals:
  - Enter accurate scores
  - Resolve missing scorecards quickly
permissions_summary:
  - Enter and edit scores for a completed event
  - View pairings for the round
constraints:
  - Cannot reopen locked attendance without organizer approval
```

```yaml
id: actor.scheduler
type: Actor
name: Notification Scheduler
summary: Background system participant that evaluates reminder jobs and leaderboard updates.
status: inferred
tags:
  - automation
  - system-role
lifecycle_scope: evergreen
owners:
  - engineering
actor_kind: system_role
goals:
  - Run reminder jobs on schedule
  - Detect missing responses
  - Trigger result rollups without manual intervention
permissions_summary:
  - Read attendance state
  - Send automated notifications
  - Recalculate derived standings
automation_notes:
  - Runs on scheduled checkpoints and event state changes
  - Must respect rate limits and lock timing
```

```yaml
id: actor.course_contact
type: Actor
name: Course Operations Contact
summary: External party who receives published tee sheets and event changes from the league.
status: inferred
tags:
  - external-party
  - course
lifecycle_scope: event
owners:
  - operations
actor_kind: external_party
goals:
  - Receive the finalized tee sheet
  - See last-minute field changes
permissions_summary:
  - Receive exported event details
  - Confirm course-side logistics
constraints:
  - Cannot edit league records
```

### DataModel

```yaml
id: data.season
type: DataModel
name: Season
summary: Running league season that groups recurring events, standings, and season-level policy.
status: confirmed
tags:
  - primary
  - season
lifecycle_scope: season
owners:
  - league-ops
entity_name: Season
description: A league season groups recurring events, event policy, and season totals.
model_kind: primary_entity
key_fields:
  - name: season_id
    type: uuid
    required: true
    description: Unique season identifier
  - name: name
    type: string
    required: true
    description: Season label such as Summer 2026
  - name: start_date
    type: date
    required: true
    description: First scheduled league date
  - name: attendance_cutoff_hours
    type: integer
    required: true
    description: Number of hours before start when attendance closes
relationships:
  - Season has many Events
  - Season defines cutoff and reminder policy
```

```yaml
id: data.event
type: DataModel
name: Event
summary: One scheduled golf league round for a given course and date.
status: confirmed
tags:
  - primary
  - event
lifecycle_scope: event
owners:
  - league-ops
entity_name: Event
description: A single league round that members RSVP to, play in, and submit results for.
model_kind: primary_entity
key_fields:
  - name: event_id
    type: uuid
    required: true
    description: Unique event identifier
  - name: season_id
    type: uuid
    required: true
    description: Parent season identifier
  - name: course_id
    type: uuid
    required: true
    description: Related course identifier
  - name: start_time
    type: datetime
    required: true
    description: Tee time or start timestamp
  - name: status
    type: enum
    required: true
    description: Scheduled, open, locked, completed, or canceled
relationships:
  - Event belongs to Season
  - Event belongs to Course
  - Event has many AttendanceResponses
  - Event has many Pairings
  - Event has many Scorecards
```

```yaml
id: data.member
type: DataModel
name: Member
summary: Active league participant with contact details and season-level participation history.
status: confirmed
tags:
  - primary
  - person
lifecycle_scope: evergreen
owners:
  - operations
entity_name: Member
description: A league participant who can RSVP, view pairings, and receive reminders.
model_kind: primary_entity
key_fields:
  - name: member_id
    type: uuid
    required: true
    description: Unique member identifier
  - name: display_name
    type: string
    required: true
    description: Name shown in the league UI
  - name: email
    type: string
    required: true
    description: Primary email for invitations and reminders
  - name: status
    type: enum
    required: true
    description: Active, paused, or archived participation state
relationships:
  - Member has many AttendanceResponses
  - Member has many Scorecards
  - Member belongs to many Events through Pairings
```

```yaml
id: data.attendance_response
type: DataModel
name: Attendance Response
summary: Junction record that stores a member's RSVP for a specific event.
status: confirmed
tags:
  - junction
  - attendance
lifecycle_scope: event
owners:
  - operations
entity_name: AttendanceResponse
description: Links a member to an event with the current RSVP state and update timestamp.
model_kind: junction_entity
key_fields:
  - name: event_id
    type: uuid
    required: true
    description: Related event identifier
  - name: member_id
    type: uuid
    required: true
    description: Related member identifier
  - name: status
    type: enum
    required: true
    description: Confirmed, declined, tentative, or no_response
  - name: responded_at
    type: datetime
    required: false
    description: When the member last updated attendance
relationships:
  - AttendanceResponse belongs to Event
  - AttendanceResponse belongs to Member
  - AttendanceResponse feeds reminder targeting
  - AttendanceResponse is the source of truth for RSVP state
```

```yaml
id: data.pairing
type: DataModel
name: Pairing
summary: Group assigned to play together for one event.
status: confirmed
tags:
  - primary
  - pairing
lifecycle_scope: event
owners:
  - league-ops
entity_name: Pairing
description: Stores the members grouped into a foursome or other playing group for the event.
model_kind: primary_entity
key_fields:
  - name: pairing_id
    type: uuid
    required: true
    description: Unique pairing identifier
  - name: event_id
    type: uuid
    required: true
    description: Related event identifier
  - name: group_number
    type: integer
    required: true
    description: Pairing order or tee group number
  - name: published_at
    type: datetime
    required: false
    description: When the pairing was locked and published
relationships:
  - Pairing belongs to Event
  - Pairing includes assigned members
  - Pairing is created after attendance closes
```

```yaml
id: data.scorecard
type: DataModel
name: Scorecard
summary: Stored round result for a member in a specific event.
status: confirmed
tags:
  - primary
  - scoring
lifecycle_scope: event
owners:
  - league-ops
entity_name: Scorecard
description: Captures event score details so standings can be updated consistently.
model_kind: primary_entity
key_fields:
  - name: scorecard_id
    type: uuid
    required: true
    description: Unique scorecard identifier
  - name: event_id
    type: uuid
    required: true
    description: Related event identifier
  - name: member_id
    type: uuid
    required: true
    description: Related member identifier
  - name: gross_score
    type: integer
    required: true
    description: Total strokes for the round
  - name: net_score
    type: integer
    required: false
    description: Handicap-adjusted score when applicable
relationships:
  - Scorecard belongs to Event
  - Scorecard belongs to Member
  - Scorecard contributes to LeaderboardRow
```

```yaml
id: data.course
type: DataModel
name: Course
summary: Reference record for the golf course where an event is played.
status: confirmed
tags:
  - reference
  - course
lifecycle_scope: evergreen
owners:
  - operations
entity_name: Course
description: Stable course metadata used when scheduling events and sending tee sheets.
model_kind: reference_entity
key_fields:
  - name: course_id
    type: uuid
    required: true
    description: Unique course identifier
  - name: name
    type: string
    required: true
    description: Course name
  - name: city
    type: string
    required: false
    description: Course location city
  - name: phone
    type: string
    required: false
    description: Contact phone for course operations
relationships:
  - Course is referenced by Event
  - Course is reused across many seasons
```

```yaml
id: data.leaderboard_row
type: DataModel
name: Leaderboard Row
summary: Derived season standings row for a member.
status: inferred
tags:
  - derived
  - standings
lifecycle_scope: season
owners:
  - engineering
entity_name: LeaderboardRow
description: Derived season-level totals used to display the league leaderboard.
model_kind: derived_projection
derived_from:
  - data.scorecard
  - data.attendance_response
  - data.event
key_fields:
  - name: season_id
    type: uuid
    required: true
    description: Parent season identifier
  - name: member_id
    type: uuid
    required: true
    description: Member identifier
  - name: points
    type: integer
    required: true
    description: Accumulated league points
  - name: rank
    type: integer
    required: true
    description: Current leaderboard position
relationships:
  - LeaderboardRow is derived from Scorecard data
  - LeaderboardRow is derived from Event completion state
  - LeaderboardRow is the read-optimized standings view
```

### Integration

```yaml
id: integration.email_service
type: Integration
name: Email Service
summary: Sends RSVP reminders and event notifications.
status: confirmed
tags:
  - messaging
  - notifications
lifecycle_scope: evergreen
owners:
  - engineering
integration_type: messaging
purpose: Deliver automated reminders, invitations, and result notices to members.
dependency_level: critical
data_exchanged:
  - Member email address
  - Event date and cutoff time
  - Reminder content and RSVP links
failure_impact: If email fails, attendance reminders fall back to manual organizer follow-up.
fallback_mode: Organizer can send reminders manually from the roster view.
```

```yaml
id: integration.calendar_sync
type: Integration
name: Calendar Sync
summary: Pushes events into member calendars when the league publishes them.
status: confirmed
tags:
  - calendar
  - publishing
lifecycle_scope: evergreen
owners:
  - engineering
integration_type: calendar
purpose: Reduce missed events by placing league rounds on personal calendars.
dependency_level: important
data_exchanged:
  - Event title
  - Start time
  - Course location
  - Event notes
failure_impact: Members can still use the app, but calendar convenience is lost.
fallback_mode: Members copy the event manually if calendar sync is unavailable.
```

```yaml
id: integration.sms_gateway
type: Integration
name: SMS Gateway
summary: Optional text messaging path for urgent reminders.
status: draft
tags:
  - messaging
  - fallback
lifecycle_scope: evergreen
owners:
  - operations
integration_type: messaging
purpose: Provide a backup reminder channel for members who do not respond to email.
dependency_level: optional
data_exchanged:
  - Phone number
  - Reminder text
  - RSVP short link
failure_impact: Reminder reach is lower, but the core attendance flow still works.
fallback_mode: Email remains the default reminder channel.
```

### Constraint

```yaml
id: constraint.attendance_cutoff
type: Constraint
name: Attendance Confirmation Cutoff
summary: Attendance closes a fixed number of hours before event start.
status: confirmed
tags:
  - policy
  - attendance
lifecycle_scope: event
owners:
  - operations
category: business_policy
enforcement_layer: workflow
statement: Attendance status must be confirmed or declined no later than 24 hours before event start unless an organizer overrides the lock.
importance: high
rationale: Organizers need enough lead time to finalize pairings and communicate the field.
violation_impact: Late changes can create pairing churn and manual cleanup.
enforcement_mode: hard_block
```

```yaml
id: constraint.reminder_cadence
type: Constraint
name: Reminder Cadence Limit
summary: Reminder frequency is capped to avoid spam.
status: confirmed
tags:
  - notifications
  - quality
lifecycle_scope: event
owners:
  - operations
category: quality
enforcement_layer: system
statement: The system should not send more than two automated reminders for a single event before cutoff.
importance: medium
rationale: The app must reduce noise, not replace it with notification fatigue.
violation_impact: Members may ignore reminders or opt out of notifications.
enforcement_mode: warning
```

```yaml
id: constraint.member_privacy
type: Constraint
name: Member Privacy
summary: Members should only see their own private response details, while organizers can see the roster view.
status: confirmed
tags:
  - security
  - access
lifecycle_scope: evergreen
owners:
  - engineering
category: security
enforcement_layer: access
statement: A member may only edit and inspect their own attendance and score submissions unless they are an organizer or scorekeeper.
importance: high
rationale: The app handles private participation and performance data.
violation_impact: Unauthorized access would expose member information and undermine trust.
enforcement_mode: hard_block
```

```yaml
id: constraint.locked_event_is_read_only
type: Constraint
name: Locked Event Read Only Rule
summary: Attendance and pairings become read-only after the event is locked.
status: confirmed
tags:
  - operational
  - event
lifecycle_scope: event
owners:
  - league-ops
category: operational
enforcement_layer: workflow
statement: Once an event is locked, only an organizer can reopen attendance or adjust pairings.
importance: high
rationale: Pairings and reminders need a stable source of truth once the field is published.
violation_impact: Last-minute edits could invalidate pairings and scorekeeping.
enforcement_mode: review_required
```

### Decision

```yaml
id: decision.reminder_channels
type: Decision
name: Reminder Channel Strategy
summary: Decide whether reminders are email-only or include SMS from day one.
status: confirmed
tags:
  - notifications
  - scope
lifecycle_scope: evergreen
owners:
  - product
decision_status: resolved
statement: Should the first version support email only or email plus SMS for attendance reminders?
rationale: Messaging cost and complexity are lower with one primary channel, but some leagues want a text fallback.
alternatives:
  - Email only
  - Email and SMS
resolution: Ship email first and keep SMS as a later optional integration.
confidence: high
```

```yaml
id: decision.guest_support
type: Decision
name: Guest Attendance Support
summary: Decide whether guests are tracked as first-class participants in this model.
status: confirmed
tags:
  - attendance
  - pairing
lifecycle_scope: event
owners:
  - product
decision_status: proposed
statement: Should guest players be tracked as first-class attendance participants?
rationale: Some leagues allow guests, but supporting them increases pairing and scoring complexity.
alternatives:
  - No guest support in this model
  - Allow guests as ad hoc attendees
confidence: medium
```

```yaml
id: decision.score_entry_owner
type: Decision
name: Score Entry Owner
summary: Decide who can enter results after a round.
status: confirmed
tags:
  - scoring
  - permissions
lifecycle_scope: event
owners:
  - product
decision_status: open_question
statement: Should scores be entered only by organizers, or can scorekeepers and members submit results?
rationale: This choice affects permissions, auditability, and how quickly results appear.
alternatives:
  - Organizer only
  - Organizer and scorekeeper
  - Organizer, scorekeeper, and member self-entry
confidence: low
```

## Typed Relationships

This table uses the schema relationship vocabulary only. The point is to show that
the model can express a realistic product without overloading `depends_on`.

| Source | Relationship | Target | Why it exists |
| --- | --- | --- | --- |
| `purpose.golf_league_manager` | `frames` | `capability.capture_attendance_responses` | The product purpose gives context to the RSVP capability |
| `purpose.golf_league_manager` | `frames` | `capability.coordinate_reminders` | Reminder automation is part of the same coordination mission |
| `purpose.golf_league_manager` | `frames` | `capability.finalize_round_results` | Event closeout is part of the same league workflow |
| `capability.capture_attendance_responses` | `serves` | `actor.member` | Members are the primary RSVP users |
| `capability.capture_attendance_responses` | `serves` | `actor.organizer` | Organizers need a live roster view |
| `capability.coordinate_reminders` | `serves` | `actor.organizer` | Organizers rely on reminders to reduce manual follow-up |
| `capability.coordinate_reminders` | `serves` | `actor.scheduler` | The scheduler is the active participant that executes reminder logic |
| `capability.finalize_round_results` | `serves` | `actor.organizer` | Organizers finalize the event |
| `capability.finalize_round_results` | `serves` | `actor.scorekeeper` | Scorekeepers may enter results after play |
| `capability.capture_attendance_responses` | `realized_by` | `workflow.manage_rsvp_window` | RSVP collection is the operational workflow for attendance |
| `capability.coordinate_reminders` | `realized_by` | `workflow.escalate_missing_responses` | Reminder automation is the operational workflow |
| `capability.finalize_round_results` | `realized_by` | `workflow.finalize_event_results` | Closeout is the operational workflow |
| `workflow.manage_rsvp_window` | `involves` | `actor.member` | The member responds to attendance |
| `workflow.manage_rsvp_window` | `involves` | `actor.organizer` | The organizer monitors responses |
| `workflow.manage_rsvp_window` | `reads` | `data.event` | The workflow needs the event record |
| `workflow.manage_rsvp_window` | `writes` | `data.attendance_response` | The workflow stores RSVP state |
| `workflow.escalate_missing_responses` | `involves` | `actor.scheduler` | The system runs the reminder job |
| `workflow.escalate_missing_responses` | `involves` | `actor.organizer` | The organizer gets the escalation view |
| `workflow.escalate_missing_responses` | `reads` | `data.attendance_response` | Missing responses are derived from attendance state |
| `workflow.escalate_missing_responses` | `integrates_with` | `integration.email_service` | Email is required for the reminder path |
| `workflow.escalate_missing_responses` | `integrates_with` | `integration.sms_gateway` | SMS is optional but may be used if enabled |
| `workflow.finalize_event_results` | `involves` | `actor.organizer` | The organizer locks attendance and publishes pairings |
| `workflow.finalize_event_results` | `involves` | `actor.scorekeeper` | The scorekeeper enters scores |
| `workflow.finalize_event_results` | `involves` | `actor.scheduler` | The system recalculates standings |
| `workflow.finalize_event_results` | `reads` | `data.pairing` | Pairings are needed to finalize the round |
| `workflow.finalize_event_results` | `writes` | `data.scorecard` | Scores are stored as a durable record |
| `workflow.finalize_event_results` | `writes` | `data.leaderboard_row` | The derived standings view is refreshed |
| `capability.capture_attendance_responses` | `depends_on` | `data.attendance_response` | Attendance is stored as a formal record |
| `capability.capture_attendance_responses` | `depends_on` | `data.event` | RSVP is always tied to a specific event |
| `capability.coordinate_reminders` | `depends_on` | `data.attendance_response` | Missing responses are derived from attendance state |
| `capability.finalize_round_results` | `depends_on` | `data.pairing` | Pairings are needed before scores can be finalized |
| `capability.finalize_round_results` | `depends_on` | `data.scorecard` | Scorecards are the result source of truth |
| `capability.finalize_round_results` | `depends_on` | `data.leaderboard_row` | Standings are the visible result of the workflow |
| `capability.capture_attendance_responses` | `integrates_with` | `integration.email_service` | Invitations and reminders use email |
| `capability.capture_attendance_responses` | `integrates_with` | `integration.calendar_sync` | Published events can be pushed to member calendars |
| `constraint.attendance_cutoff` | `applies_to` | `capability.capture_attendance_responses` | Attendance must respect the cutoff |
| `constraint.attendance_cutoff` | `applies_to` | `workflow.manage_rsvp_window` | RSVP workflow is bound by the lock window |
| `constraint.attendance_cutoff` | `applies_to` | `workflow.finalize_event_results` | Locking and publishing pairings must honor the cutoff |
| `constraint.reminder_cadence` | `applies_to` | `workflow.escalate_missing_responses` | Reminder frequency is controlled here |
| `constraint.member_privacy` | `applies_to` | `actor.member` | Member access is restricted |
| `constraint.member_privacy` | `applies_to` | `data.attendance_response` | Attendance records contain private response data |
| `constraint.member_privacy` | `applies_to` | `data.scorecard` | Scorecards are sensitive performance data |
| `constraint.locked_event_is_read_only` | `applies_to` | `data.event` | The event record changes state from open to locked |
| `decision.reminder_channels` | `affects` | `integration.email_service` | The final channel strategy changes integration scope |
| `decision.reminder_channels` | `affects` | `integration.sms_gateway` | SMS may stay optional or be deferred |
| `decision.reminder_channels` | `affects` | `workflow.escalate_missing_responses` | Reminder workflow changes based on channel choice |
| `decision.guest_support` | `affects` | `data.event` | Guest support would change event participation modeling |
| `decision.guest_support` | `affects` | `data.pairing` | Guests affect pairing construction |
| `decision.score_entry_owner` | `affects` | `actor.scorekeeper` | The role's permissions depend on this decision |
| `decision.score_entry_owner` | `affects` | `workflow.finalize_event_results` | Score entry responsibilities shape the workflow |
| `decision.score_entry_owner` | `affects` | `constraint.member_privacy` | Self-entry can change privacy and permission boundaries |
| `decision.score_entry_owner` | `affects` | `constraint.locked_event_is_read_only` | If members can edit scores, lock semantics need explicit exception handling |
| `data.leaderboard_row` | `derived_from` | `data.scorecard` | Standings rows are computed from scorecards |
| `data.leaderboard_row` | `derived_from` | `data.attendance_response` | Attendance context influences season scoring rules |
| `data.leaderboard_row` | `derived_from` | `data.event` | Event completion state influences leaderboard refresh timing |

## Primary Reading View Walkthrough

The default builder-facing read should optimize for quick comprehension:

1. Purpose
2. Core Capabilities
3. Key Workflows
4. Relevant Actors
5. Important Data Models
6. Constraints and Decisions

### Walkthrough of the attendance slice

Start with `purpose.golf_league_manager` to establish the boundary: this is a
league coordination app, not general golf software. Then read
`capability.capture_attendance_responses`, since attendance is the anchor that
drives reminders, pairings, and closeout.

Next read `workflow.manage_rsvp_window` and `workflow.escalate_missing_responses`.
Those two workflows explain the observable behavior: a member responds, the
system tracks state, reminders go out, and the organizer sees unresolved cases.
Then read `data.event` and `data.attendance_response` to see the source of
truth behind the workflow.

After that, move to `constraint.attendance_cutoff` and
`constraint.reminder_cadence`. Those constraints explain why the workflow is
time-bound and why reminders cannot loop indefinitely. Finally, check
`decision.reminder_channels` to see what the current scope is intentionally
holding stable.

### What the reading view exposes well

- The RSVP problem stays visible from purpose through workflow.
- The typed graph makes operational objects, policy, and derived views distinct.
- The remaining open decisions are easier to scan than in v1.

### What the reading view still hides

- UI surfaces are still derived, not canonical.
- Audit history is still not first-class.
- Recurrence logic is still implied rather than modeled explicitly.

## Schema Assessment

### Modeling pressure this schema handles

- `DataModel` is precise enough to separate stored source-of-truth records from
  computed views. `data.leaderboard_row` can be explicitly marked as a
  `derived_projection`, while `data.attendance_response` is clearly a
  `junction_entity`.
- `Workflow` is much more usable. The reminder flow now shows explicit branches
  and loopbacks instead of relying on prose to describe retry behavior.
- `Actor` is cleaner. `actor.scheduler` is clearly a `system_role`, while
  people remain `human_role` and the course-side recipient is an
  `external_party`.
- The relationship vocabulary is materially better. `reads`, `writes`, and
  `integrates_with` are clearer than the v1 habit of making `depends_on` cover
  too many cases.
- `Constraint` now has an enforcement layer. The cutoff, privacy, and lock
  rules are easier to reason about because the schema distinguishes workflow,
  access, and operational enforcement.
- Lifecycle metadata helps. `lifecycle_scope` makes it easier to see that some
  objects are event-scoped, some are season-scoped, and some are evergreen.

### Friction that remains

- The schema is still intentionally light on audit/history. For a real league
  app, edits, reopenings, and score corrections would benefit from a first-class
  audit trail.
- Recurrence and notification policy are still not first-class objects. This is
  fine for a compact canonical model, but it means some scheduling details stay
  in workflow prose.
- The relationship vocabulary is tighter than v1, but `depends_on` still has to
  carry some semantically different dependencies for data, workflow, and
  product behavior.
- UI remains derived rather than canonical, which is the right default here, but
  it means screen-level requirements still live outside the model.

### Tradeoffs introduced by the current schema

- The extra precision adds modeling overhead. You now have to decide whether a
  data model is primary, junction, derived, or reference, and those choices need
  to stay consistent.
- `Decision.affects` versus `Decision.resolves` is clearer, but it also forces
  more discipline when documenting tradeoffs. That is good for rigor, but it is
  less forgiving than v1.
- The richer workflow shape is better for real behavior, but it creates more
  surface area to maintain when a flow changes.

Overall, the schema models the golf league manager truthfully, especially
around derived standings, branching workflows, and typed relationships, while
keeping the canonical model compact enough to stay readable.
