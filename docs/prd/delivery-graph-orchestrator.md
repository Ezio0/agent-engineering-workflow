# Delivery Graph Orchestrator

> Status: Approved in principle by the human owner on 2026-08-12.
> Positioning: `docs/roadmap/delivery-graph-orchestrator.md`

## §1 Product Background

T2 documents currently use sequential human sign-off. The workflow needs a
bounded automation lane that turns routine review into an independent,
evidence-backed author/reviewer loop while preserving human decision authority.

## §2 Target Users

The primary user is the human owner. Supporting users are coordinator agents,
artifact-author agents, independent product and technical reviewer agents, and
authorized committers.

## §3 User Stories

- US-1: As a human owner, I authorize goal, non-goals, target boundary, and
  escalation conditions once.
- US-2: As a coordinator, I route each artifact through author, validation,
  independent review, and reduction nodes.
- US-3: As a reviewer, I return structured evidence and a deterministic verdict.
- US-4: As a human owner, I receive only material exceptions and irreversible
  action requests.

## §3.x Critical User Journeys

1. Create an Authority Envelope, generate PRD, repair routine findings, pass
   independent review, and advance to Spec without human interruption.
2. Detect a proposed non-goal change and escalate before changing the artifact.
3. Exhaust the configured revision budget and stop with all findings preserved.
4. Complete all document nodes and stop before implementation or commit when
   the corresponding authority is absent.

## §4 Functional Requirements

- FR-1: Load graph nodes, transitions, loop limits, and escalation categories
  from configuration.
- FR-2: Validate Authority Envelope, state, and review verdict records.
- FR-3: Require distinct author and reviewer identities for automatic passage.
- FR-4: Reduce `PASS`, `REVISE`, `ESCALATE`, and `BLOCKED` deterministically.
- FR-5: Reject PASS when blocking findings, unresolved findings, or scope change
  are present.
- FR-6: Detect non-progress and revision-budget exhaustion.
- FR-7: Preserve human authority for material and irreversible decisions.

## §5 Non-Functional Requirements

- Offline and standard-library-only validation.
- Deterministic JSON output for identical inputs.
- Configuration-driven policy values and graph structure.
- No user identity, path, threshold, or platform value in engine logic.
- Fail closed on malformed or unknown graph state.

## §6 Data Migration

No business-data migration is required. Existing unsigned document gates remain
valid; projects opt into automation by creating an Authority Envelope and graph
state. Missing records never imply approval.

## §7 Data Observability

Each transition emits a local decision object containing node, artifact,
verdict, reason code, revision number, and next node. Prompt bodies and artifact
contents are excluded.

## §8 Frontend Changes

No graphical UI is required. Human-facing output is concise CLI text plus
machine-readable JSON. Escalation output names the exact decision and evidence
needed from the human owner.

## §9 Risks

- Reviewer collusion or self-review: require distinct identities.
- Endless repair loops: enforce configured budgets and progress fingerprints.
- Silent scope expansion: compare declared change categories with the envelope.
- False confidence from prose-only checks: require deterministic validation
  before independent review.

## §10 Non-Goals

- Do not build a persistent distributed scheduler.
- Do not auto-commit, push, merge, deploy, release, or send external messages.
- Do not let an author approve its own artifact.
- Do not infer product choices outside the Authority Envelope.
- Do not replace final Candidate review.

## §11 Acceptance Criteria

- [x] Valid PASS advances to the configured successor.
- [x] Blocking findings convert PASS to a failure.
- [x] Routine REVISE loops within the configured limit.
- [x] Scope change, authority expansion, reviewer conflict, and exhausted loops
  return human escalation.
- [x] Author and reviewer canonical identity equality is rejected.
- [x] Reviewed targets are non-empty, project-relative, and bounded by the
  Authority Envelope.
- [x] Decisions bind node, verdict, and canonical input-record digests.
- [x] Skill structure validation and repository verification pass.

## §12 Observability Requirements

Decisions contain stable codes, current node, input verdict, and record digests,
never prompts, credentials, absolute home paths, or document bodies. Unit tests
cover every reducer branch and integration tests cover CLI PASS, REVISE,
ESCALATE, BLOCKED, COMPLETE, and invalid-input outputs.

## §13 References

- `config/workflow-policy.json`
- `docs/workflow/core-lifecycle.md`
- `docs/adr/0006-artifact-review-authority-separation.md`
- Human-owner design confirmation from 2026-08-12
