# Core Workflow Stabilization — Technical Specification

> **Status**: Approved
> **Owner**: Project maintainers
> **Created**: 2026-07-27
> **Gate**: Technical design approval required before test design or coding

## §1 Overview

This change turns the handbook's core invariants into a platform-neutral,
manifest-driven validation system.

The design has four parts:

1. A versioned JSON policy is the single executable definition of Tier
   requirements, classification inputs, artifact types, and deadlines.
2. A project-owned manifest identifies the active task, Tier decision, and
   exact artifacts. Validators stop guessing from directory contents or file
   modification times.
3. Review is anchored to an immutable Git candidate tree and SHA-256 evidence
   digest. The final commit is verified against that candidate and recorded in
   a Commit Receipt.
4. Platform mappings explain how Hermes and other runtimes implement the
   universal roles, approval boundary, and evidence storage without changing
   core policy.

```text
workflow policy ──┐
                  ├── validator ──> text/JSON gate report
project manifest ─┤
                  └── candidate builder ──> review ──> commit verifier
incident records ─────────────────────────> T3 deadline audit

platform mapping ── maps runtime capabilities to universal roles only
```

The implementation remains Python standard-library only and works offline.

## §2 Goals

- Remove the Stage 6–8 commit/review circular dependency.
- Make Tier requirements and thresholds configurable data.
- Select artifacts explicitly and deterministically.
- Make missing T3 follow-up discoverable from durable incident records.
- Provide meaningful text and JSON output for humans and CI.
- Preserve a compatibility path for `.workflow/tier` and the existing
  `scripts/gate-check.py` entry point.
- Make active guidance role-based and platform-neutral.
- Provide separate, concrete Hermes and other runtime mappings.
- Repair bilingual structural validation and exercise it with negative tests.
- Provide executable T1 and T2 fixtures and make the repository self-check
  honest.

## §3 Non-Goals

- Building a scheduler, agent runtime, deployment engine, or hosted service.
- Replacing a code-hosting review system.
- Automatically committing, pushing, merging, or deploying.
- Encoding personal profile permissions in the universal workflow.
- Rewriting historical Git commits or deleting historical documents.
- Requiring a third-party JSON Schema or YAML library at runtime.
- Converting every historical filename in this change.

## §4 Architecture

### 4.1 Module boundaries

New engine code lives in `core/`:

| Module | Responsibility |
|---|---|
| `workflow_policy.py` | Load, validate, and expose versioned policy data |
| `workflow_manifest.py` | Load, validate, and resolve project-relative manifest paths |
| `workflow_validation.py` | Evaluate Tier, artifact, approval, incident, and repository gates |
| `workflow_evidence.py` | Build candidate evidence and verify Commit Receipts |
| `bilingual_validation.py` | Pair declared translations and compare heading structure |
| `workflow_types.py` | Typed result and domain records with no policy values |

CLI adapters live in `scripts/`:

| Entry point | Responsibility |
|---|---|
| `check_workflow.py` | `check`, `classify`, `candidate`, `receipt`, and `migrate` commands |
| `gate-check.py` | Backward-compatible wrapper with a deprecation notice |
| `bilingual_lint.py` | Thin wrapper around bilingual validation |

Engine modules receive all policy values and environment paths as arguments.
They do not contain Tier thresholds, private paths, user profiles, or
platform-specific commands.

### 4.2 Configuration boundary

The bundled default policy is `config/workflow-policy.json`. It contains:

- `schema_version` and `policy_version`
- Tier ordering and whether a Tier is a normal or emergency lane
- Required artifact types and approval roles per Tier
- Required test and review boundaries per Tier
- Classification rules and their configurable thresholds/path matchers
- Incident follow-up deadlines
- Bilingual validation includes, excludes, suffixes, and exemptions
- Compatibility behavior and deprecation policy

Policy loading fails closed for an unknown schema version, duplicate Tier,
unknown artifact type, invalid threshold, or missing required key.

### 4.3 Project manifest

The canonical manifest is `.workflow/manifest.json`. It is committed with the
project and identifies one active delivery task:

```json
{
  "schema_version": "1.0",
  "workflow_version": "3.1.0",
  "task_id": "TASK-001",
  "tier_decision": {
    "declared": "T2",
    "suggested": "T2",
    "justification": null,
    "approved_by_role": "human-owner",
    "approved_at": "2026-07-27T00:00:00Z"
  },
  "roles": {
    "human-owner": "owner-actor-id",
    "product-reviewer": "product-review-actor-id",
    "technical-reviewer": "independent-review-actor-id",
    "authorized-committer": "committer-actor-id"
  },
  "target_files": ["src/example.py", "tests/test_example.py"],
  "artifacts": {
    "positioning": ["docs/00-positioning/example.zh.md"],
    "prd": ["docs/01-prd/example.zh.md"],
    "spec": ["docs/02-spec/example.zh.md"],
    "plan": ["docs/03-plan/example.zh.md"],
    "test_plan": ["docs/04-test-plan/example.zh.md"]
  },
  "candidate": null,
  "review": null,
  "commit_receipt": null,
  "incidents": []
}
```

