# Platform-Neutral Core Lifecycle

> Status: Canonical
> Policy: `config/workflow-policy.json` (version 4.0.0)
> Lifecycle version: 4.0.0
> Chinese version: [core-lifecycle-zh.md](core-lifecycle-zh.md)

Version 4.0.0 turns the workflow into a lean standards library. Candidate and
Commit Receipt are optional evidence tools; artifact-gate automation through a
delivery graph is archived. Tier gates, independent review and explicit
authorization of irreversible actions remain mandatory.

## 1. Roles

The core workflow uses roles, never a person's name or runtime Profile ID:

- **Human owner**: approves product scope, exceptional Tier decisions and every irreversible action.
- **Product reviewer**: approves user value and acceptance criteria.
- **Technical reviewer**: independently reviews technical evidence.
- **Authorized committer**: performs a commit after explicit authorization.
- **Coordinator agent**: routes tasks and assembles evidence.
- **Worker agent**: implements a bounded task without extending its authority.

One person or system may hold multiple roles only when the selected Policy
allows it. Implementation and independent review must remain separate when the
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

## 3. Delivery Flow

```text
DRAFT
  → GATES_APPROVED
  → IMPLEMENTING
  → VERIFIED
  → REVIEW_APPROVED
  → COMMITTED        (only after explicit authorization)
  → RETRO_COMPLETE   (T2 and T3)
```

`CHANGES_REQUESTED` returns to `IMPLEMENTING` and invalidates the previous
approval. `BLOCKED` preserves evidence and requires an explicit unblock
decision.

Document gates (Positioning, PRD, Spec, Plan, Test Plan) pass by human sign-off
or by an independent reviewer's PASS. Replacing a human gate with automated
review requires the human owner's explicit approval.

## 4. Implementation and Verification

Implementation follows the approved scope, Plan and Test Plan:

1. Change only the declared Target Files.
2. Write or update tests before the behavior they cover.
3. Run the checks required by the Tier and the project, and keep their results.
4. Stop before any irreversible action.

## 5. Review

The Technical reviewer evaluates the target boundary, acceptance evidence,
tests, deviations, and open issues. The reviewer must differ from the
implementer when Policy requires independent review; author self-review is not
a fallback. The decision is one of:

- `APPROVED`
- `CHANGES_REQUESTED`
- `BLOCKED`

Approval covers only the reviewed change. It never authorizes push, merge,
deployment, release, external messages, or an unrelated change.

## 6. Irreversible Actions

Commit, push, merge, deployment, release and external communication each require
explicit authorization from the human owner. Passing tests or an approved review
is not authorization. The workflow engine never performs these actions.

Each supported coding tool should enforce the shared irreversible-command list
deterministically (for example through a pre-tool hook), so that the boundary
does not depend on instructions alone.

## 7. Optional Candidate and Commit Receipt

Projects that need tamper-evident commit evidence may use the Candidate tools in
`scripts/check_workflow.py`:

- `candidate` binds the staged Git tree, base commit, Target Files, test
  evidence, Tier and Manifest hash into a canonical Candidate ID;
- `review` records a Review Decision for that Candidate ID;
- `receipt` verifies that the final commit tree and parent match the approved
  Candidate.

When a project adopts these tools, approval is scoped to one Candidate ID and
any later change requires a new Candidate. Actor IDs in the Manifest are
evidence claims, not cryptographic authentication.

## 8. T3 Incident Follow-Up

T3 begins with `.workflow/incidents/<incident-id>.json`, not with a Retro file.
Once the Manifest suggests T3, the task cannot be downgraded to T0, T1, or T2.
The record contains impact, eligibility, roles, deadline, and explicit links to
separate test-evidence and Review JSON records. Tests must have passing outcomes,
the independent Review must be approved, and all three records must be declared
in the Manifest. An empty incident list or an overdue incident with no linked
Retro fails validation.

## 9. Platform Boundary

Platform mappings may define:

- how a tool loads the shared skills, reviewer agents and rules
- how roles map to runtime capabilities
- how approval is captured
- how the irreversible-command guard is connected

They may not redefine Tier requirements, lifecycle transitions, or the
authorization boundary. See `docs/platforms/`.

## 10. Archived Mechanisms

Artifact-gate automation through a delivery graph (Authority Envelope,
deterministic reducer, `orchestrate-delivery-graph`) was archived in 4.0.0. Its
code, configuration and tests remain under `core/legacy/`, `config/archive/`,
`skills/archive/` and `tests/legacy/` for reference.
