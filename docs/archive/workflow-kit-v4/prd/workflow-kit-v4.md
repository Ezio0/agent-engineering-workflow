# Agent Engineering Workflow Kit V4

> **Status**: Approved — revised technical design approved
> **Owner**: Project maintainers
> **Created**: 2026-08-11
> **Upstream positioning**: [`docs/roadmap/agent-workflow-kit.md`](../roadmap/agent-workflow-kit.md)
> **Gate**: Revised bilingual PRD/Spec/Impact independently approved with no
> P0/P1/P2 findings and confirmed by the Human owner on 2026-08-12.

## §1 Product Background

The upstream positioning identifies the V4 product problem. The repository has
strong workflow knowledge and an increasingly executable kernel: Policy,
Manifest, Candidate, Review, Receipt, CLI checks, and executable fixtures.
Adopting those capabilities in another project still requires a person to
understand the repository, identify authoritative documents, copy Skills,
construct configuration, and translate the process to an Agent platform.

That is a handbook consumption model, not a product adoption model. It causes
concrete failures:

- There is no single installation and initialization journey.
- Agents cannot reliably discover the next capability from long documents and
  overlapping Skills.
- Numbered historical handbook content, the V3.1 lifecycle, Policy, and older
  Skills all appear in active consumption paths.
- Most Skills copy substantial rules and can drift independently.
- Platform mappings explain concepts but do not produce installable packages.
- Users cannot mechanically prove that a project adopted the complete workflow.
- Upgrades require manual file comparison without compatibility or rollback.

V4 will therefore productize the existing system as an installable,
discoverable, composable, verifiable, and upgradeable cross-platform Agent
Workflow Kit. Graph Engineering defines Skill routing and evidence-backed state
transitions. It is an internal orchestration contract, not a standalone runtime
product.

The V4 product promise is:

> Install once, initialize a project, let the Agent discover the correct
> workflow capabilities, and prove that the project, Skills, Policy, Graph, and
> platform adapter are complete and compatible.

The official V4.0 platform baseline is **Codex, Hermes, and OpenClaw**. All
three are current production targets that V4 must deliver and verify, not
future adapter candidates. Other Agent platforms remain later extensions.

## §2 Target Users

The upstream WHO distinguishes users receiving direct V4.0 value from future
extension users.

| User type | Role | Description |
|---|---|---|
| Current | Experienced individual developer | Uses one or more coding agents but repeatedly copies rules, templates, and commands into each project |
| Current | Small-team maintainer | Needs multiple projects and agents to share documentation gates, review boundaries, and delivery evidence |
| Current | Workflow Kit maintainer | Needs to publish documentation, Skills, adapters, and compatibility data from authoritative sources |
| Current target | Codex, Hermes, and OpenClaw user | Already develops on one or more of the three platforms and needs equivalent workflow capabilities in this V4 release |
| Current target | Codex, Hermes, and OpenClaw Agent | Needs a machine-readable catalog describing which Skill to use, its inputs and outputs, and its failure routes |
| Future | Other Agent-platform user | Needs equivalent behavior on a platform beyond the V4.0 baseline, such as Claude Code |
| Future | Third-party adapter author | Needs to implement another platform or Skill and prove conformance |

V4 is not an introduction to software development or coding agents. Users are
expected to have selected a language, source-control workflow, and at least one
agent runtime.

## §3 User Stories

### US-1: Discover and understand the product

As a first-time visitor, I want one product entry explaining value, supported
platforms, installation, and project impact so that I do not need to read the
entire handbook first.

- [ ] The README first screen presents value, shortest adoption path, support
      matrix, and safety boundaries.
- [ ] The support matrix marks Codex, Hermes, and OpenClaw as officially
      supported in V4.0, not experimental or planned.
- [ ] Installation, initialization, Doctor, upgrade, and rollback are reachable
      from the same entry.
- [ ] Handbook, Workflow Kit, Graph, Skill, and Adapter have one vocabulary.

### US-2: Initialize a project

As a coding-agent user, I want a stable initialization path that creates or
merges the correct project instructions, Manifest, Policy/Graph bindings,
Skills, and templates.

