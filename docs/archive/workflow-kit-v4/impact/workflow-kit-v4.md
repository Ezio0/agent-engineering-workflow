# Agent Engineering Workflow Kit V4 — Impact Analysis

> **Status**: Revised — awaiting renewed independent review
> **Created**: 2026-08-12
> **Related PRD**: [`docs/prd/workflow-kit-v4.md`](../prd/workflow-kit-v4.md)
> **Approved Spec**: [`docs/specs/workflow-kit-v4.md`](../specs/workflow-kit-v4.md)
> **Scope**: Codex, Hermes, and OpenClaw are all V4.0 delivery targets

## 1. Executive Summary

V4 changes this repository from a primarily readable workflow handbook with an
executable validation kernel into an installable Workflow Kit product. The
change is repository-wide: it adds canonical Graph, Catalog, schema, adapter,
packaging, authority, recovery, and migration contracts; turns Skills into thin
capability entry points; and provides one public CLI for adoption, health,
routing, upgrade, conformance, and local package generation.

The existing V3.1 Policy, Manifest, Candidate, Review, Commit Receipt, Tier, and
incident contracts remain the lifecycle kernel. V4 binds and distributes them;
it does not replace their authority or rewrite historical evidence. No database,
daemon, hosted control plane, paid service, production deployment, or automatic
Git/external action is introduced.

The change is high impact but recoverable. Project and host mutations are
plan-bound, separately authorized, journaled, and receipt-backed. Generated
packages are derived from canonical sources and never become authoritative
inputs.

## 2. Repository Component Impact

### 2.1 New canonical components

| Area | Planned paths | Impact |
|---|---|---|
| Kit contract | `config/workflow-kit.json` | Binds Policy, Graph, Catalog, schemas, adapters, templates, translations, archive map, and compatibility ranges |
| Routing model | `config/workflow-graph.json` | Defines lifecycle nodes, legal transitions, predicates, evidence, gates, and loop limits |
| Capability discovery | `config/skill-catalog.json` | Makes Skill identity, inputs, outputs, dependencies, roles, evidence, and failure routes machine-readable |
| Schemas | `config/schemas/*.schema.json` | Validates Kit, Graph, Catalog, Adapter, Plan, Lock, Event, Grant, Consumption, Host Probe, package, conformance, provenance, and archive records |
| Platform adapters | `adapters/codex/`, `adapters/hermes/`, `adapters/openclaw/` | Declares runtime discovery, precedence, activation, smoke, and safe-degradation behavior without branching engine logic |
| Project templates | `templates/project/` | Supplies bounded `AGENTS.md` blocks and managed project files |
| Fixtures | `tests/fixtures/workflow-kit/` | Provides shared lifecycle, platform smoke, migration, crash, and package fixtures |

All policy values, thresholds, platform paths, command templates, and
compatibility ranges remain configuration data. Universal Python modules do not
hardcode user- or environment-specific values.

### 2.2 New engine and CLI components

The following modules are added under `core/`:

- `kit_manifest.py`: load and bind canonical source versions and digests.
- `skill_catalog.py`: validate capability declarations and dependency graphs.
- `workflow_graph.py`: validate and route lifecycle state transitions.
- `adapter_contract.py`: load declarative platform behavior and render context.
- `kit_authority.py`: validate immutable Grants and exclusive consumption.
- `kit_planner.py`: plan, apply, recover, rollback, and write Receipts.
- `kit_doctor.py`: validate adoption integrity, compatibility, drift, and smoke.
- `kit_coverage.py`: calculate declarative capability coverage without embedding
  platform-specific requirements in engine branches.
- `kit_errors.py`: define the stable public error envelope and precedence.
- `kit_host.py`: execute separately authorized host probe/activation operations
  and bind their reports, Receipts, and restart recovery.
- `kit_io.py`: enforce canonical serialization, digests, path confinement,
  no-clobber publication, and durability primitives.
- `kit_observation.py`: authorize and append Plan-bound local observation sinks.
- `kit_occurrence.py`: implement output capability proof and immutable fixed-slot
  package occurrence publication.
- `kit_occurrence_recovery.py`: reconcile operation-specific package facts and
  implement explicit recovery/abandonment without changing primary results.
