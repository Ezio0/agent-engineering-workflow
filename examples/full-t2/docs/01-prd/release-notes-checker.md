# Release Notes Checker — PRD

Upstream: `docs/00-positioning/release-notes-checker.md`

## §1 Product Background
Release note completeness is currently checked manually.
## §2 Target Users
Engineering leads and product managers.
## §3 User Stories
As an engineering lead, I can detect a changed component with no release note.
## §3.1 CUJ
Select range → compare components and notes → report omissions.
## §4 Functional Requirements
Read a local change list and local release-note declarations.
## §5 Non-Functional Requirements
Run offline and return stable output.
## §6 Data Migration
No persistent data migration.
## §7 Data Observability
Report checked components and rule version.
## §8 User-Facing Changes
CLI output only.
## §9 Risks
Path mapping may be incomplete.
## §10 Non-Goals
No release publishing.
## §11 Acceptance Criteria
A missing note produces a failing result.
## §12 Observability Requirements
JSON output includes stable check IDs.
## §13 References
See the Positioning document above.

Sign-off: Product-reviewer 2026-07-27