- [ ] Initialization previews every project-relative create or update target.
- [ ] Dry-run makes no file changes.
- [ ] Unknown content is never overwritten.
- [ ] Doctor can run immediately after initialization.
- [ ] The result records Kit, Policy, Graph, Catalog, and Adapter versions.

### US-3: Let an Agent discover the correct Skill

As a project Agent, I want a machine-readable Skill Catalog so that task, Tier,
workflow state, and platform capabilities determine the next Skill without
scanning the full handbook.

- [ ] Every Skill declares stable identity, version, triggers, inputs, outputs,
      dependencies, role, evidence, and failure state.
- [ ] Catalog validation detects missing dependencies, cycles, duplicates, and
      incompatible versions.
- [ ] Skills do not copy Policy thresholds or user/environment data.
- [ ] Routing is explainable and repeatable for the same state.

### US-4: Execute the complete delivery workflow

As a contributor, I want Agents to compose workflow capabilities from
requirements through delivery evidence instead of navigating a handbook.

- [ ] The V4 capability matrix covers Positioning, PRD, Spec, Impact, ADR,
      Plan, Test Plan, Implementation, Verification, Candidate, Independent
      Review, Commit Receipt, Retro, T3 Incident, Governance, and
      Pre-execution Guard.
- [ ] Every capability maps to a lifecycle node and structured artifact.
- [ ] Missing upstream gates stop downstream Skills with remediation.
- [ ] Candidate remains the immutable boundary after mutable execution.

### US-5: Verify adoption health

As a project maintainer, I want a Doctor check that reports incomplete adoption,
drift, missing Skills, incompatible versions, and safe remediation.

- [ ] Doctor covers project instructions, Manifest, Policy, Graph, Schemas,
      Skills, Adapter, and templates.
- [ ] Output distinguishes pass, warning, failure, and unknown states.
- [ ] Every failure reports subject, observed state, expected constraint, and
      safe remediation.
- [ ] Doctor runs offline by default and does not read sensitive configuration
      outside the project boundary.

### US-6: Upgrade without destroying project customization

As an existing adopter, I want to preview and apply a Workflow Kit upgrade while
preserving explicit project overrides and historical evidence.

- [ ] Upgrade produces compatibility, change-plan, and rollback information.
- [ ] It distinguishes upstream-managed, project-overridden, and conflicted
      content.
- [ ] Historical Candidate, Review, Receipt, Incident, and Retro records are
      never rewritten.
- [ ] Incompatible upgrades stop for an explicit migration decision.

### US-7: Receive equivalent cross-platform behavior

As a team using Codex, Hermes, and OpenClaw, I want platform adapter packages
that preserve the same Policy, Graph, Schemas, and Skill semantics across all
three platforms.

- [ ] V4 ships official Codex, Hermes, and OpenClaw adapter packages.
- [ ] All three adapters pass the same conformance fixtures plus their own
      install, Doctor, and first-task smoke tests.
- [ ] Adapters declare supported, degraded, and unsupported capabilities.
- [ ] Adapters cannot redefine Tier, approval, Candidate, or irreversible-action
      boundaries.
- [ ] Unsupported capabilities fail closed or require a human step.

### US-8: Publish and verify the Workflow Kit

As a Kit maintainer, I want versioned packages generated from authoritative
sources so that documentation, Skills, Adapters, and CLI behavior do not drift.

- [ ] Release generation binds artifacts to declared source files.
- [ ] Packages include versions, checksums, compatibility, and release notes.
- [ ] CI detects generated drift, missing Skill coverage, and adapter mismatch.
- [ ] An isolated fixture passes install, first-run, and upgrade smoke tests.

### US-9: Migrate safely from V3

As a V3 adopter, I want explicit migration guidance that adopts V4 packaging
without fabricating historical state.

- [ ] Migration recognizes V3.1 Manifest, Policy, and evidence records.
- [ ] Dry-run reports ambiguity.
- [ ] Legacy records stay read-only; V4 starts from a new task state.
- [ ] Archived handbook links provide understandable migration guidance.

## §3.x Critical User Journeys

### CUJ-1: First adoption in a new project