- `kit_packaging.py`: assemble and seal deterministic packages.
- `kit_provenance.py`: bind multi-subject conformance and provenance.
- `kit_release_validation.py`: validate one-way PackageReport persistence and
  external release-eligibility evidence.
- `kit_source_validation.py`: block packaging until final canonical, archive,
  coverage, schema, and semantic source checks pass.
- `kit_archive.py`: enforce legacy authority isolation.
- `kit_migration_v4.py`: plan V3-to-V4 adoption without evidence rewriting.
- `kit_events.py`: emit validated, privacy-safe local events.

`scripts/manage_workflow_kit.py` becomes the V4 public CLI. Existing
`scripts/check_workflow.py` remains the lifecycle validator and is called or
reused through stable module boundaries rather than duplicated.

Exact verification ownership is:

| Engine component | Exact unit/integration verification targets |
|---|---|
| `core/kit_manifest.py` | `tests/unit/test_kit_manifest.py`; `tests/integration/test_final_kit_binding.py` |
| `core/skill_catalog.py` | `tests/unit/test_skill_catalog.py`; `tests/integration/test_catalog_cli.py` |
| `core/workflow_graph.py` | `tests/unit/test_workflow_graph.py`; `tests/integration/test_route_cli.py` |
| `core/adapter_contract.py` | `tests/unit/test_adapter_contract.py`; `tests/integration/test_platform_conformance.py` |
| `core/kit_authority.py` | `tests/unit/test_kit_authority.py`; `tests/integration/test_authorize_cli.py` |
| `core/kit_planner.py` | `tests/unit/test_kit_planner.py`; `tests/integration/test_plan_cli.py`; `tests/integration/test_apply_recover_cli.py`; `tests/integration/test_kit_recovery.py` |
| `core/kit_doctor.py` | `tests/unit/test_kit_doctor.py`; `tests/integration/test_doctor_cli.py` |
| `core/kit_coverage.py` | `tests/unit/test_kit_coverage.py`; `tests/integration/test_coverage_cli.py` |
| `core/kit_errors.py` | `tests/integration/test_kit_error_contract.py`; `tests/integration/test_kit_cli_dispatch.py` |
| `core/kit_host.py` | `tests/unit/test_kit_host.py`; `tests/integration/test_host_cli.py` |
| `core/kit_io.py` | `tests/unit/test_kit_serialization.py`; `tests/unit/test_kit_filesystem.py` |
| `core/kit_observation.py` | `tests/unit/test_observation_sink_primitive.py`; `tests/integration/test_observation_authorization.py` |
| `core/kit_occurrence.py` | `tests/unit/test_package_output_capability.py`; `tests/unit/test_package_occurrence_state.py` |
| `core/kit_occurrence_recovery.py` | `tests/unit/test_package_reconciliation.py`; `tests/unit/test_package_abandonment.py`; `tests/integration/test_package_report_recover_cli.py`; `tests/integration/test_package_occurrence_recovery.py` |
| `core/kit_packaging.py` | `tests/integration/test_package_assemble_cli.py`; `tests/integration/test_package_seal_cli.py`; `tests/integration/test_package_seal_all_cli.py`; `tests/integration/test_package_reproducibility.py` |
| `core/kit_provenance.py` | `tests/unit/test_kit_conformance.py`; `tests/unit/test_kit_provenance.py`; `tests/integration/test_conformance_cli.py`; `tests/integration/test_provenance_cli.py` |
| `core/kit_release_validation.py` | `tests/unit/test_package_evidence_bindings.py`; `tests/integration/test_package_report_recover_cli.py` |
| `core/kit_source_validation.py` | `tests/unit/test_kit_source_validation.py`; `tests/integration/test_validate_sources_cli.py` |
| `core/kit_archive.py` | `tests/unit/test_kit_archive.py`; `tests/integration/test_archive_cli.py`; `tests/integration/test_archive_reference_policy.py` |
| `core/kit_migration_v4.py` | `tests/unit/test_kit_migration_v4.py`; `tests/integration/test_migrate_v3_cli.py` |
| `core/kit_events.py` | `tests/unit/test_kit_events.py`; handler integrations named above plus `tests/integration/test_kit_cli_dispatch.py` |

