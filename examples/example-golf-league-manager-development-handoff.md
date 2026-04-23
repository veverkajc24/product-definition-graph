# Golf League Manager Example Model Development Handoff

> Derived artifact. Do not edit this document as canonical source.
> Regenerate it from the validated ProductGraph model after canonical changes.

## Source

- Model: `examples/example-golf-league-manager-model.json`
- Schema version: `2.0`
- Document ID: `example.golf_league_manager`
- Source summary: Normalized machine-readable version of the golf league manager example mapped to the semantic product-definition schema.

## Product Brief

**Product:** Golf League Manager

**Summary:** Help a weekly golf league organizer coordinate attendance, pairings, scores, and standings with less manual follow-up.

**Problem:** League organizers waste time chasing RSVPs, reminding missing players, publishing pairings, and updating standings by hand.

**Target users:**

- League organizer
- League member
- Scorekeeper
- Course contact

**Desired outcomes:**

- Attendance is visible before each event closes
- Reminders go out before cutoff without manual chasing
- Pairings and tee sheets are easy to publish
- Scores and standings stay current after each round

**Product boundaries:**

- In scope: seasons, events, attendance, reminders, pairings, scores, standings
- Out of scope: golf handicap system replacement, club billing, tee-time marketplace

**Model health:**

- Canonical objects: 30
- Draft or inferred objects: 5
- Unresolved decisions: 2
- Capabilities missing workflows: 0
- Workflows missing data links: 0
- Unlinked constraints: 0

## Implementation Brief

Build the product behavior described by `purpose.golf_league_manager` through the validated capability slices below.

**Capability scope:**

- Capture Attendance Responses
- Coordinate Reminder Escalation
- Finalize Round Results

**Implementation boundaries:**

- In scope: seasons, events, attendance, reminders, pairings, scores, standings
- Out of scope: golf handicap system replacement, club billing, tee-time marketplace

**Review focus before implementation:**

- Resolve or explicitly accept 2 unresolved decision(s).
- Treat constraints as implementation requirements, validation rules, access rules, or operational checks.
- Treat derived projections as generated artifacts, not editable product truth.
- Re-run ProductGraph validation after any canonical model change.

## Capability Build Plan

### 1. Capture Attendance Responses (`capability.capture_attendance_responses`)

- Status: `confirmed`
- Priority: `core`
- Outcome: The league knows who is coming before the event lock window closes.
- Readiness score: 83.3

**Acceptance signals:**

- Member responses are visible within seconds
- The organizer can see missing responses in one roster view

**Primary workflows:**

- Manage RSVP Window (`workflow.manage_rsvp_window`): A member responds to an event before cutoff, and the organizer monitors the live response state.

**Actors:**

- League Member (`actor.member`) (direct, workflow): Regular player who responds to events and submits scores for their own round.
- League Organizer (`actor.organizer`) (direct, workflow): Person responsible for setting up events, monitoring attendance, and closing out each round.

**Data context:**

- Attendance Response (`data.attendance_response`) [junction_entity]: direct dependency; written by workflow.manage_rsvp_window
- Event (`data.event`) [primary_entity]: direct dependency; read by workflow.manage_rsvp_window

**Constraints:**

- Attendance Confirmation Cutoff (`constraint.attendance_cutoff`) [high]: Attendance status must be confirmed or declined no later than 24 hours before event start unless an organizer overrides the lock. Applies to: capability.capture_attendance_responses, workflow.manage_rsvp_window.
- Locked Event Read Only Rule (`constraint.locked_event_is_read_only`) [high]: Once an event is locked, only an organizer can reopen attendance or adjust pairings. Applies to: data.event.
- Member Privacy (`constraint.member_privacy`) [high]: A member may only edit and inspect their own attendance and score submissions unless they are an organizer or scorekeeper. Applies to: actor.member, data.attendance_response.

**Decisions:**

- Guest Attendance Support (`decision.guest_support`) [proposed]: Should guest players be tracked as first-class attendance participants? Touches: data.event.
- Reminder Channel Strategy (`decision.reminder_channels`) [resolved]: Should the first version support email only or email plus SMS for attendance reminders? Touches: integration.email_service.

### 2. Coordinate Reminder Escalation (`capability.coordinate_reminders`)

- Status: `confirmed`
- Priority: `core`
- Outcome: Attendance gaps shrink before the event locks.
- Readiness score: 100.0

**Acceptance signals:**

- Reminder messages are delivered on schedule
- The organizer sees a short list of unresolved members

**Primary workflows:**

- Escalate Missing Responses (`workflow.escalate_missing_responses`): The system reminds unconfirmed members and flags remaining gaps for the organizer.

**Actors:**

- League Organizer (`actor.organizer`) (direct, workflow): Person responsible for setting up events, monitoring attendance, and closing out each round.
- Notification Scheduler (`actor.scheduler`) (direct, workflow): Background system participant that evaluates reminder jobs and leaderboard updates.

**Data context:**

- Attendance Response (`data.attendance_response`) [junction_entity]: direct dependency; read by workflow.escalate_missing_responses