```text
Discover product
→ select the Codex, Hermes, or OpenClaw Adapter
→ preview installation
→ initialize Project Kit
→ run Doctor
→ Agent loads project entry and Skill Catalog
→ create first Manifest-bound task
```

### CUJ-2: Agent delivers a feature

```text
Task input
→ Workflow Entry Skill
→ Classify/Tier route
→ Authoring Skills
→ Implementation/Verification Skills
→ Candidate Skill
→ Independent Review Skill
→ Authorized Commit + Receipt
→ Retro
```

### CUJ-3: Existing project adopts V4

```text
Inspect existing instructions and .workflow
→ migration report
→ identify overrides and conflicts
→ human approval
→ write V4 bindings and Skills
→ Doctor
→ start a new V4 task
```

### CUJ-4: Upgrade Workflow Kit

```text
Read current Kit lock
→ select target version
→ compatibility and diff analysis
→ dry-run
→ human approval
→ atomic apply or safe stop
→ Doctor + smoke test
→ retain Upgrade Receipt
```

### CUJ-5: Maintainer publishes an adapter package

```text
Update canonical sources
→ validate Skill coverage
→ generate Codex/Hermes/OpenClaw Adapters and distribution packages
→ conformance tests
→ install/upgrade fixtures
→ Candidate/Review/Commit Receipt
→ publish version and compatibility matrix
```

## §4 Functional Requirements

### FR-1: Workflow Kit bundle contract (US-1, US-2, US-8)

Define a versioned Kit manifest listing Policy, Graph, Schemas, Skills,
Templates, Adapters, CLI compatibility, and release metadata. Content digests
bind listed artifacts and Doctor rejects missing or substituted content.

### FR-2: Authoritative sources (US-3, US-8)

Policy owns rule data, Graph owns routing and state transitions, and Schemas own
artifact structure. Handbook, Skills, Adapters, and generated reference material
must not redefine those rules. CI detects duplicate definitions and drift.

### FR-3: Skill Catalog (US-3, US-4)

Provide a machine-readable Catalog. Each Skill declares ID, display name,
version, purpose, triggers, Tier, upstream state, input/output artifacts, role,
dependencies, invocation, validation, evidence, success state, failure state,
and compatibility range.

### FR-4: Thin Skill contract (US-3, US-4)

A Skill executes one bounded capability and does not copy the full handbook. It
references canonical sources, invokes CLI checks, produces structured artifacts,
and stops on missing gates, authority, evidence, or dependencies.

### FR-5: Capability coverage matrix (US-4, US-8)

Map each required lifecycle node to its Skill, template, CLI, evidence Schema,
tests, and platform support. Missing implementation blocks release. If Codex,
Hermes, or OpenClaw lacks required support, a declared safe degradation, or a
human handoff, that platform's release check fails.

### FR-6: Initialization and adoption (US-2, US-9)

Support new and existing projects with plan preview, dry-run, exact target
boundary, conflict detection, recoverable writes, atomic application, and final
Doctor validation.

### FR-7: Project Kit templates (US-2)

Initialization creates or merges project Agent instructions, `.workflow`
configuration, Manifest templates, Kit lock, selected Adapter, Skill bindings,
and required document templates. Upstream-managed and project-owned content are
distinguishable.

### FR-8: Doctor/Health Check (US-5)

Produce stable human and machine reports for installation integrity, version
compatibility, Skill dependencies, source bindings, platform capabilities,
project overrides, drift, Manifest health, and minimum smoke tests.

### FR-9: Graph as Skill orchestration contract (US-3, US-4)

Graph defines state, Skill nodes, legal transitions, evidence conditions, human
gates, and bounded cycles. The minimum product needs explainable routing for
adoption and canonical delivery; a persistent distributed scheduler is not
required.

### FR-10: Platform Adapters (US-7)

Adapters map canonical Skills and project entry instructions to platform
discovery, tools, and approval mechanics. Every adapter declares capabilities
and passes shared conformance fixtures. V4.0 must provide official Codex,
Hermes, and OpenClaw adapters while preserving each platform's native install,
instruction-discovery, tool, and authorization mechanics. Platform-specific
data remains in adapter configuration and never enters core engine logic.

### FR-11: Version lock and compatibility matrix (US-5, US-6, US-8)