The example is structural, not a source of policy values. Artifact keys and
requirements are checked against the selected policy.

Rules:

- Paths are project-relative and must resolve inside the project root.
- Symlinks that resolve outside the project root are rejected.
- Every required artifact is explicitly named.
- Multiple language variants may be listed for one artifact type.
- Undeclared files do not silently replace declared files.
- The manifest's workflow version must be compatible with the policy version.
- Every Policy-required role maps to a concrete actor identity.
- Target Files are explicit project-relative paths and scope live Tier checks
  and Candidate creation.

### 4.4 Tier resolution

Classification inspects a caller-selected change range:

1. `--base <revision>` when supplied.
2. The manifest's `change_base` when declared.
3. The merge base with the configured default branch when available.
4. `HEAD` plus staged, unstaged, and untracked project files for local work.

It never uses `HEAD~1` as an implicit representation of current work.

The classifier returns a suggestion and evidence. The declared Tier controls
the validation lane only when:

- it is equal to or more stringent than the suggestion; or
- a downgrade contains a reason and an approval by a policy-authorized role.

T3 remains an emergency lane rather than a rank above T2. It requires an
incident record that satisfies the T3 eligibility rules.

### 4.5 Gate evaluation

The validator performs these phases in order:

1. Load and validate policy.
2. Load and validate manifest.
3. Resolve Tier decision.
4. Resolve declared artifacts.
5. Evaluate artifact structure, approvals, upstream links, and Tier-specific
   obligations.
6. Audit incident follow-up deadlines.
7. Validate candidate, review, and receipt state when those phases are
   declared.
8. Emit one result model as text or JSON.

Every result has a stable check identifier. Human wording can change without
breaking CI consumers.

### 4.6 Candidate Package

Candidate creation operates on the Git index and does not commit:

1. Confirm `HEAD` equals the intended base commit.
2. Confirm staged paths exactly match the declared target-file boundary.
3. Write the staged tree with `git write-tree`.
4. Produce the binary full-index patch from base commit to staged tree.
5. Hash the patch and declared test-evidence files with SHA-256.
6. Bind the indexed Manifest hash, task, Tier, actors, and targets.
7. Canonically serialize the candidate payload and calculate `candidate_id`.

The digest payload contains:

- task ID, policy version, declared Tier, and implementer identity
- Manifest path, SHA-256, workflow version, role assignments, and targets
- base commit
- Git object format and candidate tree object ID
- target files
- patch SHA-256
- test command records and evidence SHA-256 values

Creation time and local absolute paths are not part of the digest. The stable
actor identity is part of the digest so an identity change creates a new
Candidate.

The default local evidence store is
`.git/workflow-evidence/<task-id>/<candidate-id>/`. It avoids changing the
candidate tree. A caller may configure another evidence sink, and CI uploads
the same directory as a build artifact.

### 4.7 Review Decision

A Review Decision is a detached JSON record that contains:

- task ID
- candidate ID
- reviewer role
- reviewer actor identity and Review ID
- outcome: `APPROVED`, `CHANGES_REQUESTED`, or `BLOCKED`
- reviewed checks and evidence pointers
- decision timestamp

The reviewer must be independent when the selected policy requires it and the
reviewer actor ID must exactly match the role assignment in the bound Manifest.
Changing the Manifest, index, base commit, test evidence, or candidate payload
produces a different candidate ID and invalidates the prior approval.

The universal model requires role separation but does not prescribe a person's
name or a runtime profile. A platform mapping defines how its approval event is
exported to this record.

### 4.8 Commit and Commit Receipt

The tool never runs `git commit`. After an authorized committer creates the
commit, `receipt` verifies:

- an approved Review Decision exists for the candidate ID
- Candidate and Review IDs match their canonical payloads
- reviewer role, assigned actor, and actor separation satisfy Policy and Manifest
- the supplied committer actor matches the Manifest `authorized-committer`
- the commit has the expected parent/base commit
- the commit tree equals the candidate tree
- the repository object format and object IDs are valid
- no target content changed after review

It then emits a detached Commit Receipt with:

- candidate ID
- commit SHA
- commit tree ID and parent
- verification result
- authorized committer role
- Manifest hash and authorized committer actor ID
- policy version and timestamp

The receipt lives in the evidence store, not in the commit it describes. This
avoids a self-referential commit. Platform mappings may additionally attach it
to a PR, check run, issue, or immutable artifact store.

