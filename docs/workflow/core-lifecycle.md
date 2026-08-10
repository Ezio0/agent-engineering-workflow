# Platform-Neutral Core Lifecycle

> Status: Canonical
> Policy: `config/workflow-policy.json`
> Version: 3.1.0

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
approval role, and approval time in the project Manifest. Validation recomputes
the current worktree classification and rejects a Manifest whose recorded
suggestion is lower than that live result.

Every Policy-required role must map to a concrete actor identity in the
Manifest. Placeholder role assignments do not pass validation.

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
   test-evidence hashes, declared Tier, implementer identity, and Candidate ID.
5. Stop before `git commit`.

The staged paths and declared Target Files must match exactly. Any content,
base, target, identity, Tier, Manifest content, role assignment, or evidence
change creates a new Candidate ID. Consumers recompute the canonical Candidate
ID and verify the Manifest binding before trusting the record.

Renames are evaluated without rename collapsing: both the deleted source path
and added destination path must appear in Target Files. This prevents a rename
from hiding an undeclared source deletion.

## 5. Review

The Technical reviewer evaluates the Candidate ID, target boundary, acceptance
evidence, tests, deviations, and open issues.

The detached Review Decision records the reviewer role and actor identity. The
role must be allowed by Policy, the actor must exactly match the current
Manifest assignment, and the reviewer identity must differ from the implementer
when independent Review is required. The decision is one of:

- `APPROVED`
- `CHANGES_REQUESTED`
- `BLOCKED`

Approval authorizes only the referenced Candidate ID. It does not authorize a
different diff, push, merge, deployment, or unrelated change.

The Review Decision has its own canonical Review ID. Receipt verification
recomputes both record IDs before accepting the approval.

## 6. Commit and Receipt

After approval, the Authorized committer performs the commit. The workflow
engine does not commit.

Receipt verification proves:

- Review outcome is `APPROVED`.
- Review references the Candidate ID.
- Candidate and Review payload IDs are canonical and match Policy.
- Candidate, Review, reviewer, and committer match the same Manifest binding.
- Reviewer role and independence satisfy the Candidate Tier.
- Commit parent equals the Candidate base.
- Commit tree equals the Candidate tree.

The detached Commit Receipt records the final commit SHA without creating a
self-referential commit.

Manifest actor IDs are evidence claims, not cryptographic authentication. A
platform or CI identity provider must authenticate the caller when identity
proof is required.

## 7. T3 Incident Follow-Up

T3 begins with `.workflow/incidents/<incident-id>.json`, not with a Retro file.
Once the Manifest suggests T3, the task cannot be downgraded to T0, T1, or T2.
The record contains impact, eligibility, roles, deadline, and explicit links to
separate test-evidence and Review JSON records. Tests must have passing outcomes,
the independent Review must be approved, and all three records must be declared
in the Manifest. An empty incident list or an overdue incident with no linked
Retro fails validation.

## 8. Platform Boundary

Platform mappings may define:

- how roles map to runtime capabilities
- how approval is captured
- where detached evidence is retained
- which operations the runtime cannot perform

They may not redefine Tier requirements, lifecycle transitions, or the
review-before-commit boundary.

See `docs/platforms/`.