Projects record Kit, Policy, Graph, Schema, Catalog, and Adapter versions.
Compatibility distinguishes direct upgrade, migration-required, and unsupported
combinations. Unknown combinations are not automatically upgraded.

### FR-12: Upgrade and rollback (US-6)

Support target selection, diff preview, override protection, conflict
classification, dry-run, atomic apply, recovery, Doctor, and Upgrade Receipt.
Rollback restores managed files and bindings, not user business commits.

### FR-13: Archive and redirect historical handbook content (US-1, US-9)

Move or isolate superseded numbered content behind an explicit archive boundary
while preserving history and migration guidance. Active Skills cannot depend on
archived content as execution authority.

### FR-14: Distribution packages (US-1, US-7, US-8)

Generate separate versioned Codex, Hermes, and OpenClaw packages containing
installation guidance, Kit manifest, relevant Skills/Adapter, Schemas,
Templates, compatibility, and checksums. Packages contain no user- or
environment-specific data.

### FR-15: Migration (US-6, US-9)

Recognize V3 projects, propose V4 bindings and Skill migration, surface unknown
state, and preserve historical evidence. Migration cannot infer approval,
fabricate Candidate records, or present legacy sessions as V4 graph execution.

### FR-16: Product documentation and shortest path (US-1)

Provide concept, install, initialize, platform selection, first task, Doctor,
upgrade, troubleshooting, safety, Skill authoring, and Adapter authoring guides.
Quickstart is executed against a clean fixture.

## §5 Non-Functional Requirements

The upstream WHY NOW prioritizes adoption and drift control over a general
runtime.

| Dimension | Requirement |
|---|---|
| Performance | Offline Doctor, Catalog lookup, and static validation must be suitable for frequent local and CI use; approved budgets belong in Test Plan/Policy |
| Security | Least privilege, preview before writes, project-boundary reads, and preserved explicit authority for irreversible actions |
| Privacy | No identity, private path, credential, prompt transcript, or business data in packages, fixtures, or shared logs |
| Extensibility | New Skills and Adapters extend versioned contracts and conformance tests without inserting platform data into engine logic |
| Observability | Adoption, checks, routing, upgrade, and migration produce structured local events and stable outcomes |
| Rollback | Initialize, upgrade, and migration support dry-run, conflict stop, and recovery without rewriting evidence or business commits |

Core correctness remains verifiable without network access. Network use is an
explicit option for package download, version lookup, or platform services.

## §6 Data Migration

V4 migrates project configuration, Skill bindings, and package structure, not
user business databases.

1. **Backup**: retain content, digest, and source version for managed files that
   will change, without copying secrets.
2. **Transformation**: map V3.1 Manifest/Policy and platform guidance into Kit
   lock, Catalog bindings, Graph binding, and Adapter capability report;
   unresolved values remain explicit.
3. **Dry-run**: report create, update, keep, conflict, archive, and block without
   writing.
4. **Validation**: run Doctor, Manifest, Skill dependency, adapter smoke, and
   repository hygiene checks.
5. **Rollback**: restore managed files and version binding while preserving new
   user business work.

Historical Candidate, Review, Receipt, Incident, Retro, and Git records remain
read-only evidence.

## §7 Data Observability

The product emits queryable local structured records for Doctor, upgrades,
diagnostics, and compatibility. Nothing is uploaded by default.

| Data flow | Producer | Consumer | Example question |
|---|---|---|---|
| Kit installation record | Initialization/migration | Doctor/upgrade | Which components and versions are installed? |
| Skill resolution record | Workflow Entry/Graph | Task report/debugging | Why was this Skill selected? |
| Conformance result | Adapter/Skill CI | Release gate | Which capability is incompatible? |
| Upgrade Receipt | Upgrade | Doctor/rollback | Which managed files changed between versions? |
| Migration report | V3→V4 dry-run/apply | Human approval | What conflicts or unknowns remain? |

Local machine-readable CLI output supports the core queries without requiring
an external database or analytics service.

## §8 Frontend Changes

V4 has no graphical frontend. The interfaces are README, CLI, generated files,
and error messages.

