# Release Notes Checker — Spec

Upstream: `docs/01-prd/release-notes-checker.md`

## §1 Overview
Compare configured component paths with release-note declarations.
## §2 Goals
Detect missing declarations.
## §3 Non-Goals
Do not edit notes.
## §4 Architecture
A parser feeds a pure comparison engine and report renderer.
## §5 Data Model
Component, path matcher, and note identifier.
## §6 API Surface
One offline CLI command.
## §7 Error Model
Stable missing-note and invalid-config errors.
## §8 Failure Modes
Invalid configuration fails closed.
## §9 Performance Budget
Linear in changed paths.
## §10 Security & Privacy
Project-relative paths only.
## §11 Open Questions
None.
## §12 References
See the PRD above.

Sign-off: Technical-reviewer 2026-07-27