All paths above are allowlisted by the Human-approved Authority Envelope. They
are planned implementation/verification targets, not yet active Manifest
targets; the approved Plan and Test Plan must add each exact path to the active
Manifest before any implementation write. Platform requirements and package
selection remain versioned Adapter/Kit/config data; these tests verify declared
bindings and never redefine them in engine branches.

### 2.3 Existing components modified

- Exact modified kernel files are `core/workflow_policy.py`,
  `core/workflow_manifest.py`, `core/workflow_validation.py`,
  `core/workflow_evidence.py`, and `core/workflow_types.py`; they expose only the
  stable Policy, Manifest, validation, evidence, and type interfaces required by
  the Kit. Existing classification and migration modules are reused unchanged;
  V4-specific migration lives in `core/kit_migration_v4.py`.
- `config/workflow-policy.json`: register V4 artifact/evidence/role identifiers
  only where the lifecycle policy owns them; Kit-specific values stay in Kit
  configuration.
- `skills/*`: converge active Skills on thin capability contracts and remove
  copied Policy rules.
- Root `AGENTS.md` is the synchronized Delivery Graph project-instruction file,
  not a V4 product adoption output. V4 does not create or modify it through
  init, migration, or the canary. Adopted-project `AGENTS.md` remains a generated/
  merged target owned by `templates/project/` and is exercised only in isolated
  fixtures and an exact temporary repository copy. In a target project, content
  outside the bounded managed markers remains user-owned and byte-preserved.
- `README.md` and active Quickstart/product documentation: present the product
  adoption path and official three-platform support.
- `docs/platforms/`: align explanatory mappings with adapter descriptors; these
  pages do not become executable authority.
- `.github/workflows/`: run canonical validation, conformance fixtures,
  reproducibility checks, and an exact-copy repository canary. The canary runs
  only in a temporary copy, asserts every generated adoption output, and proves
  byte-identical source-worktree and root-`AGENTS.md` digests before and after;
  it is not live self-adoption.
- `.gitignore`: exclude generated `dist/` and local operation evidence where
  appropriate without hiding canonical schemas or fixture evidence.

### 2.4 Components intentionally unchanged

- Git remains the versioned source store and Candidate tree anchor.
- Candidate approval still authorizes only the exact staged tree.
- Commit, push, merge, deployment, publication, and external messages retain
  their existing independent authority boundaries.
- Existing historical evidence and Git history are never rewritten.
- The V4 engine remains Python 3.9+ standard-library-only.

## 3. Canonical Data and Generated-State Impact

### 3.1 Sources of truth

The canonical dependency chain becomes:

```text
workflow-policy.json
  + workflow-graph.json
  + skill-catalog.json
  + schemas
  + canonical Skills/templates
  + adapter descriptors
          ↓ bound by workflow-kit.json
deterministic project/package outputs
```

Generated `dist/` content, adopted-project copies, Doctor reports, and package
reports cannot feed back into canonical compilation. Every derived output binds
its source and contract digests.

### 3.2 Adopted-project state

An adopted project may receive managed `AGENTS.md` content,
`.agents/skills/<skill-id>/`, and the following `.workflow/` state:

- Kit Lock, bound Graph, Catalog, and Adapter report.
- Immutable accepted AuthorityGrant copies and GrantConsumption reservations.
- Plans, Receipts, privacy-safe events, and Doctor reports.
- Host-probe evidence containing sanitized reports, never host credentials.
- Recovery bundles containing managed-file preimages and desired staged files.

Project evidence can contain preimages and operational metadata. It remains
local/project-controlled, is excluded from distribution packages, and follows
configuration-driven retention. Active or failed recovery data is never
automatically deleted.

### 3.3 Release data

Release creation adds PackagePayloadManifest, PackageSetRequest,
ConformanceReport, ProvenanceStatement, detached signatures, archive checksums,
compatibility reports, immutable PackageReports/original package events, fixed
occurrence records, capability proofs, and external persistence/release-
validation results. The digest graph is acyclic: payloads precede conformance,
provenance binds sorted adapter subjects, and archive digests are calculated
only after sealing. Package report, event, occurrence, probe, and validation
evidence stays detached and is excluded from archive/provenance content
digests, so it cannot create a self-reference.

