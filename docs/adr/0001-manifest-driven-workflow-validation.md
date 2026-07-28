# ADR-0001: Manifest-Driven Workflow Validation

> Status: accepted
> Date: 2026-07-27
> Decision owner: Project maintainers

## Context

The current validator embeds Tier definitions and thresholds in Python, finds
documents by directory convention, and chooses the most recently modified
candidate. Documentation and Skills repeat related rules independently.

This makes validation non-deterministic, allows content drift, and mixes data
values with engine logic. A project with multiple versions or translations can
pass against an unintended document.

## Options Considered

### Option A: Keep convention discovery and tighten filename rules

This has the smallest migration cost, but filenames still cannot express the
active task, an approved Tier downgrade, incident state, or a deliberate
language pair. It also keeps policy fragmented.

### Option B: Use a project manifest but keep Tier rules in Python

Artifact selection becomes deterministic, but thresholds and obligations
remain business data embedded in code. Documentation and engine drift remains
likely.

### Option C: Use an explicit manifest and versioned policy

The manifest identifies project state and artifacts. The policy defines Tier
requirements and classification inputs. Engine code only evaluates validated
data.

## Decision

Adopt Option C: `.workflow/manifest.json` plus a versioned JSON workflow policy
are the authoritative inputs to validation.

## Rationale

- Explicit selection is deterministic and auditable.
- JSON is supported by the Python standard library and can be emitted
  canonically.
- Policy values can evolve without editing universal algorithms.
- Stable schemas enable CI output and migration tooling.
- The model supports incidents, approvals, and platform mappings without
  inferring state from prose or modification time.

## Consequences

Positive:

- Documentation, Skills, fixtures, and CI can be checked against one policy.
- Projects declare exact artifacts and Tier decisions.
- Missing state fails closed with actionable diagnostics.
- Personal and environment-specific data stays outside engine logic.

Negative:

- Existing projects need a manifest migration.
- Policy/schema compatibility must be maintained.
- Maintainers must review policy changes as product behavior changes.

Risks and mitigations:

- A stale manifest could point to an old artifact. Validators check file
  existence, upstream consistency, policy compatibility, and task identity.
- Hand-edited JSON may be invalid. The CLI provides validation and migration
  diagnostics.
- Two sources may coexist during migration. Once a manifest exists it wins;
  legacy discovery cannot override it.

## References

- Spec §4.2–4.5: `docs/specs/core-workflow-stabilization.md`
- PRD FR-3 and FR-4: `docs/prd/core-workflow-stabilization.md`
- Related ADR: `docs/adr/0002-candidate-tree-review-anchor.md`

## Approval

Status: Accepted at the Design Gate on 2026-07-27.