**Constraints:**

- Member Privacy (`constraint.member_privacy`) [high]: A member may only edit and inspect their own attendance and score submissions unless they are an organizer or scorekeeper. Applies to: data.attendance_response.
- Reminder Cadence Limit (`constraint.reminder_cadence`) [medium]: The system should not send more than two automated reminders for a single event before cutoff. Applies to: workflow.escalate_missing_responses.

**Decisions:**

- Reminder Channel Strategy (`decision.reminder_channels`) [resolved]: Should the first version support email only or email plus SMS for attendance reminders? Touches: integration.email_service, integration.sms_gateway, workflow.escalate_missing_responses.

### 3. Finalize Round Results (`capability.finalize_round_results`)

- Status: `confirmed`
- Priority: `important`
- Outcome: Event results are captured and the leaderboard is updated consistently.
- Readiness score: 83.3

**Acceptance signals:**

- Pairings are frozen after publish
- Scores roll up into the leaderboard without manual spreadsheets

**Primary workflows:**

- Finalize Event Results (`workflow.finalize_event_results`): The organizer locks attendance, pairings are published, scores are entered, and the leaderboard updates.

**Actors:**

- League Organizer (`actor.organizer`) (direct, workflow): Person responsible for setting up events, monitoring attendance, and closing out each round.
- Scorekeeper (`actor.scorekeeper`) (direct, workflow): Human role that records scores when the organizer delegates closeout work.
- Notification Scheduler (`actor.scheduler`) (workflow): Background system participant that evaluates reminder jobs and leaderboard updates.

**Data context:**

- Leaderboard Row (`data.leaderboard_row`) [derived_projection]: direct dependency; written by workflow.finalize_event_results
- Pairing (`data.pairing`) [primary_entity]: direct dependency; read by workflow.finalize_event_results
- Scorecard (`data.scorecard`) [primary_entity]: direct dependency; written by workflow.finalize_event_results

**Constraints:**

- Attendance Confirmation Cutoff (`constraint.attendance_cutoff`) [high]: Attendance status must be confirmed or declined no later than 24 hours before event start unless an organizer overrides the lock. Applies to: workflow.finalize_event_results.
- Member Privacy (`constraint.member_privacy`) [high]: A member may only edit and inspect their own attendance and score submissions unless they are an organizer or scorekeeper. Applies to: data.scorecard.

**Decisions:**

- Guest Attendance Support (`decision.guest_support`) [proposed]: Should guest players be tracked as first-class attendance participants? Touches: data.pairing.
- Score Entry Owner (`decision.score_entry_owner`) [open_question]: Should scores be entered only by organizers, or can scorekeepers and members submit results? Touches: actor.scorekeeper, workflow.finalize_event_results.

## Workflow Summary

### Manage RSVP Window (`workflow.manage_rsvp_window`)

- Status: `confirmed`
- Trigger: Organizer publishes a league event with an open RSVP window.
- Result: The organizer has a current attendance picture for the event.

**Steps:**

- `step.open_event` [action]: Open the event invite from the dashboard or reminder email -> Show event date, course, cutoff time, and RSVP options
- `step.submit_response` [action]: Submit confirmed, declined, tentative, or no-response update -> Save the attendance response and update the roster counts
- `step.review_roster` [decision]: Review the event roster and response gaps -> Show confirmed, tentative, declined, and missing responses in one view

**Transitions:**

- `step.open_event` -> `step.submit_response` (success)
- `step.submit_response` -> `step.review_roster` (success)
- `step.submit_response` -> `step.open_event` (loop) when member reopens the invite to change their response before cutoff

**Exceptions:**

- Member tries to respond after cutoff
- Organizer manually overrides an attendance state

### Escalate Missing Responses (`workflow.escalate_missing_responses`)

- Status: `confirmed`
- Trigger: The scheduled reminder checkpoint is reached before event start.
- Result: Unconfirmed members are reminded and the organizer knows which responses still need attention.

**Steps:**

- `step.find_missing` [system]: Find members with no response or stale tentative responses -> Build a reminder recipient list from attendance data
- `step.send_reminder` [system]: Send a reminder message by email or SMS if enabled -> Log the delivery attempt and link the reminder back to the event
- `step.escalate_to_organizer` [decision]: Review unresolved responses after the reminder run -> Show the remaining non-responders and manual follow-up options

**Transitions:**

- `step.find_missing` -> `step.send_reminder` (success)
- `step.send_reminder` -> `step.escalate_to_organizer` (branch) when unresolved responses remain after the reminder
- `step.send_reminder` -> `step.find_missing` (loop) when a retry window is configured after a delivery failure

**Exceptions:**

- Email delivery fails
- SMS is disabled for the league
- A member has opted out of reminders

### Finalize Event Results (`workflow.finalize_event_results`)

- Status: `confirmed`
- Trigger: The round is complete and the event moves to closeout.
- Result: Scores and standings are current for the league.

**Steps:**