The canonical schema surface expands to PackageReport,
ReportPersistenceResult, PackageOccurrenceRecord, PackageCapabilityProof, and
ReleaseValidationResult. Unknown major versions fail closed. Test design must
cover result-conditional event metadata, ordered multi-event route responses,
valid/invalid/unknown-major records, self-digest tamper only for records that
have a self-digest, and every cross-record binding.

Persistence and release validation form a one-way graph:
ReportPersistenceResult describes only observed report/event publication and
has its own digest; ReleaseValidationResult binds that digest and an explicit
original/abandoned occurrence subject. It separately reports validation status
and official eligibility, using all applicable reasons in the canonical order
bound through `release-validation-reason-order.json`. Plan/Test Plan must cover
state-conditional nullable digest pairs, invalid cross-field combinations,
stale observation, subject mismatch, reverse-reference/cycle rejection, reason
ordering, and semantic-validator failures.

The package output becomes an explicit evidence boundary. It may contain
`reports/<attempt-id>/<report-id>/` occurrences whose no-clobber records allow
safe reconciliation through `package report-recover`. Recovery writes only
inside the selected occurrence, never changes the original operation result,
and never touches canonical sources, project `.workflow` state, or host
configuration. An abandoned unclaimed occurrence is retained as an immutable
disposition rather than deleted.

A disposition temp that crashes before no-clobber publication is inert scratch,
not authority or staged product content. It does not prevent explicit
abandonment; neither abandonment nor recovery silently deletes foreign scratch.
Plan/Test Plan must cover this first-slot crash and the claim-versus-abandon
race in addition to later slots and dual report/event publication points.

## 4. Runtime and Platform Impact

### Codex

- Uses repository `AGENTS.md` plus project/personal Skill discovery.
- Duplicate Skill IDs or an unprovable effective origin fail closed.
- Project adoption does not require host activation.

### Hermes

- Uses `AGENTS.md` or merges with an existing higher-priority `.hermes.md`.
- Local Skills may override configured external directories; writable managed
  Skills and unexpected origins block conformance.
- Host activation is a separate Plan and uses native
  `hermes config get/set skills.external_dirs` with a verified round trip.

### OpenClaw

- Uses workspace `AGENTS.md` and respects workspace Skill precedence.
- A workspace outside the repository requires a separate host-probe and
  host-activation Plan; V4 does not guess or silently copy files.

### Shared runtime behavior

- All three platforms consume the same Policy, Graph, schemas, Catalog, and
  canonical Skill payload.
- Shared conformance fixtures are mandatory; platform smoke tests are additive.
- A missing, degraded-without-safe-path, or incompatible required capability
  blocks that adapter and the combined official release.
- No platform runtime is invoked during ordinary offline routing or source
  validation. Explicit probes have bounded timeouts and sanitized outputs.

## 5. Documentation, Skill, and Archive Impact

Active documentation is split into three roles:

- Product documentation: discovery, installation, initialization, Doctor,
  upgrade, rollback, support matrix, and trust boundaries.
- Normative machine-readable sources: Policy, Graph, Catalog, schemas, and
  Adapter descriptors.
- Historical handbook: retained for explanation and decision history but
  isolated from active authority through ArchiveMap and successor notices.

Every required lifecycle capability must map to a thin Skill, Catalog entry,
Graph node, artifact schema, validator, and adapter capability. Long Skills
that duplicate Policy thresholds or lifecycle rules are migrated, superseded,
or archived; they are not silently deleted.

The existing numbered `docs/NN-*` directories remain browseable. Active README,
AGENTS, Skills, adapters, templates, configuration, and non-archive docs may not
cite them as current authority after archive isolation is enabled.

## 6. User and Team Workflow Impact

### New adopters

Users gain a single preview-first journey: select an adapter, create a Plan,
authorize the exact Plan, apply the Project Kit, and run Doctor. Existing
project content outside managed boundaries is preserved.

### Existing V3 adopters