- Plans show exact `CREATE`, `UPDATE`, `KEEP`, `CONFLICT`, and `BLOCK` actions.
- Dry-run ends with an explicit statement that no files changed.
- Doctor uses stable `PASS`, `WARN`, `FAIL`, and `UNKNOWN` states.
- Upgrade conflicts identify file, conflict type, upstream version, and safe
  choices.
- Human and machine output express the same result.
- Chinese and English documentation entries are equivalent; stable field names
  remain English while explanation text may be localized.
- Evidence timestamps retain timezone-aware ISO 8601 values.

## §9 Risks

| Risk | Severity | Mitigation |
|---|---|---|
| V4 becomes a general Graph Runtime | High | Installation, Catalog, Doctor, Adapters, and distribution are P0; advanced execution is later |
| Too many Skills cause trigger collisions | High | State-aware Catalog routing and consolidation of tightly coupled capabilities |
| Thin Skills lack enough local context | Medium | Minimum self-contained contract, routed references, and standalone fixtures |
| Active Skills still depend on historical handbook | High | Archive scan, dependency validation, CI drift gate, release block |
| Adapter semantics differ | High | Capability matrix, shared sources, conformance fixtures, fail closed |
| Initialization or upgrade overwrites customization | Critical | Managed/override boundary, dry-run, digests, conflict stop, backup, Receipt |
| Packages drift from source | High | Reproducible generation, checksums, clean-generation CI, version lock |
| Product entry still requires extensive reading | Medium | Quickstart designed around first successful task and progressive disclosure |
| Local records expose sensitive context | High | Minimal structured fields, redaction, local default, no prompt or credential capture |
| Different platform capability models cause semantic drift | High | Treat all three platforms as release gates; use shared fixtures, adapter capability matrices, and fail-closed degradation |

## §10 Non-Goals

- No general distributed Agent runtime; adoption and capability delivery are the
  product value.
- No full persistent Graph executor; minimum V4 needs explainable routing and
  mechanical validation.
- No replacement for Codex, Hermes, or OpenClaw; adapters map workflow capabilities.
- No official V4.0 support for platforms beyond Codex, Hermes, and OpenClaw;
  later releases or third-party adapters extend the baseline.
- No replacement for Jira, Linear, Kanban, GitHub Issues, or source control.
- No IDE or chat UI; CLI, project files, and platform entry points cover V4.
- No automatic Commit, Push, Merge, Deploy, Release, or external messages.
- No automatic admission of arbitrary third-party Skills into the official
  Catalog before a supply-chain trust model exists.
- No default upload of usage telemetry.
- No rewriting of Git history or V3 evidence.

## §11 Acceptance Criteria

- [ ] Functional: a clean fixture completes plan, initialize, Doctor, first
      Skill route, and Manifest check.
- [ ] Functional: a V3 fixture produces a migration dry-run and completes V4
      adoption after approval.
- [ ] Functional: the Catalog covers required lifecycle capabilities with no
      missing, cyclic, or incompatible dependencies.
- [ ] Functional: official Codex, Hermes, and OpenClaw Adapters all pass the
      same conformance fixtures.
- [ ] Functional: each official platform passes install, Doctor, first Skill
      route, and safe-stop smoke tests.
- [ ] Functional: upgrade distinguishes managed, overridden, and conflicted
      content and produces an Upgrade Receipt.
- [ ] Architecture: Policy, Graph, and Schemas are machine-rule authorities;
      active Skills do not copy rule data.
- [ ] Architecture: Graph routes Skills and evidence states without becoming a
      general scheduler.
- [ ] Performance: initialize dry-run, Doctor, and Skill routing meet approved
      Test Plan/Policy budgets.
- [ ] Testing: unit, integration, install, migration, upgrade, conformance,
      tamper, and recovery scenarios pass.
- [ ] Testing: strict bilingual, neutrality, Schema, Catalog, generated drift,
      and repository hygiene checks pass.
- [ ] Migration: V3 evidence remains byte-identical and no approval or execution
      record is fabricated.
- [ ] Rollback: failure fixtures restore managed files and retain business work.
- [ ] Security: irreversible actions retain explicit authority boundaries.
- [ ] Documentation: a user completes install, initialize, Doctor, and first
      task without reading the historical handbook.
