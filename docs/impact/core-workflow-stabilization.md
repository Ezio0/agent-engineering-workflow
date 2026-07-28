# Core Workflow Stabilization — Impact Analysis

> **Status**: Approved
> **Created**: 2026-07-27
> **Related PRD**: `docs/prd/core-workflow-stabilization.md`
> **Related Spec**: `docs/specs/core-workflow-stabilization.md`

## 1. Executive Summary

This is a repository-wide stabilization change with intentional compatibility
support. It affects validation architecture, workflow state definitions,
examples, tests, CI, and active guidance. It does not change external services,
production data, deployment systems, repository ownership, or Git history.

The largest behavioral change is that passing validation will require an
explicit `.workflow/manifest.json`. Legacy discovery remains available only
through a migration command and compatibility wrapper.

## 2. Affected Components

### New components

- `config/workflow-policy.json`
- `core/workflow_policy.py`
- `core/workflow_manifest.py`
- `core/workflow_validation.py`
- `core/workflow_evidence.py`
- `core/bilingual_validation.py`
- `core/workflow_types.py`
- `scripts/check_workflow.py`
- `.github/workflows/workflow-ci.yml`
- `.workflow/manifest.json`
- `.workflow/incidents/`
- `docs/platforms/`
- `tests/unit/`, `tests/integration/`, and negative fixtures

### Modified components

- `scripts/gate-check.py`: compatibility wrapper instead of policy owner.
- `scripts/bilingual_lint.py`: wrapper over corrected pair validation.
- `scripts/retro-check.py`: read durable release/incident records rather than
  treating existing Retro files as the registry.
- Stage 6, 7, and 8 documentation and templates: candidate/review/receipt
  lifecycle.
- Stage 9 and 11 documentation: incident-first T3 follow-up.
- Stage 0–4 and Quickstart content: canonical Tier links and manifest use.
- Skills: remove duplicated Tier rules and personal/runtime-specific policy.
- Examples: replace README-only T2 with executable artifacts.
- README and changelog: one current version and accurate CI/self-check claims.
- `.workflow/tier`: retained temporarily but superseded by the manifest.

## 3. Documentation Impact

Active documentation will be classified before editing:

- **Normative core**: contains universal states, roles, gates, and invariants.
- **Platform mapping**: contains Hermes, Codex, Claude Code, or OpenClaw
  mechanics for the same core concepts.
- **Historical**: preserved, marked superseded when it conflicts with the new
  model, and excluded from active validation.

Personal or fictional names are replaced with role/context descriptions such
as engineer, product manager, engineering lead, human owner, or technical
reviewer. Personal profile identifiers and private home-directory paths are
removed from active content. LICENSE attribution and factual repository
ownership remain.

The content-neutrality scan covers active:

- root documentation
- `docs/`
- `skills/`
- `examples/`
- `scripts/`
- `tests/`
- workflow configuration

Reviewed exemptions will be stored as data with a reason, not embedded as
scattered code conditions.

## 4. Runtime and User Impact

### Existing adopters

Existing commands continue during a compatibility window:

```text
python3 scripts/gate-check.py ...
```

They receive a migration message. Projects with a unique legacy artifact per
required gate can generate a proposed manifest. Ambiguous projects must select
the intended artifact explicitly.

### New adopters

New projects start with:

- `.workflow/manifest.json`
- a declared policy version
- exact artifact paths
- a role-based Tier decision

They use `scripts/check_workflow.py`.

### Reviewers and committers

Reviewers approve a candidate ID before commit. Authorized committers still
perform the commit through their normal tool. The workflow helper verifies but
does not execute that action.

### Platform users

Hermes and other runtime users receive separate mapping documents. No runtime
becomes a prerequisite for using the core validator.

## 5. Data and Migration Impact

### New tracked data

- Project manifest
- T3 incident records
- Policy configuration
- Optional declared artifact-pair metadata

### Detached evidence

Candidate Packages, Review Decisions, and Commit Receipts default to
`.git/workflow-evidence/` so a receipt can describe a commit without changing
that commit. CI exports the same evidence as a build artifact.

### No destructive migration

- Existing documents remain in place.
- `.workflow/tier` is read but no longer authoritative after manifest creation.
- No Git history is rewritten.
- No existing Retro is deleted.
- Migration is dry-run by default until an explicit output action is requested.

## 6. Compatibility and Breaking Changes

### Intentional breaking behavior

- A current project with no manifest fails closed after the compatibility
  window.
- Ambiguous artifact discovery no longer selects the newest file.
- An unapproved Tier downgrade fails.
- A T3 incident with an overdue missing Retro fails.
- A Review Decision tied to an older candidate cannot authorize a changed
  index.
- Bilingual heading reorder/mismatch becomes detectable and blocking in CI.

### Compatibility behavior

- Existing CLI flags map to the new API.
- Existing legacy directory names remain readable.
- Existing `.workflow/tier` can seed migration.
- Historical documents remain browseable.
- Text output remains available; new stable JSON is additive.

## 7. Test Impact

Tests will be reorganized without losing current coverage:

- Existing `tests/test_gate_check.py` cases are migrated to focused unit and
  integration suites.
- New tests cover policy schema, manifest safety, deterministic artifact
  selection, current-work classification, downgrade approval, T3 missing
  Retro, candidate invalidation, commit tree mismatch, JSON reports, and
  compatibility behavior.
- Bilingual tests include deliberate pair and ordered-heading failures.
- T1 and T2 fixtures are executed with the public CLI.
- Repository self-check is executed in CI.

Tests that need Git create isolated temporary repositories and configure local
test identities. They do not use the user's global Git configuration.

## 8. Operational Impact

- CI time increases modestly because unit, integration, and fixture checks are
  added.
- Core checks remain offline and standard-library only.
- CI gets stable check IDs and JSON reports suitable for annotations.
- No database, network service, secret, port, or deployment configuration is
  introduced.
- Evidence artifacts require a retention policy in each platform mapping; the
  core only defines their format.

## 9. Security and Privacy Impact

Positive changes:

- out-of-root paths and symlinks are rejected
- shell interpolation is removed
- reports redact absolute roots
- active content no longer publishes private profile/path conventions
- approvals are expressed by role

Residual risks:

- test evidence may itself contain secrets; documentation must tell users to
  sanitize supplied evidence
- detached local evidence is not automatically shared; platform retention must
  be configured
- a compromised Git repository can still forge local records, so platform
  signatures remain a mapping-level hardening option

## 10. Rollout and Rollback

Rollout is staged:

1. Add policy, engine, schemas, tests, and compatibility wrapper.
2. Add executable fixtures and CI.
3. Migrate this repository and make self-check pass.
4. Update Stage 6–8 and T3 active guidance.
5. Separate platform mappings and clean active personal content.
6. Converge version claims and deprecate legacy discovery.

Rollback keeps the old wrapper interface available. If a new engine release
must be disabled, the previous policy and wrapper behavior can be restored in
a new commit; generated manifests and evidence remain non-destructive.

## 11. ADR Determination

ADRs are required because two decisions alter long-lived architecture and
cannot be inferred from implementation details:

- ADR-0001: explicit manifest plus versioned policy as the source of truth.
- ADR-0002: staged candidate tree as the pre-commit review anchor, with a
  detached Commit Receipt.

Both remain proposed until the Design Gate is approved.

## 12. Approval

Status: Approved with the Technical Specification on 2026-07-27.