Actor IDs are auditable evidence claims, not cryptographic authentication of the
CLI caller. Platforms that require identity proof must authenticate the approval
and commit boundary externally.

### 4.9 T3 incident registry

Each T3 event begins with `.workflow/incidents/<incident-id>.json`, created
before the emergency change. Required fields include:

- incident ID and opened timestamp
- severity and impact summary
- T3 eligibility statement
- owner role and reviewer role
- follow-up deadline calculated from policy
- linked candidate, commit, Retro, ADR, and fix-forward artifacts
- lifecycle status

The audit enumerates incident records first. Therefore an overdue incident
with no Retro fails instead of disappearing from the scan.

### 4.10 Bilingual structure

The fixed validator represents a pair as `(logical_key, en_path, zh_path)`;
it never strips a suffix and then expects that stripped path to still contain a
language suffix.

Pair discovery supports:

- pairs explicitly declared by a project manifest
- legacy `_en/_zh` and `.en/.zh` siblings during migration

The validator compares ordered heading level and normalized structural
position, not only aggregate heading counts. Policy controls scope and naming
exemptions. Unit tests include deliberately missing pairs and reordered or
missing headings.

### 4.11 Platform mappings

Universal policy and engine modules use only canonical roles:

- human owner
- product reviewer
- technical reviewer
- authorized committer
- coordinator agent
- worker agent

Runtime material lives under `docs/platforms/`:

- `hermes.md`
- `codex.md`
- `claude-code.md`
- `openclaw.md`
- `mapping-template.md`

Each mapping covers capability boundaries, approval capture, candidate
handoff, evidence storage, and unsupported operations. A mapping may refer to
runtime concepts but cannot introduce a different Tier definition or workflow
state machine.

### 4.12 CI

`.github/workflows/workflow-ci.yml` runs:

- unit tests
- integration tests
- T1 fixture validation
- T2 fixture validation
- negative fixture validation
- bilingual positive and negative tests
- policy/manifest schema checks
- repository self-check

The workflow uses the same public CLI and bundled policy as adopters. The
existing bilingual-only workflow is retired after equivalent coverage exists.

## §5 Data Model

### 5.1 Policy

Policy data is immutable within a published policy version. A behavior change
requires a new `policy_version`; a schema-shape change also requires a new
`schema_version`.

The engine exposes policy through typed accessors. Callers cannot read
unvalidated raw threshold values.

### 5.2 Validation result

```json
{
  "schema_version": "1.0",
  "policy_version": "3.1.0",
  "task_id": "TASK-001",
  "declared_tier": "T2",
  "suggested_tier": "T2",
  "computed_suggested_tier": "T2",
  "manifest_path": ".workflow/manifest.json",
  "target_files": ["src/example.py", "tests/test_example.py"],
  "checked_artifacts": [],
  "gate_results": [
    {
      "check_id": "artifact.prd.exists",
      "status": "pass",
      "severity": "error",
      "artifact": "docs/01-prd/example.zh.md",
      "message": "..."
    }
  ],
  "candidate_id": null,
  "commit_sha": null,
  "incidents": [],
  "passed": true
}
```

Text output is rendered from this model.

### 5.3 Lifecycle

```text
DRAFT
  → GATES_APPROVED
  → IMPLEMENTING
  → CANDIDATE_CREATED
  → REVIEW_APPROVED
  → COMMITTED
  → RECEIPT_VERIFIED
  → RETRO_COMPLETE
```

`CHANGES_REQUESTED` returns to `IMPLEMENTING` and invalidates the previous
candidate approval. `BLOCKED` preserves evidence and requires an explicit
unblock event.

### 5.4 Compatibility data

`migrate` reads `.workflow/tier` and legacy gate directories, but it never
chooses between multiple candidate documents. It writes a proposed manifest
only when each required artifact resolves uniquely; otherwise it reports the
choices for human selection.

## §6 API Surface

### 6.1 Python API

```python
load_policy(path: Path) -> WorkflowPolicy
load_manifest(project_root: Path, path: Path) -> WorkflowManifest
classify_changes(context: ChangeContext, policy: WorkflowPolicy) -> TierAssessment
validate_workflow(context: ValidationContext) -> ValidationReport
create_candidate(context: CandidateContext) -> CandidateRecord
verify_commit(context: ReceiptContext) -> CommitReceipt
validate_bilingual(context: BilingualContext) -> list[CheckResult]
```

All APIs accept paths, clocks, and command runners as dependencies where
needed, allowing deterministic tests.

### 6.2 CLI

