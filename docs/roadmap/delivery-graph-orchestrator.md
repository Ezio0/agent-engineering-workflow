# Delivery Graph Orchestrator Positioning

> Status: Approved in the human-owner conversation on 2026-08-12.

## Problem

The current T2 lifecycle asks the human owner to inspect and approve every
document transition. Routine omissions and traceability defects therefore
consume human attention even when an independent agent can find, explain, and
verify the correction deterministically.

## User

The primary user is a human owner who wants agents to deliver a bounded feature
without becoming the document-review bottleneck. Product and technical
reviewers remain independent actors, and the authorized committer retains the
irreversible-action boundary.

## Value

Authorize the delivery intent once, let author and reviewer agents converge on
each artifact inside that authority envelope, and interrupt the human only for
material choices, authority expansion, non-convergence, or irreversible action.

## Differentiation

The product does not equate automation with self-approval. It separates
artifact quality from human authority, records structured findings, prevents
the author from acting as reviewer, and makes every automatic transition
replayable from configuration and evidence.

## Success

- Routine Positioning, PRD, Spec, Plan, and Test Plan defects converge without
  human intervention.
- Every automatic transition has a passing deterministic check and an
  independent review verdict.
- Scope or authority expansion always escalates.
- Commit, push, merge, deployment, release, and external messages remain
  independently authorized.

## Anti-Positioning

This is not a general agent runtime, an unrestricted autonomous developer, or a
mechanism for an implementer to approve its own output. It does not infer new
product scope and does not weaken Candidate review or commit authority.
