# ADR-0006: Separate Artifact Review from Human Authority

> Status: Accepted by the human owner on 2026-08-12.

## Context

Sequential human sign-off makes the human owner perform routine quality
control. Removing all review would enable self-approval and silent scope
expansion. The workflow needs automation without conflating quality evidence
with authority.

## Options

1. Keep human approval at every artifact.
2. Let the author agent self-approve after checklist completion.
3. Use independent artifact review inside a pre-approved Authority Envelope,
   escalating only material choices and irreversible actions.

## Decision

Choose option 3. Treat an independent passing artifact-review record as the
routine transition gate. Keep product choices, authority expansion,
non-convergence, and irreversible actions at explicit human gates.

## Consequences

Routine defects can converge without human latency, and review evidence becomes
structured and replayable. Runtime actor identity still requires platform
attestation. A runtime unable to provide an independent reviewer must escalate.

## References

- `docs/prd/delivery-graph-orchestrator.md`
- `docs/specs/delivery-graph-orchestrator.md`
- `docs/impact/delivery-graph-orchestrator.md`