- [ ] Release: official packages include manifest, checksums, compatibility,
      install guidance, and smoke evidence.
- [ ] Release: package assembly, sealing, and report recovery distinguish the
      primary operation, durable observation, artifact completeness, trust,
      and official-release eligibility without allowing a record to prove its
      own persistence.
- [ ] Recovery: interrupted package-report publication is recoverable only
      through the explicit output-scoped API and never overwrites a different
      occurrence or changes the original operation result.

## §12 Observability Requirements

V4 observability uses local structured events, Receipts, and machine-readable
reports by default, without mandatory external telemetry.

### §12.1 New events

| Event | Trigger | Key metadata | Purpose | Priority |
|---|---|---|---|---|
| `workflow_kit_plan_created` | Init/migrate/upgrade dry-run | operation, current_version, target_version, create_count, update_count, conflict_count, blocked | Approval preview and plan coverage | P0 |
| `workflow_kit_initialized` | Atomic initialization finishes | kit_version, policy_version, graph_version, catalog_version, adapter_id, result | Adoption proof | P0 |
| `workflow_doctor_completed` | Doctor finishes | kit_version, adapter_id, pass_count, warn_count, fail_count, unknown_count, result | Health and compatibility | P0 |
| `workflow_skill_resolved` | Skill selected or rejected | task_id, state, tier, skill_id, skill_version, decision, reason_code | Explain routing | P0 |
| `workflow_transition_evaluated` | Router produces one unique final transition decision | task_id, transition_id, source_state, target_state, transition_result, evidence_ids | Final transition evidence; internal candidate checks do not emit events | P0 |
| `workflow_kit_upgrade_completed` | Upgrade completes or safely stops | from_version, to_version, result, changed_count, conflict_count, receipt_id | Upgrade audit/rollback | P0 |
| `workflow_migration_completed` | V3→V4 migration completes or blocks | source_version, target_version, result, unresolved_count, report_id | Migration audit | P1 |
| `workflow_conformance_completed` | Skill/Adapter conformance finishes | component_id, component_version, fixture_set, pass_count, fail_count, result | Release gate | P0 |
| `workflow_package_completed` | Eligible package assembly, sealing, or report-recovery invocation reaches a handled terminal result | operation, action, attempt_id, report_id, result, reason_code, artifact_complete, trust_state; recovery only: original_persistence_state and original_report_present | Package audit and release-evidence recovery without self-attestation | P0 |

### §12.2 Reused records

Reuse V3.1 Validation Report, Candidate, Review, Receipt, and Incident records as
lifecycle evidence rather than duplicating them as events. V4 events reference
those records by evidence ID or digest.

### §12.3 Event schema

No database table is required. Events use versioned JSON Schema and JSON
Lines/structured CLI output. Common fields are `schema_version`, `event_id`,
`event_name`, `occurred_at`, `task_id`, `kit_version`, `component_version`,
`result`, `reason_code`, and `metadata`. Retention and indexing belong in Spec.

Event delivery has two distinct forms. Every eligible invocation returns a
schema-valid `events[]` in its terminal JSON response. A read-only command
does not mutate the project merely to persist an event. Durable package
observation uses the caller-authorized package output; other persistence is
allowed only through a Plan-bound observation sink whose event allowlist,
schema digest, Policy binding, path, and retention limit are explicitly
authorized. Reaching a sink limit or failing an append is `E_WRITE`; records
are never silently truncated or deleted.

Eligibility is operation-specific and excludes errors before a complete
request, safe path, and required output-filesystem capability are established.
For `assemble`, `seal`, and `seal_all`, eligibility begins only after the
immutable claimed occurrence record is durable. For ordinary report recovery
it begins after the existing claimed record is fully verified; for abandonment
it begins after the immutable abandoned disposition is durable.
Pre-eligibility failures return only the standard CLI failure envelope with
`events: []` and are
excluded from event-path coverage. After eligibility, plan/init/Doctor/upgrade/
migration/conformance/package commands return one mapped event; route returns
`workflow_skill_resolved` followed by zero or one
`workflow_transition_evaluated`; rollback and host operations return no Kit
event because their Receipt/report is the approved record.

