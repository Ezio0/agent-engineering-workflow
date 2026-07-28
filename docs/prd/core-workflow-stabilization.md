# Core Workflow Stabilization

> **Status**: Approved
> **Owner**: Project maintainers
> **Created**: 2026-07-27
> **Gate**: Requirements approval required before technical design

## §1 Product Background

Agent Engineering Workflow aims to turn workflow knowledge into enforceable
constraints rather than advisory prose. The repository now contains a
substantial handbook, reusable skills, templates, gate scripts, examples, and
governance guidance.

The product has reached a stabilization point. Its core ideas are valuable,
but several independently evolved representations disagree:

- Stage 6 requires a commit before producing the Task Report, Stage 7 requires
  that commit SHA for review, and Stage 8 says commit happens only after review.
- T1 requirements differ between the Quickstart, launch skill, test-plan skill,
  and gate implementation.
- Universal guidance includes personal names, profile identifiers, absolute
  paths, and environment-specific operating details.
- The repository advertises a runnable T2 path and self-dogfooding, but neither
  currently passes end to end.
- CI does not enforce the repository's stated workflow invariants.

The next release therefore focuses on convergence and execution reliability,
not additional stages or new workflow features.

## §2 Target Users

### Primary user

An engineer, product manager, or engineering lead who uses one or more AI
agents to deliver software and needs a predictable path from idea to reviewed
commit.

### Secondary users

- A human owner responsible for approvals and irreversible actions.
- A coordinator agent that routes work and assembles evidence.
- Worker agents that implement bounded tasks.
- Maintainers adapting the workflow to Hermes, Codex, Claude Code, OpenClaw,
  or another agent runtime.

The core workflow must not depend on a named person, company, city, local
profile name, home-directory path, or private operating preference.

## §3 User Stories

### US-1: Select the correct workflow lane

As a project contributor, I want one authoritative Tier definition so that the
same task is not classified differently by documentation, skills, and tools.

Acceptance criteria:

- [x] T0, T1, T2, and T3 each have one canonical definition.
- [x] Required artifacts, approvals, tests, and post-delivery obligations are
      explicit for every Tier.
- [x] Automatic classification is advisory; a declared downgrade is recorded
      and explicitly approved.

### US-2: Review before commit without a circular dependency

As a human reviewer, I want to review an immutable candidate package before
commit so that the approved content is exactly what becomes the final commit.

Acceptance criteria:

- [x] Implementation produces a candidate package with a stable digest.
- [x] Review refers to the candidate digest, not a future commit SHA.
- [x] Commit occurs only after an APPROVED review.
- [x] A Commit Receipt records the final SHA and proves it matches the approved
      candidate.

### US-3: Run a complete T2 example

As a new adopter, I want a real T2 fixture that passes every required gate so
that I can learn the workflow from an executable example.

Acceptance criteria:

- [x] The fixture contains all required T2 artifacts.
- [x] The fixture passes the same validator used by real projects.
- [x] CI runs the fixture on every relevant change.

### US-4: Read platform-neutral guidance

As an adopter, I want universal roles and examples so that the handbook applies
to my team without exposing or teaching another user's private environment.

Acceptance criteria:

- [x] Workflow rules use role-based actors.
- [x] Examples contain no real or fictional personal names.
- [x] Universal logic contains no personal profile IDs or absolute user paths.
- [x] Hermes and other runtimes are described only as platform mappings of the
      same universal concepts.

### US-5: Trust repository automation

As a maintainer, I want CI to exercise the advertised invariants so that a
green build is meaningful.

Acceptance criteria:

- [x] Unit and integration tests run in CI.
- [x] T1 and T2 fixtures run in CI.
- [x] Bilingual pairing and heading checks detect deliberate breakage.
- [x] Retro and T3 audits detect missing required artifacts, not only malformed
      artifacts that already exist.

## §3.x Critical User Journeys

### CUJ-1: Standard T2 delivery

```text
Classify task
→ approve Positioning
→ approve PRD
→ approve Spec
→ approve Plan
→ approve Test Plan
→ implement and test
→ create candidate package
→ review candidate
→ commit approved candidate
→ record Commit Receipt
→ Retro
```

### CUJ-2: T1 lean delivery

```text
Classify task
→ write lean scope, acceptance criteria, and critical test journeys
→ implement and test
→ create candidate package
→ review
→ commit
```

### CUJ-3: T3 incident delivery

```text
Record incident
→ verify T3 eligibility
→ implement focused fix and tests
→ independent approval
→ commit/deploy
→ complete required Retro and follow-up artifacts before deadline
```

## §4 Functional Requirements

### FR-1: Canonical workflow state model

Define one normative state model for Implementation, Review, Commit, and
post-commit recording. The model must remove the current commit-SHA cycle.

### FR-2: Candidate Package and Commit Receipt

Introduce two distinct artifacts:

- **Candidate Package**: bounded diff or patch, target-file list, test evidence,
  and stable digest produced before review.
- **Commit Receipt**: final commit SHA, author/committer evidence, approved
  candidate digest, and post-commit verification.

### FR-3: Canonical Tier policy

Store Tier requirements in one machine-readable configuration consumed by the
validator. Documentation and skills must link to or be checked against this
policy rather than redefining thresholds independently.

### FR-4: Explicit project manifest

Each checked project must explicitly identify its active artifacts. Validators
must not select documents by modification time.

### FR-5: Platform-neutral role model

Use these canonical roles:

- Human owner
- Product reviewer
- Technical reviewer
- Authorized committer
- Coordinator agent
- Worker agent

Platform documentation maps those roles to runtime-specific capabilities
without embedding personal profile names.

