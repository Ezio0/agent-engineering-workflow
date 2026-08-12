# Delivery Graph Orchestrator Implementation Plan

> Status: Approved by the instruction to implement the confirmed design.

## Summary

Deliver configuration, reducer, thin Skill, authoring-gate compatibility, and
tests in one Manifest-bounded T2 change.

## Phases

1. Establish documents, ADR, and exact targets.
2. Add policy and graph configuration.
3. Implement tests and deterministic reducer.
4. Create and validate the Skill.
5. Update authoring instructions and run full verification.

## Task Breakdown

- T-001: Define positive and negative reducer tests.
- T-002: Implement graph and policy validation.
- T-003: Implement verdict reduction and stable decision codes.
- T-004: Scaffold the Skill with `skill-creator` tooling.
- T-005: Update routine Gate language.
- T-006: Run repository and Skill checks and preserve evidence.

## Dependencies

T-001 depends on the approved Spec. T-002 and T-003 depend on T-001. T-004
depends on stable API names. T-005 depends on the final review protocol. T-006
depends on all implementation tasks.

## Risks and Mitigations

Policy drift is prevented by loading values from configuration. Self-review is
rejected by engine checks. Infinite loops stop at configured limits and digest
non-progress. Existing human review remains a compatible fallback.

## Rollout

Adopt first in this repository. The new path is opt-in through an Authority
Envelope; projects without one continue to use existing human gates.

## Verification

Run focused unit/integration tests, full pytest, workflow checks, strict
bilingual lint, content-neutrality scanning, Git whitespace checks, and the
`skill-creator` quick validator.

## Review Boundary

The implementation task cannot serve as independent Technical reviewer.
Candidate approval must bind the exact staged tree and evidence.

The initial independent review returned `CHANGES_REQUESTED`. Repair work adds
target-envelope enforcement, canonical identity checks, closed protocol
vocabulary, Graph/Policy safety cross-validation, decision input digests,
correct terminal completion, and complete reducer/CLI branch tests. The repaired
tree must be restaged, verified, packaged as a new Candidate, and reviewed
independently again.

The replacement review also returned `CHANGES_REQUESTED` for current-node
authority validation and malformed revision invariants. The next repair cycle
adds fail-closed tests and implementation for both, then repeats full
verification, Candidate generation, and independent review.

The following review identified unchanged revised content advancing on PASS.
The final repair moves non-progress detection ahead of PASS/REVISE reduction,
adds the missing regression, and repeats all verification and review gates.

The subsequent review found over-budget state accepted on PASS. The next repair
makes revision upper bounds a validation invariant and tests below/at/above the
budget independently of verdict routing before repeating the gates.

## Commit Boundary

No commit, push, merge, deployment, release, or external message is authorized
by this plan. The repository owner remains the Authorized committer.

## References

- `docs/prd/delivery-graph-orchestrator.md`
- `docs/specs/delivery-graph-orchestrator.md`
- `docs/test-plans/delivery-graph-orchestrator.md`