Event metadata is conditional on the root `result`. Identity/context fields
required to enter eligibility are always present. Fields not yet knowable on a
failed or blocked path are explicitly null, while success requires all fields
needed to prove that event's result. A selected Skill is exactly a successful
resolution; a rejected Skill is failed or blocked and has a stable reason. A
transition event uses `transition_result`, whose allowed/blocked/rejected value
must agree with the root result. For package events,
`assemble|seal|seal_all` requires `action=execute` and cannot contain
original-persistence fields; `operation=report_recover` requires action
`recover|abandon_unclaimed` and both `original_persistence_state` and
`original_report_present`.

Response events use command-defined order. Route emits Skill resolution first
and the unique final transition decision second. Event-sequence digests hash
the ordered canonical projections containing `projection_version`,
`event_schema_version`, event name, result, reason code, and validated metadata;
volatile IDs and timestamps are excluded.

Package reports and events do not self-attest. The immutable PackageReport
contains the primary result, deterministic event facts, artifact facts, trust
facts, Gate inputs/results, and `artifact_complete`; it contains neither its
own persistence outcome nor official-release eligibility. The full original
package event is a separate immutable occurrence record. An external
validation result derives persistence and official eligibility from the exact
on-disk report and event, occurrence journal, trust and source/conformance/
provenance Gates, and any required authorized observation result.

`assemble` is never official. A `seal` or `seal_all` artifact is official only
when its primary operation succeeded, the artifact is complete, trust is
verified, every release Gate passes, and the original report and event have a
durable verified publication record. `report_recover` may restore those
conditions for the original seal occurrence but is never itself an official
package operation. Abandonment creates no PackageReport and cannot make an
artifact eligible.

### §12.4 Acceptance criteria

- [ ] Every P0 event fires on all success, failure, conflict, and safe-stop
      paths, with 100% path coverage as the target.
- [ ] Unit tests validate schema, required fields, enums, and redaction.
- [ ] Integration tests validate init, Doctor, routing, upgrade, and conformance
      event sequences.
- [ ] Codex, Hermes, and OpenClaw each validate initialization, Doctor, first
      Skill route, and safe-stop event sequences.
- [ ] Observation-write failure cannot turn a failed operation into success or
      bypass a safety stop.
- [ ] Eligible package paths cover success, failure, conflict, safe-stop,
      partial report/event publication, concurrent recovery, and recovery at
      every durable-state boundary.
- [ ] Pre-eligibility request, path, and output-filesystem failures produce no
      Kit event or PackageReport, return `events: []`, and cannot be recovered
      as eligible work.
- [ ] Official validation re-reads durable report, event, journal, trust, and
      Gate evidence; it never trusts a report's claim about its own persistence
      or eligibility.
- [ ] Referenced Receipt/evidence IDs resolve through local validation.

### §12.5 Privacy

- Do not record prompt transcripts, source content, environment variables,
  credentials, personal names, absolute home paths, or business data.
- Convert shared paths to project-relative form.
- Actor IDs are non-secret audit claims and contain no email, phone, or token.
- Records remain project-controlled by default; upload is adapter-specific and
  opt-in.
- Fixtures and release validation use fictional, neutral data.

## §13 References

- Positioning and roadmap:
  [`docs/roadmap/agent-workflow-kit.md`](../roadmap/agent-workflow-kit.md)
- Previous PRD:
  [`docs/prd/core-workflow-stabilization.md`](core-workflow-stabilization.md)
- Current lifecycle:
  [`docs/workflow/core-lifecycle.md`](../workflow/core-lifecycle.md)
- Current Policy: [`config/workflow-policy.json`](../../config/workflow-policy.json)
- V4 Manifest: [`/.workflow/manifest.json`](../../.workflow/manifest.json)
- Product decision: the Human owner confirmed that the repository must become
  a deliverable product rather than remain primarily a handbook.
- Kanban exemption: `kanban.md` points to an external task system. The local
  task ID is `WORKFLOW-KIT-V4`; implementation requires a formal task binding or
  an explicit exemption.
- The unapproved Graph-only draft is superseded by this PRD and is not a valid
  Spec input.