Users receive a dry-run migration report covering current Manifest/Policy,
project overrides, ambiguous sources, Skill collisions, and required human
decisions. Migration creates new V4 bindings and starts new V4 operation state;
it references historical evidence by digest and never fabricates approvals.

### Agents

Agents route through structured Catalog and Graph contracts rather than
searching the full handbook. Missing gates, roles, evidence, or capabilities
return stable reason codes and remediation. Agents do not gain authority merely
because they can invoke the CLI.

### Reviewers and release maintainers

Independent Candidate review remains separate from implementation. Package
provenance additionally requires a clean reviewed tree, Candidate/Commit
Receipt bindings, passing conformance, and configured trust for official status.
Packaging is local; publication remains a separate authorized action.

Official eligibility is externally derived. `assemble` and recovery actions
are never official; `seal`/`seal_all` additionally require a successful primary
result, complete artifact, verified trust, all source/conformance/provenance
Gates, and durable journal-bound original report/event observation. A report
cannot assert its own persistence or release status.

## 7. Compatibility, Migration, and Breaking Behavior

### Preserved compatibility

- Existing V3.1 Manifest, Policy, Candidate, Review, Receipt, incident, and
  Retro records remain readable and immutable.
- `scripts/check_workflow.py` and its stable JSON/error contracts remain active.
- Existing project-owned files are changed only inside recognized managed
  blocks or exact approved targets.
- Codex, Hermes, and OpenClaw differences are isolated behind versioned Adapter
  descriptors rather than forked workflow semantics.

### Intentional breaking or fail-closed behavior

- A V4 package requires valid Kit, Graph, Catalog, schema, Adapter, archive, and
  coverage bindings; a handbook-only copy is not a valid installation.
- Duplicate IDs, dependency cycles, unreachable nodes, unknown schema majors,
  stale reports, and source-digest mismatch are blocking.
- Project and host mutation require separate exact Plans and single-use Grants.
- Host probing requires an initialized project evidence root and consumes its
  Grant before reading host state.
- Official three-platform release is all-or-nothing; one failing subject blocks
  `package seal --all`.
- Unverified packages remain usable only as explicitly labeled local-untrusted
  inputs and require human-owner authorization for adoption.

### Migration boundaries

Migration is dry-run first, stops on ambiguity, and never deletes source files,
legacy evidence, or user overrides. Rollback restores only targets covered by
the consumed Plan/Grant and cannot create an unplanned desired state.

## 8. Test and CI Impact

The Test Plan must add unit coverage for every schema, loader, graph predicate,
Catalog dependency rule, adapter contract, authority record, journal state,
deterministic serializer, archive rule, and error mapping.

Integration coverage must include:

- Fresh init, existing `AGENTS.md` merge, Doctor, upgrade, rollback, and V3
  migration for each official adapter.
- Shared lifecycle routing from Positioning through Retro/T3 paths.
- Skill duplicate and higher-precedence origin detection on all platforms.
- Crash injection at reservation/`CLAIMED`, every target `PENDING/DONE`, and
  `FINALIZING`/Receipt boundaries.
- Host-probe interruption, terminal Receipt creation, replay rejection, and
  separate host-activation authorization.
- Deterministic package reproduction across repeated builds and supported OS
  fixtures.
- Single- and three-adapter provenance, half-specified signature rejection,
  stale conformance rejection, and official/local-untrusted trust classes.
- Archive isolation and forbidden active-reference failures.

Verification ownership is explicit: unit tests under `tests/unit/` own the
corresponding `kit_*` schema/engine contracts; command and lifecycle behavior is
owned by `tests/integration/`; `tests/integration/test_kit_repository_canary.py`
owns exact-copy/source-digest preservation; `.github/workflows/workflow-ci.yml`
and `tests/integration/test_workflow_ci_contract.py` own required-lane wiring.
Platform values and package selection remain declarative Adapter/Kit/config
data; tests verify those bindings rather than redefining them.

Existing 95 tests remain regression gates. CI time and fixture count increase,
but core validation remains offline and no paid runtime is required.

## 9. Operational, Performance, and Cost Impact

- The CLI remains a short-lived local/CI process; no service is operated.
- Normal validation uses zero network bytes and no external database.
- Generated packages and temporary recovery data add bounded disk usage.
- Native platform probes and signature verification are explicit, timeout-
  bounded subprocesses.
