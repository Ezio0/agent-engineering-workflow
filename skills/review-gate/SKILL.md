---
name: review-gate
description: Perform an independent pre-commit technical review checking scope, correctness, test evidence and reviewer independence. Also covers optional Candidate review when a project uses it.
license: MIT
metadata:
  version: 4.0.0
  author: Agent Engineering Workflow
  tags: [review, quality, workflow]
  related_skills: [project-governance, test-plan-authoring]
---

# Independent Review Gate

Use this skill for an independent technical review before commit, or when asked
to review a change against approved requirements and tests. For an ordinary
question or read-only diagnosis, inspect the requested material and report
findings without starting a full delivery ceremony.

## Authority and Inputs

Read the target project's `AGENTS.md`, `docs/CONVENTIONS.md`, approved scope or
Plan/Test Plan, and the actual diff and test results. Consult
[coding practices and pitfalls](references/coding-and-pitfalls.md) for common
defects to check.

- When Policy requires independent review, the author or implementing session
  cannot review its own work or relabel its actor ID.
- If a project uses the optional Candidate tools in `scripts/check_workflow.py`,
  review binds the Candidate ID and exact staged tree rather than a future
  commit SHA.
- Reviewing a change never authorizes editing it, committing it, pushing it,
  merging it, deploying it or sending external messages.

## Review Procedure

1. **Establish the boundary.** Check the declared scope / Target Files,
   upstream requirements, and whether any unrelated files were touched.
2. **Inspect the actual diff.** Read additions, deletions and both sides of
   renames. Verify correctness, failure handling, security, and data/logic
   separation. Never rely solely on an implementer's summary.
3. **Assess verification.** Confirm tests were run against the current diff and
   actually exercise the approved acceptance criteria and critical journeys.
   Reject placeholder tests that merely string-match prose.
4. **Classify findings.** Separate blocking defects (correctness, regression,
   security, scope drift, missing verification) from optional suggestions. Give
   each finding a location, impact and observable fix condition.
5. **Return a clear outcome.**

## Outcomes

- **APPROVED**: acceptance criteria and required checks are satisfied, scope is
  clean, and no blocking finding remains. Approval covers only the reviewed
  change; commit and all later irreversible actions still require explicit
  human authorization.
- **CHANGES_REQUESTED**: fixable implementation or verification gaps remain.
  After edits, re-run affected checks and re-review before commit.
- **BLOCKED**: missing authorization, identity conflict, or an external blocker
  prevents a valid review. Report the exact gap instead of working around it.
