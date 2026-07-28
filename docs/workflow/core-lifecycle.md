# Platform-Neutral Core Lifecycle

> Status: Canonical
> Policy: `config/workflow-policy.json`
> Version: 3.0.0

## 1. Roles

The core workflow uses roles, never a person's name or runtime Profile ID:

- **Human owner**: approves product scope and exceptional Tier decisions.
- **Product reviewer**: approves user value and acceptance criteria.
- **Technical reviewer**: independently reviews technical evidence.
- **Authorized committer**: performs the irreversible commit action.
- **Coordinator agent**: routes tasks and assembles evidence.
- **Worker agent**: implements a bounded task without extending its authority.

One person or system may hold multiple roles only when the selected Policy
allows it. Implementation and independent Review must remain separate when the
Policy requires separation.

## 2. Canonical Tier Contract

Executable requirements live only in `config/workflow-policy.json`.

| Tier | Purpose | Minimum workflow |
|---|---|---|
| T0 | Direct, bounded maintenance | Registration → change → tests → review boundary → commit boundary |
| T1 | Small feature or single-module change | Lean scope + acceptance criteria + critical journeys → implementation/test → review → commit |
| T2 | Cross-module, interface, schema, or large change | Positioning → PRD → Spec → Plan → Test Plan → implementation/test → review → commit → Retro |
| T3 | Qualifying production emergency | Incident record → focused fix/tests → independent approval → commit → deadline-bound Retro/ADR/fix-forward |

Automatic classification is advisory. A downgrade must contain a reason,
approval role, and approval time in the project Manifest.

## 3. Delivery State Machine

```text
DRAFT
  → GATES_APPROVED
  → IMPLEMENTING
  → CANDIDATE_CREATED
  → REVIEW_APPROVED
  → COMMITTED
  → RECEIPT_VERIFIED
  → RETRO_COMPLETE
```

`CHANGES_REQUESTED` returns to `IMPLEMENTING` and invalidates the previous
Candidate approval. `BLOCKED` preserves evidence and requires an explicit
unblock decision.

## 4. Implementation and Candidate

Implementation follows the approved Plan and Test Plan. Before commit:

1. Stage only declared Target Files.
2. Run the required tests and retain sanitized evidence.
3. Generate a Candidate Package from the staged Git tree.
4. Record the base commit, tree object ID, binary patch SHA-256, target files,
   test-evidence hashes, and Candidate ID.
5. Stop before `git commit`.

Any content, base, target, or evidence change creates a new Candidate ID.

## 5. Review

The Technical reviewer evaluates the Candidate ID, target boundary, acceptance
evidence, tests, deviations, and open issues.

The detached Review Decision is one of:

- `APPROVED`
- `CHANGES_REQUESTED`
- `BLOCKED`

Approval authorizes only the referenced Candidate ID. It does not authorize a
different diff, push, merge, deployment, or unrelated change.

## 6. Commit and Receipt

After approval, the Authorized committer performs the commit. The workflow
engine does not commit.

Receipt verification proves:

- Review outcome is `APPROVED`.
- Review references the Candidate ID.
- Commit parent equals the Candidate base.
- Commit tree equals the Candidate tree.

The detached Commit Receipt records the final commit SHA without creating a
self-referential commit.

## 7. T3 Incident Follow-Up

T3 begins with `.workflow/incidents/<incident-id>.json`, not with a Retro file.
The record contains impact, eligibility, roles, deadline, and linked follow-up
artifacts. An overdue incident with no linked Retro fails validation.

## 8. Platform Boundary

Platform mappings may define:

- how roles map to runtime capabilities
- how approval is captured
- where detached evidence is retained
- which operations the runtime cannot perform

They may not redefine Tier requirements, lifecycle transitions, or the
review-before-commit boundary.

See `docs/platforms/`.
