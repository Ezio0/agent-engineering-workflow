# Stand-up Update Helper — Lean Scope

## Scope

Collect a short daily update from a six-person engineering team and present
missing responses to the responsible engineering lead.

## Acceptance Criteria

- A team member can submit yesterday/today updates.
- The engineering lead can see which roles have not responded.
- Update content is not used for performance evaluation.

## Critical Journeys

1. A team member receives a prompt and submits an update.
2. The engineering lead checks response completeness.
3. A missing response receives one configurable reminder.

## Test Boundary

Test successful submission, duplicate submission, missing response, reminder
limit, and access control. No external network call is required by fixtures.

## Review Boundary

A Technical reviewer who did not implement the Candidate verifies acceptance
evidence, target files, and test results.

## Commit Boundary

Only an Authorized committer may commit the approved Candidate. Commit approval
does not include push, merge, or deployment approval.