```text
check_workflow.py check     --project-root PATH [--manifest PATH] [--policy PATH] [--format text|json]
check_workflow.py classify  --project-root PATH [--base REV] [--format text|json]
check_workflow.py candidate --project-root PATH --implementer-id ID --target PATH --evidence COMMAND=PATH
check_workflow.py review    --project-root PATH [--manifest PATH] --candidate FILE --reviewer-role ROLE --reviewer-id ID --outcome OUTCOME
check_workflow.py receipt   --project-root PATH [--manifest PATH] --candidate FILE --review FILE --committer-id ID --commit REV
check_workflow.py migrate   --project-root PATH [--dry-run]
```

Exit codes:

- `0`: requested operation completed and all blocking checks passed
- `1`: valid input but one or more blocking checks failed
- `2`: invalid arguments, schema, policy, or manifest
- `3`: Git/evidence operation failed

`gate-check.py` maps existing arguments to `check` during the compatibility
window.

## §7 Error Model

Errors are structured as:

```text
check_id + severity + subject + message + remediation
```

Categories:

- `CONFIG_*`: invalid or incompatible policy
- `MANIFEST_*`: missing, invalid, ambiguous, or unsafe manifest data
- `TIER_*`: invalid classification or unapproved downgrade
- `ARTIFACT_*`: missing, malformed, unsigned, or disconnected artifact
- `CANDIDATE_*`: changed index, bad digest, unexpected target, or stale base
- `REVIEW_*`: missing, non-independent, stale, or non-approved decision
- `RECEIPT_*`: parent/tree mismatch or unknown commit
- `INCIDENT_*`: invalid eligibility or overdue follow-up
- `BILINGUAL_*`: missing pair or structural mismatch

Failures do not mutate the index, worktree, manifest, or evidence store, except
an explicitly requested candidate/receipt write that completes atomically.

## §8 Failure Modes

| Failure | Behavior | Recovery |
|---|---|---|
| Policy missing or malformed | Exit 2, no validation | Restore/select a valid policy |
| Manifest missing | Fail closed; offer migration command | Generate and approve manifest |
| Multiple legacy artifacts | Report all candidates, do not choose | Declare exact paths |
| Worktree changes after candidate | Candidate becomes stale | Re-stage, rebuild, re-review |
| Base commit moves | Receipt verification fails | Rebase/rebuild candidate and review |
| Review references old digest | Commit blocked | Review current candidate |
| Commit tree mismatch | Receipt fails | Do not accept commit; create corrected commit |
| Evidence write interrupted | Temporary file removed; no partial record | Retry operation |
| Incident has no Retro | Pass until configured deadline, then fail | Complete and link Retro |
| Runtime lacks approval export | Mapping marks unsupported | Human creates detached decision record |

## §9 Performance Budget

- Policy and manifest load: under 100 ms for normal local filesystems.
- Documentation validation: linear in declared artifact bytes.
- Candidate creation: linear in patch and evidence size.
- A normal local `check` excluding test execution: under 2 seconds for a
  repository of this size.
- No network call is permitted in core validation.
- Files larger than the policy-configured evidence limit are streamed when
  hashed.

Performance values used for enforcement live in policy or test configuration,
not engine constants.

## §10 Security & Privacy

- Resolve and validate all paths against the project root.
- Reject traversal and out-of-root symlink targets.
- Invoke Git with argument arrays and `shell=False`.
- Never interpolate manifest content into a shell command.
- Redact absolute project-root prefixes in reports.
- Do not persist environment variables, tokens, private paths, profile IDs, or
  arbitrary command output unless explicitly supplied as evidence.
- Hash evidence with SHA-256; Git object IDs are recorded separately and are
  not treated as the candidate evidence hash.
- Create evidence files atomically with restrictive local permissions.
- Candidate and receipt commands do not commit, push, merge, deploy, or delete.

## §11 Open Questions

No blocking open question remains for the Design Gate.

Two durable decisions are proposed for approval:

- ADR-0001: use a versioned policy plus explicit project manifest.
- ADR-0002: review a staged Git tree and store detached evidence/receipts.

The initial policy values and compatibility sunset version are release
configuration decisions. They may be adjusted without changing engine logic,
but will be visible in the implementation plan and tests.

## §12 References

- PRD: `docs/prd/core-workflow-stabilization.md`
- Impact Analysis: `docs/impact/core-workflow-stabilization.md`
- ADR-0001: `docs/adr/0001-manifest-driven-workflow-validation.md`
- ADR-0002: `docs/adr/0002-candidate-tree-review-anchor.md`
- Existing validator: `scripts/gate-check.py`
- Existing bilingual validator: `scripts/bilingual_lint.py`
- Existing Stage 6: `docs/06-implementation/_index_zh.md`
- Existing Stage 7: `docs/07-review/_index_zh.md`
- Existing Stage 8: `docs/08-commit/_index_zh.md`

## Design Sign-off

Status: Approved by the human owner on 2026-07-27.