- `step.lock_field` [action]: Lock attendance and publish pairings -> Prevent additional RSVP changes and freeze the roster
- `step.enter_scores` [action]: Enter hole-by-hole or total scores -> Save scorecards and validate that each pairing has a complete result
- `step.recalculate_leaderboard` [system]: Recalculate standings from the latest scorecards -> Update the derived leaderboard rows for the season

**Transitions:**

- `step.lock_field` -> `step.enter_scores` (success)
- `step.enter_scores` -> `step.recalculate_leaderboard` (success)
- `step.enter_scores` -> `step.lock_field` (branch) when the organizer reopens attendance before final scoring is complete

**Exceptions:**

- A scorecard is incomplete
- A pairing is missing a player result
- The organizer reopens the event for correction

## Data Model Summary

### Primary Entities

- Event (`data.event`): One scheduled golf league round for a given course and date. Sensitivity: `not specified`.
  Key fields: event_id, season_id, course_id, start_time, status.
- Member (`data.member`): Active league participant with contact details and season-level participation history. Sensitivity: `not specified`.
  Key fields: member_id, display_name, email, status.
- Pairing (`data.pairing`): Group assigned to play together for one event. Sensitivity: `not specified`.
  Key fields: pairing_id, event_id, group_number, published_at.
- Scorecard (`data.scorecard`): Stored round result for a member in a specific event. Sensitivity: `not specified`.
  Key fields: scorecard_id, event_id, member_id, gross_score, net_score.
- Season (`data.season`): Running league season that groups recurring events, standings, and season-level policy. Sensitivity: `not specified`.
  Key fields: season_id, name, start_date, attendance_cutoff_hours.

### Junction Entities

- Attendance Response (`data.attendance_response`): Junction record that stores a member's RSVP for a specific event. Sensitivity: `not specified`.
  Key fields: event_id, member_id, status, responded_at.

### Derived Projections

- Leaderboard Row (`data.leaderboard_row`): Derived season standings row for a member. Sensitivity: `not specified`.
  Derived from: data.scorecard, data.attendance_response, data.event.
  Key fields: season_id, member_id, points, rank.

### Reference Entities

- Course (`data.course`): Reference record for the golf course where an event is played. Sensitivity: `not specified`.
  Key fields: course_id, name, city, phone.

## Integration Summary

### Calendar Sync (`integration.calendar_sync`)

- Status: `confirmed`
- Type: `calendar`
- Dependency level: `important`
- Purpose: Reduce missed events by placing league rounds on personal calendars.
- Failure impact: Members can still use the app, but calendar convenience is lost.
- Fallback mode: Members copy the event manually if calendar sync is unavailable.

### Email Service (`integration.email_service`)

- Status: `confirmed`
- Type: `messaging`
- Dependency level: `critical`
- Purpose: Deliver automated reminders, invitations, and result notices to members.
- Failure impact: If email fails, attendance reminders fall back to manual organizer follow-up.
- Fallback mode: Organizer can send reminders manually from the roster view.

### SMS Gateway (`integration.sms_gateway`)

- Status: `draft`
- Type: `messaging`
- Dependency level: `optional`
- Purpose: Provide a backup reminder channel for members who do not respond to email.
- Failure impact: Reminder reach is lower, but the core attendance flow still works.
- Fallback mode: Email remains the default reminder channel.

## Constraints And Open Decisions

### Constraints

- Attendance Confirmation Cutoff (`constraint.attendance_cutoff`) [high, workflow]: Attendance status must be confirmed or declined no later than 24 hours before event start unless an organizer overrides the lock.
- Locked Event Read Only Rule (`constraint.locked_event_is_read_only`) [high, workflow]: Once an event is locked, only an organizer can reopen attendance or adjust pairings.
- Member Privacy (`constraint.member_privacy`) [high, access]: A member may only edit and inspect their own attendance and score submissions unless they are an organizer or scorekeeper.
- Reminder Cadence Limit (`constraint.reminder_cadence`) [medium, system]: The system should not send more than two automated reminders for a single event before cutoff.

### Open Or Unresolved Decisions

- Score Entry Owner (`decision.score_entry_owner`) [open_question, confidence: low]: Should scores be entered only by organizers, or can scorekeepers and members submit results?
- Guest Attendance Support (`decision.guest_support`) [proposed, confidence: medium]: Should guest players be tracked as first-class attendance participants?

### Resolved Decisions

- Reminder Channel Strategy (`decision.reminder_channels`): Ship email first and keep SMS as a later optional integration.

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

1. Capture Attendance Responses (`capability.capture_attendance_responses`). Blocking decisions: decision.guest_support.
2. Coordinate Reminder Escalation (`capability.coordinate_reminders`).
3. Finalize Round Results (`capability.finalize_round_results`). Blocking decisions: decision.guest_support, decision.score_entry_owner.

### Decisions To Resolve Before Committing Dependent Behavior

- `decision.guest_support`: Should guest players be tracked as first-class attendance participants?
- `decision.score_entry_owner`: Should scores be entered only by organizers, or can scorekeepers and members submit results?
