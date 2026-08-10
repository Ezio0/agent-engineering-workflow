# Core Workflow Stabilization — Test Design

> Status: Complete
> Date: 2026-07-27
> Related Spec: `docs/specs/core-workflow-stabilization.md`

## 1. Scope

Test Policy and Manifest loading, deterministic gate evaluation, Tier
classification, T3 incident audit, Candidate/Review/Receipt integrity,
bilingual structure, migration compatibility, executable fixtures, and CI
self-check behavior.

Out of scope: hosted platform APIs, network storage, deployment, push, merge,
and runtime-specific UI automation.

## 2. Test Pyramid

- Unit: pure schema, path, classification, validation, digest, and pairing
  behavior.
- Integration: temporary project trees and isolated Git repositories.
- End-to-end: public CLI against T1, T2, negative fixtures, and this repository.

## 3. Test Strategy

### Policy

- Valid bundled Policy loads.
- Unknown schema, missing keys, duplicate/unknown references, negative
  thresholds, and invalid deadlines fail closed.
- Engine modules contain no Tier threshold constants.

### Manifest

- Valid project-relative artifacts resolve.
- Missing artifacts, traversal, out-of-root symlinks, incompatible versions,
  and unknown artifact keys fail.
- Multiple legacy candidates produce ambiguity instead of mtime selection.

### Tier

- Current staged, unstaged, and untracked files participate in classification.
- Policy path matchers and thresholds drive suggestions.
- Equal/higher declaration passes.
- Lower declaration without authorized approval fails.
- T3 requires a qualifying incident rather than ordinal comparison and cannot
  be downgraded to a normal Tier after it is suggested.

### Gates

- T1 requires lean scope, acceptance criteria, critical journeys, test
  evidence boundary, review boundary, and commit boundary.
- Complete T2 passes.
- Missing, malformed, unsigned, or disconnected required artifacts fail.
- Stable check IDs appear in JSON.

### T3

- Incident inside deadline can omit follow-up temporarily.
- Overdue incident without Retro fails.
- Overdue completed incident with linked Retro/ADR/fix-forward passes.
- A Retro file without an incident record cannot create a T3 event.
- Empty incident lists, placeholder artifacts, failed tests, and unapproved or
  non-independent Review records fail.

### Candidate and Receipt

- Same index and evidence produce the same Candidate ID.
- Content, base, target list, or evidence change produces a new ID.
- A rename requires both its deleted source and added destination in targets.
- Candidate or Review payload tampering with a stale ID fails.
- Unauthorized reviewer roles, actors not assigned by Manifest, changed
  Manifests, and implementer self-review fail for T1–T3.
- Receipt rejects a committer actor not assigned by Manifest.
- Review for an old Candidate cannot authorize a new Candidate.
- Matching parent/tree produces a verified Receipt.
- Parent or tree mismatch fails.
- Commands never commit, push, merge, deploy, or delete.

### Bilingual validation

- Complete declared pair with ordered heading parity passes.
- Missing language, missing heading, changed level, and reordered heading fail.
- Legacy suffix pairs remain supported during migration.

### Compatibility

- Existing `gate-check.py` flags continue to work.
- `.workflow/tier` can seed migration.
- Ambiguous migration is dry-run and non-mutating.

## 4. Test Data

- `examples/minimal-t1/`: valid T1 fixture.
- `examples/full-t2/`: valid T2 fixture.
- `tests/fixtures/invalid/`: focused invalid manifests, Policies, incidents,
  bilingual pairs, signatures, and upstream references.
- Temporary Git repositories created per evidence test.

Fixtures use roles such as engineer, product manager, and technical reviewer.
They contain no personal names, private paths, or runtime Profile IDs.

## 5. Test Environments

- Local macOS development environment.
- GitHub Actions Ubuntu runner.
- Python versions declared in CI.
- Git repositories configured with local-only test author data.

No network access is required by the test suite.

## 6. Non-Functional Tests

- Path traversal and symlink escape tests.
- JSON report determinism.
- Large evidence hashing uses streaming reads.
- Normal repository check stays within the approved local performance budget.
- Static neutrality scan checks active content.
- `git diff --check` verifies repository hygiene.

## 7. Open Questions

None blocking.

## 8. References

- PRD: `docs/prd/core-workflow-stabilization.md`
- Spec: `docs/specs/core-workflow-stabilization.md`
- Impact: `docs/impact/core-workflow-stabilization.md`
- Implementation Plan:
  `docs/plans/2026-07-27-core-workflow-stabilization.md`
