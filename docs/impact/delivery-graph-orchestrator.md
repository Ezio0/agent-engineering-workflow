# Delivery Graph Orchestrator — Impact Analysis

## Scope of Change

Add one orchestration Skill, one graph configuration, a deterministic artifact
review reducer, tests, and narrow updates to project and authoring instructions.

## Affected Modules

- `config/`: owns review policy and graph data.
- `core/`: validates records and reduces verdicts.
- `skills/`: adds orchestration and teaches authoring Skills to accept a valid
  independent artifact review record instead of human-only routine sign-off.
- `AGENTS.md`: replaces per-artifact human confirmation with exception-based
  human gates after an approved Authority Envelope.

## Data and Compatibility

Existing projects remain fail-closed because automatic progression requires
new explicit records. Existing human sign-off remains acceptable. No stored
business data or historical evidence is rewritten.

## Authority and Safety

The change narrows interruptions but does not widen mutation authority.
Material scope changes and irreversible actions remain human-controlled.
Candidate review independence remains unchanged.

## Operational Impact

Validation is local, read-only, deterministic, and standard-library-only.
Agent orchestration depends on the runtime's ability to create an independent
review actor; unavailable independence causes escalation rather than fallback
to self-review.

Graph nodes now declare terminal and human-authority semantics explicitly.
Policy and Graph declarations are cross-validated, protocol vocabulary is
closed, and reviewed targets are bound to the approved allowlist. These checks
add deterministic validation only; they do not introduce network or runtime
dependencies.

## Independent Review Follow-up

The first exact-tree Candidate review requested changes for target binding,
canonical reviewer identity, closed policy vocabulary, decision audit binding,
terminal reduction, and missing branch evidence. The implementation and test
suite were revised for each finding. Because those edits change the staged
tree, the earlier Candidate and its decision are obsolete; a replacement
Candidate requires a fresh independent review.

A subsequent replacement-Candidate review found that only successor authority
was checked and that malformed revision values could weaken convergence
evidence. The reducer now verifies current-node authority before reduction,
rejects artifact review of human-required nodes, and enforces non-boolean
revision/budget values plus revision/prior-digest consistency. That Candidate is
also obsolete and must not be approved by reference.

The next Candidate review found that equal revision digests were rejected only
for REVISE, allowing an unchanged artifact to advance on PASS. Non-progress is
now checked before both passing and revision transitions, with a direct PASS
regression test. That Candidate is obsolete as well.

The following review found that a forged revision above the configured budget
could still advance on PASS. State validation now rejects any over-budget
revision for every verdict, while preserving the explicit boundary rule that a
revision exactly at budget may PASS but may not REVISE again. That Candidate is
obsolete.

## Breaking Changes

None for existing manifests. Teams relying on prose that says every document
requires a human signature will see new policy-compliant automated review as an
additional valid path.

## ADR Decision

ADR-0006 records the architectural distinction between artifact quality and
human authority because that boundary changes the lifecycle model.