- Performance regression checks must enforce the Spec p95 budgets; release runs
  record p99 and external wall-clock distributions.
- Runtime monetary cost remains zero for core V4 operations. CI consumption
  rises due to three platform fixture lanes and reproducibility builds.
- `dist/` is disposable generated output. Canonical source and retained
  evidence are not cleaned as build artifacts.

No deployment workflow is added. Shipping V4 means producing reviewed local
artifacts; publishing them requires separate authorization and release tooling.

## 10. Security, Privacy, and Authority Impact

Positive controls introduced or strengthened:

- Exact Plan digests and single-use immutable GrantConsumption records prevent
  replay and scope expansion.
- Write-ahead recovery with deterministic Receipts closes process-crash gaps.
- Host reads and host mutations are independently previewed and authorized.
- Paths are root-confined; traversal, unsafe symlinks, devices, duplicate
  targets, and unsafe archive members are rejected.
- Package provenance binds reviewed source, adapter subjects, conformance, and
  configured trust without circular hashes.
- Reports and events exclude credentials, prompts, source bodies, private data,
  and absolute home paths.

Residual risks and mitigations:

- Local evidence can expose managed-file preimages: keep it project-controlled,
  exclude it from packages, and sanitize before sharing.
- A configured authority or signature provider can be compromised: trust roots
  and provider commands are configuration, reviewed separately from engine
  code, and never treated as self-authenticating strings.
- A hostile higher-precedence Skill can shadow the Kit: Doctor and conformance
  verify effective origin/digest and fail closed.
- Crash recovery can encounter a third-party edit: stop all mutation and report
  exact backup, staged, and conflicting target paths for manual restoration.

The product introduces no required PII. Actor IDs remain opaque audit claims,
not authenticated identity by themselves.

## 11. Rollout and Rollback

Recommended rollout sequence:

1. Record the required ADRs and approve the implementation/test plans.
2. Add schemas and canonical loaders under TDD.
3. Add Graph, Catalog, routing, and coverage validation.
4. Add authority, Plan/apply/recover, Doctor, and operation evidence.
5. Add canonical Skills/templates and the three Adapter descriptors.
6. Add deterministic assembly, conformance, provenance, and sealing.
7. Add V3 migration and archive isolation.
8. Adopt only in isolated fixtures and an exact temporary repository copy. The
   canary must leave the source worktree and its root `AGENTS.md` byte-identical
   before producing the reviewed V4 release Candidate.

Rollback exists at three levels:

- Failed operation: recover from the durable journal and original preimages.
- Adopted project: apply an explicit rollback Plan tied to a retained Receipt.
- Repository release: revert through a new reviewed commit and retain prior Kit
  packages/locks; never rewrite evidence or Git history.

No rollout step deploys, publishes, commits, pushes, merges, or changes personal
host configuration automatically.

## 12. ADR Determination

Three ADRs are required before implementation because the choices establish
long-lived authority, safety, and distribution boundaries and have credible
alternatives:

1. **ADR-0003 — Canonical Workflow Kit compilation and declarative Adapter
   boundary.** Choose Policy + Graph + Catalog + schemas as authority and thin
   Skills/adapters as projections, instead of retaining the handbook or
   platform-specific packages as parallel sources of truth.
2. **ADR-0004 — Plan-bound authority with exclusive consumption and recoverable
   mutation.** Choose immutable single-use Grants, operation bundles, WAL states,
   and deterministic Receipts, instead of prompt confirmation, mutable grants,
   or best-effort file replacement.
3. **ADR-0005 — Deterministic multi-subject release provenance.** Choose
   assemble → conformance → subjects-based provenance → detached signature →
   seal, instead of embedding downstream archive digests or sharing one payload
   claim across platform packages.

ADR-0001 (Manifest/Policy authority) and ADR-0002 (Candidate tree review anchor)
remain valid upstream decisions and are not superseded.

Impact Analysis conclusion: implementation may proceed only after ADR-0003
through ADR-0005 and the V4 Plan/Test Plan are complete. No additional PRD or
Spec scope change is required.
