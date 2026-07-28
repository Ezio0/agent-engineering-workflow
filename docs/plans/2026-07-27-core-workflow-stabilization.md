# Core Workflow Stabilization — Implementation Plan

> Status: Complete
> Date: 2026-07-27
> Approved design: `docs/specs/core-workflow-stabilization.md`

## 1. Summary

Implement the approved stabilization design in independently verifiable waves.
Each wave leaves the old public command usable until the replacement has equal
or better test coverage.

## 2. Phases

### Phase A: Foundation

- Add versioned JSON Policy.
- Add typed result, Policy, and Manifest loaders.
- Add project-root path safety.
- Add stable text and JSON validation reports.

### Phase B: Deterministic gates

- Validate T0–T3 from Policy and Manifest.
- Replace modification-time artifact selection.
- Classify current staged, unstaged, and untracked work.
- Require approval for Tier downgrade.
- Audit T3 from incident records.

### Phase C: Review evidence

- Generate Candidate records from the staged Git tree.
- Generate detached Review Decision fixtures.
- Verify commit parent/tree and generate Commit Receipt.

### Phase D: Repository convergence

- Repair bilingual structural validation.
- Add executable T1 and T2 fixtures.
- Add repository Manifest and meaningful CI.
- Keep `gate-check.py` as a compatibility wrapper.

### Phase E: Content and platform separation

- Rewrite Stage 6–8 around Candidate, Review, Commit, Receipt.
- Rewrite T3 guidance around incident records.
- Move runtime mechanics to `docs/platforms/`.
- Replace personal or fictional actors with roles.

### Phase F: Version and duplication cleanup

- Select and publish one workflow version.
- Align README, Quickstart, Changelog, Skills, examples, and active indexes.
- Mark conflicting historical material superseded.
- Remove duplicated executable Tier definitions.

## 3. Task Breakdown

1. Write unit and integration tests before each engine behavior.
2. Implement data loaders and result types.
3. Implement gate checks and classification.
4. Implement evidence lifecycle.
5. Migrate wrappers, examples, repository config, and CI.
6. Update active documentation and platform mappings.
7. Run full tests, fixture checks, lint, neutrality scan, and repository
   self-check.

## 4. Dependencies

- Python 3.11 or newer.
- Git CLI for classification and evidence operations.
- No third-party runtime dependency.
- Pytest remains a development/test dependency already used by the project.

## 5. Risks and Mitigations

- Compatibility regressions: preserve old CLI tests and wrapper behavior.
- Scope growth: implement P0 before content-wide P1/P2 edits.
- False-positive neutrality findings: keep reviewed exemptions in Policy data.
- Candidate Git edge cases: use isolated temporary repositories in tests.
- Documentation drift: CI checks policy, fixtures, and active references.

## 6. Rollout Strategy

Land foundation and compatibility behavior together. Enable new fixture checks
before making the repository Manifest authoritative. Retire the old bilingual
workflow only after the combined CI workflow passes locally.

## 7. Verification Plan

The authoritative test design is:
`docs/test-plans/core-workflow-stabilization.md`.

Every phase requires:

- focused unit tests
- relevant integration tests
- existing regression suite
- `git diff --check`

The final phase also requires all public CLI fixture commands and the repository
self-check.

## 8. Open Questions

None blocking. Initial Policy values are configuration and will be encoded in a
reviewable JSON file with tests.

## 9. References

- PRD: `docs/prd/core-workflow-stabilization.md`
- Spec: `docs/specs/core-workflow-stabilization.md`
- Impact: `docs/impact/core-workflow-stabilization.md`
- ADR-0001: `docs/adr/0001-manifest-driven-workflow-validation.md`
- ADR-0002: `docs/adr/0002-candidate-tree-review-anchor.md`

## 10. History

- 2026-07-27: Created after Design Gate approval.