### FR-6: Content-neutrality cleanup

Remove personal or fictional names, personal profile identifiers, private
environment paths, and personal preference data from active documentation,
skills, examples, tests, and scripts.

Legal attribution and factual repository ownership are not modified.

### FR-7: Executable examples

Maintain:

- A minimal T1 example.
- A complete T2 example.
- Focused negative fixtures for invalid signatures, missing artifacts, Tier
  downgrade, and overdue T3 follow-up.

### FR-8: CI enforcement

CI must run:

- Unit tests.
- Integration tests.
- T1 and T2 example validation.
- Bilingual structural validation.
- Repository self-checks appropriate to the repository's declared Tier.

### FR-9: T3 incident tracking

T3 enforcement must begin from a durable incident record. An overdue incident
with no Retro must fail; absence of a Retro file must not be treated as absence
of an incident.

### FR-10: Version and documentation convergence

README, changelog, release tags, Skills, examples, and active PRD/Spec
references must present one current workflow version and one current stage
model.

## §5 Non-Functional Requirements

### Reliability

- Validators fail closed when required state is missing.
- A passing result must identify which manifest, policy version, and artifacts
  were checked.

### Portability

- Core validation uses project-relative paths.
- Environment values and platform commands come from configuration or adapter
  documentation.
- Core scripts remain usable without network access.

### Maintainability

- Workflow thresholds and required artifacts are data, not hardcoded business
  logic.
- Critical invariants have direct automated tests.
- The same rule is not manually restated in multiple executable sources.

### Compatibility

- Existing historical documents remain readable.
- Migration errors provide actionable messages.
- No destructive history rewrite is required.

## §6 Data Migration

Existing projects may have only `.workflow/tier` and convention-based document
discovery. Migration must:

1. Read the existing Tier declaration.
2. Generate or guide creation of an explicit project manifest.
3. Preserve existing documents and references.
4. Report ambiguous artifact selection instead of guessing.
5. Permit a documented transition window for legacy projects.

No historical document or Git commit is deleted.

## §7 Data Observability

Gate execution must provide machine-readable and human-readable results that
include:

- Policy version.
- Declared and suggested Tier.
- Active artifact paths.
- Gate outcomes.
- Approval identities by role.
- Candidate digest and final commit SHA when applicable.
- T3 incident and follow-up deadlines.

Logs must not contain secrets, private paths, or personal profile identifiers.

## §8 User-Facing Changes

This project has no graphical frontend. User-facing changes are limited to:

- CLI output.
- Quickstart instructions.
- Templates and examples.
- Validation error messages.

Errors must state what is missing, where it is expected, and how to resolve it.

## §9 Risks

| Risk | Severity | Mitigation |
|---|---|---|
| Stabilization expands into a full workflow engine | High | Limit scope to manifests, validation, artifacts, and documentation convergence |
| Legacy projects break immediately | High | Provide explicit migration and compatibility diagnostics |
| Personal data remains in historical or nested references | Medium | Add a repository-wide neutrality scanner with reviewed exemptions |
| Platform-neutral wording becomes too abstract | Medium | Keep concrete, separate platform mapping examples |
| Documentation and Skills drift again | High | Check critical invariants against the canonical policy in CI |
| Candidate digest differs from committed content | High | Verify exact digest again during Commit Receipt generation |

## §10 Non-Goals

- Building an agent runtime or task scheduler.
- Replacing GitHub Issues, Jira, Linear, Kanban, or another project-management
  system.
- Implementing production deployment orchestration.
- Adding a new workflow stage.
- Rewriting all historical Git history.
- Removing legal attribution or changing repository ownership.
- Standardizing every language's coding style.

## §11 Acceptance Criteria

- [x] The Stage 6–8 state model contains no commit/review cycle.
- [x] One canonical Tier policy drives validation.
- [x] T1 requirements include scope, acceptance criteria, critical journeys,
      testing, review, and commit boundaries.
- [x] A complete T2 fixture passes in CI.
- [x] The repository's declared self-check passes in CI.
- [x] Missing T3 Retro artifacts are detected from incident records.
- [x] Active workflow content contains no personal or fictional names, personal
      profile identifiers, or absolute user paths.
- [x] Platform-specific guidance is separated from universal rules.
- [x] Bilingual structural validation has positive and negative tests.
- [x] README, changelog, Skills, examples, and validators agree on the current
      workflow model.
- [x] Existing tests remain green and new edge/failure cases are covered.

## §12 Observability Requirements

The validator must support a stable machine-readable report suitable for CI.
At minimum, every run records:

- `policy_version`
- `declared_tier`
- `suggested_tier`
- `manifest_path`
- `checked_artifacts`
- `gate_results`
- `candidate_digest` when applicable
- `commit_sha` when applicable
- `incident_id` and `deadline` for T3

No analytics service or external telemetry is required.

## §13 References

- Product positioning:
  `docs/00-positioning/agent_engineering_workflow_positioning_v1.0_2026-07-15.zh.md`
- Existing gate implementation: `scripts/gate-check.py`
- Existing launch routing: `skills/global-launch-review/SKILL.md`
- Existing implementation stage: `docs/06-implementation/_index_zh.md`
- Existing review stage: `docs/07-review/_index_zh.md`
- Existing commit stage: `docs/08-commit/_index_zh.md`
- Existing T3 lane:
  `docs/11-governance/hotfix-lane_v1.0_2026-07-15.zh.md`
- Project conventions: `docs/CONVENTIONS.md`

## Requirements Sign-off

Status: Approved by the human owner on 2026-07-27.
