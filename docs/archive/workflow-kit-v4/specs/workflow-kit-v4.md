# Agent Engineering Workflow Kit V4 — Technical Specification

> **Status**: Approved — revised technical design approved
> **Owner**: Project maintainers
> **Created**: 2026-08-11
> **Upstream PRD**: [`docs/prd/workflow-kit-v4.md`](../prd/workflow-kit-v4.md)
> **Gate**: This exact bilingual PRD/Spec/Impact revision passed independent
> review with no P0/P1/P2 findings and was re-approved by the Human owner on
> 2026-08-12.

## §1 Overview

Workflow Kit V4 compiles one platform-neutral workflow contract into an
installable project kit and three official platform adapters for Codex, Hermes,
and OpenClaw. Developers, coding Agents, maintainers, and CI invoke it through
an offline Python CLI. The three Agent runtimes consume generated project
instructions and thin Skills; none of them becomes the workflow source of
truth.

```mermaid
flowchart LR
    M["Maintainer / CI"] --> CLI["Workflow Kit CLI"]
    D["Developer"] --> CLI
    CLI --> C["Canonical Policy + Graph + Schemas + Catalog"]
    CLI --> P["Project Kit (.workflow + .agents/skills + AGENTS.md)"]
    P --> CA["Codex Adapter"]
    P --> HA["Hermes Adapter"]
    P --> OA["OpenClaw Adapter"]
    CA --> X["Codex"]
    HA --> H["Hermes"]
    OA --> O["OpenClaw"]
    X --> E["Manifest-bound evidence"]
    H --> E
    O --> E
    E --> CLI
```

The design extends the existing standard-library-only validator. It does not
require a daemon, database, hosted control plane, or network connection for
correctness. Platform-native commands remain execution surfaces; the Kit CLI
owns installation, validation, routing decisions, package generation, and
portable evidence.

## §2 Goals

These goals derive from PRD FR-1 through FR-16 and the Positioning underlying
logic:

1. **Three-platform conformance:** Codex, Hermes, and OpenClaw each pass 100%
   of required shared lifecycle fixtures and their platform smoke suite before
   an official V4 package can be produced.
2. **Deterministic adoption:** for identical source version, adapter, project
   snapshot, and options, `plan`, `init`, `doctor`, and `package` produce the
   same normalized result and content digests on macOS and Linux fixtures.
3. **Complete capability coverage:** every required lifecycle node maps to at
   least one Catalog Skill, Graph route, artifact contract, verification check,
   and supported/safe-degraded behavior on all three official adapters.
4. **Safe mutation:** 100% of project or host mutations require a prior plan;
   unknown conflicts stop without partial writes, and every applied operation
   has a machine-readable Receipt or recovery record.
5. **Interactive local performance:** Catalog and route p95 stay below 250 ms,
   while plan and Doctor p95 stay below 1 second on the approved medium fixture
   defined in §9.

## §3 Non-Goals

This section implements, without expanding, PRD §10 and Positioning
ANTI-POSITIONING:

- **No general Agent runtime or scheduler.** Codex, Hermes, and OpenClaw execute
  turns and tools; V4 only supplies workflow contracts and routing decisions.
- **No persistent distributed Graph executor.** V4 evaluates legal transitions
  locally because persistence, queues, joins, and distributed recovery are not
  required for the approved adoption journey.
- **No official fourth platform.** Platforms beyond Codex, Hermes, and OpenClaw
  use the public adapter contract but are not V4.0 release gates.
- **No IDE, chat, task-management, or source-control replacement.** The CLI and
  project files integrate with those products without owning their state.
- **No automatic irreversible action.** Commit, push, merge, deployment,
  release publication, external messages, and host-config mutation remain
  separately authorized operations.
- **No central telemetry service.** Structured events remain local by default;
  an adapter may export them only under an explicit project-owned setting.
- **No historical evidence rewrite.** Migration never fabricates or edits V3
  Candidate, Review, Receipt, Incident, or Retro state.

## §4 Architecture

### 4.1 Component and data-flow architecture

```mermaid
flowchart TB
    subgraph Source["Canonical source tree"]
      KM["Kit Manifest"]
      WP["Workflow Policy"]
      WG["Workflow Graph"]
      SC["Skill Catalog"]
      JS["JSON Schemas"]
      SK["Canonical thin Skills"]
      AT["Adapter descriptors + templates"]
    end

    subgraph Engine["Platform-neutral Python engine"]
      LD["Loaders + schema validation"]
      CV["Coverage validator"]
      RT["Graph router"]
      PL["Plan / apply / recover"]
      DR["Doctor"]
      PK["Deterministic packager"]
      EV["Structured event writer"]
    end

    subgraph Outputs["Generated outputs"]
      PJ["Adopted project kit"]
      DC["dist/codex"]
      DH["dist/hermes"]
      DO["dist/openclaw"]
      RC["Plans / lock / receipts / reports"]
    end

    Source --> LD
    LD --> CV
    LD --> RT
    LD --> PL
    CV --> DR
    RT --> DR
    PL --> PJ
    PK --> DC
    PK --> DH
    PK --> DO
    PL --> RC
    DR --> RC
    PK --> RC
    Engine --> EV
```

Canonical sources are hand-authored and versioned. Generated outputs never
become inputs to compilation. All loaders reject unknown schema majors,
out-of-root paths, duplicate IDs, invalid digests, and cross-source version
mismatches.

### 4.2 Module boundaries

| Module | Responsibility | Data owned |
|---|---|---|
| `core/kit_manifest.py` | Load and validate the bundle contract and version bindings | Immutable in-memory Kit model |
| `core/skill_catalog.py` | Load Skills, validate dependencies, and build capability index | Catalog model and dependency graph |
| `core/workflow_graph.py` | Validate nodes/transitions and resolve allowed next capabilities | Graph model; no session state |
| `core/adapter_contract.py` | Validate adapter capability declarations and render mappings | Adapter model and render context |
| `core/kit_authority.py` | Validate plan-bound grants and bootstrap-owner establishment | AuthorityGrant and consumption state |
| `core/kit_planner.py` | Diff desired kit against project/host state and apply atomic plans | Plan, backup map, apply Receipt |
| `core/kit_doctor.py` | Run integrity, compatibility, drift, and smoke checks | Doctor report |
| `core/kit_packaging.py` | Build reproducible platform directories and archives | Package manifest and checksums |
| `core/kit_provenance.py` | Bind conformance and release provenance to exact source/package digests | Conformance and provenance models |
| `core/kit_archive.py` | Audit legacy handbook isolation, successor mappings, and active references | Archive map and audit report |
| `core/kit_migration_v4.py` | Convert V3 bindings without changing historical evidence | Migration plan/report |
| `core/kit_events.py` | Validate and append privacy-safe JSONL events | Local event records |
| existing `core/workflow_*` | Tier, Manifest, Candidate, Review, Receipt validation | Existing lifecycle records |

The new modules receive paths, policy values, platform IDs, thresholds, and
clock functions as arguments. Platform names and path mappings live in adapter
descriptors, not branching business logic.

### 4.3 Canonical and generated repository layout

```text
config/
  workflow-policy.json
  workflow-kit.json
  workflow-graph.json
  skill-catalog.json
  release-validation-reason-order.json
  schemas/
    kit-manifest.schema.json
    workflow-graph.schema.json
    skill-catalog.schema.json
    adapter.schema.json
    kit-plan.schema.json
    kit-lock.schema.json
    kit-event.schema.json
    authority-grant.schema.json
    grant-consumption.schema.json
    host-probe-request.schema.json
    host-probe-report.schema.json
    package-payload-manifest.schema.json
    package-set-request.schema.json
    package-report.schema.json
    report-persistence-result.schema.json
    package-occurrence-record.schema.json
    package-capability-proof.schema.json
    release-validation-result.schema.json
    conformance-report.schema.json
    provenance.schema.json
    archive-map.schema.json
adapters/
  codex/adapter.json
  hermes/adapter.json
  openclaw/adapter.json
  <adapter>/templates/...
skills/<skill-id>/SKILL.md
templates/project/...
core/kit_*.py
scripts/manage_workflow_kit.py
tests/fixtures/workflow-kit/...
dist/                         # generated, never canonical
```

An adopted project receives only selected, managed files:

```text
AGENTS.md                     # bounded generated/merged workflow entry block
.agents/skills/<skill-id>/... # shared project Skill payload
.workflow/
  manifest.json               # active task, existing lifecycle contract
  kit-lock.json               # installed component versions and digests
  graph.json                  # bound graph or canonical content copy
  catalog.json                # bound Catalog or canonical content copy
  adapters/<platform>.json    # selected adapter capability report
  authority/grants/           # immutable accepted AuthorityGrant copies
  authority/consumptions/     # one exclusive immutable reservation per Grant
  events/events.jsonl         # local append-only structured events
  receipts/                   # init/upgrade/migration operation receipts
  evidence/host-probes/       # requests, sanitized reports, read-only operation journals
  recovery/<operation-id>/    # write-ahead journal, staged files, preimages
```

Project-owned content outside explicit managed blocks remains untouched.

### 4.4 Adapter contracts

All adapters render from the same Catalog and use `.agents/skills` as the
portable project Skill payload. Their differences are declarative:

| Adapter | Native project entry | Effective precedence relevant to V4 | Host activation |
|---|---|---|---|
| Codex | Root/nested `AGENTS.md` | Descriptor enumerates every discovered project/personal Skill root and rejects ambiguous duplicate IDs whose effective origin cannot be proven | None for project mode |
| Hermes | `AGENTS.md` or higher-priority existing `.hermes.md` integration block | Hermes local Skills override `external_dirs`; writable external Skills can be changed by `skill_manage`, so V4 requires origin/digest probing and a read-only policy for managed Kit Skills | Separate plan invokes native `hermes config get/set skills.external_dirs`, verifies the round trip, and never edits YAML directly |
| OpenClaw | Workspace `AGENTS.md` | `<workspace>/skills` overrides `<workspace>/.agents/skills`; descriptor declares remaining roots and collision behavior | If workspace differs, separate previewed install/copy to the caller-selected workspace |

An adapter descriptor declares `entry_files`, ordered `skill_roots`,
`precedence`, `duplicate_policy`, `resolved_origin_probe`, `mutation_policy`,
`runtime_probe`, `activation_mode`, `invocation_syntax`, `authority_mapping`,
`unsupported_capabilities`, `safe_degradation`, `minimum_version`, and template
digests. The capability matrix may declare `native`, `mapped`,
`human_required`, or `unsupported`. `unsupported` on a required V4 capability
blocks the official package. Duplicate IDs, an unexpected higher-precedence
origin, a writable managed Skill, or an unverified runtime version block Doctor
and conformance.

### 4.5 Planning, application, and recovery flow

```mermaid
stateDiagram-v2
    [*] --> Planned: plan generated
    Planned --> Blocked: conflict / incompatible / unsafe path
    Planned --> Claimed: durable bundle + exclusive Grant reservation
    Claimed --> Prepared: reconciled journal + unchanged preimages
    Claimed --> Recovering: reconciliation / validation failure
    Prepared --> Applying: begin target WAL
    Prepared --> Recovering: explicit abort before writes
    Applying --> Finalizing: all writes + Doctor pass
    Finalizing --> Applied: durable Receipt then terminal journal
    Applying --> Recovering: write or validation failure
    Finalizing --> Recovering: finalization validation failure
    Recovering --> Recovered: restore managed preimages
    Applied --> RolledBack: explicit rollback Receipt
    Blocked --> [*]
    Recovered --> [*]
    RolledBack --> [*]
```

The planner normalizes paths, hashes existing and desired content, and labels
each operation `create`, `update-managed`, `merge-managed-block`, `keep`,
`conflict`, or `host-activation`. A user-owned `AGENTS.md` without Kit markers
receives one appended managed block; a block whose digest matches the Lock is
updated; damaged markers, a user-modified managed block, duplicate blocks, or
ambiguous structure are conflicts.

Application requires a saved Plan, an applicable immutable AuthorityGrant, and
unchanged preimages. Before the first target write it materializes and fsyncs a
recovery bundle at `.workflow/recovery/<operation-id>/` containing immutable
Plan and Grant copies, content-addressed preimages, desired staged files, and a
bundle digest. It then exclusive-creates and fsyncs exactly one immutable
`authority/consumptions/<grant-id>.json` reservation bound to that bundle,
Grant, Plan, and operation ID, and atomically writes/fsyncs journal state
`CLAIMED`. An existing reservation blocks replay but permits reconciliation or
recovery of that same operation. If the process crashes after reservation but
before `CLAIMED`, `recover --operation-id` reconstructs and fsyncs `CLAIMED`
from the reservation and verified bundle. Doctor only reports this state and
blocks; it never writes recovery state. A bundle without a reservation has made no project mutation
and is reported as an abandoned preparation; retention cleanup may discard it
only after re-verifying that no matching consumption or target mutation exists.

After revalidating every preimage, the engine records `PREPARED`; only then may
target mutation begin. Each state transition is atomic and fsynced.

It then records `APPLYING`. Before each replace, the journal appends and fsyncs
a `PENDING` entry containing target, preimage digest, and desired digest. After
replace and target/directory fsync, it appends and fsyncs `DONE`. Recovery
examines every `PENDING` and `DONE` entry: current digest equal to desired means
restore the preimage; equal to preimage means no-op; any third value is an
E_RECOVERY conflict with manual restoration output. This closes crashes both
before and after replace.

After all non-Lock targets, Doctor validates the desired state against the
staged Lock. Only a passing Doctor can promote `kit-lock.json` as the final
managed target. The journal then enters `FINALIZING`. The Receipt ID is
deterministically derived from operation ID, Plan digest, and GrantConsumption
digest; the Receipt binds the Grant and consumption record and is written with
exclusive-create semantics and fsynced. Only after that exact Receipt is
durable does the journal enter terminal state `APPLIED`.

On restart, Doctor and every mutation command except `recover` scan both
consumption records and journals in `CLAIMED`, `PREPARED`, `APPLYING`,
`FINALIZING`, or `RECOVERING` and block new work. Doctor is strictly read-only.
The explicit `recover` command reconstructs `CLAIMED` for a reserved operation
without a journal;
`CLAIMED`/`PREPARED` with no target writes can recover by verification and
release only through a terminal Recovery Receipt; `APPLYING` recovers targets
in reverse order using `PENDING`/`DONE`; `FINALIZING` idempotently exclusive-
creates or verifies the deterministic Receipt; and a durable Receipt with a
nonterminal journal advances that journal to `APPLIED`. Recovery verifies
preimage digests and records `RECOVERED`. Thus every consumed Grant has exactly
one terminal OperationReceipt even across either operation-edge crash window.
Policy configures retention counts for
applied/recovered journals; active or failed recovery data is never
auto-deleted.

### 4.6 Deployment topology

- The engine and CLI run as one short-lived Python 3.9+ process on the local
  developer machine or CI worker.
- Canonical files and project state are ordinary Git-controlled files.
- Operation evidence under `.workflow` is local; Candidate evidence keeps its
  existing `.git/workflow-evidence` boundary.
- No database, container, server, background worker, or network service is
  required.
- Package publication is outside this Spec's automatic authority. `package`
  only creates a local deterministic archive and report.

## §5 Data Model

### 5.1 Kit Manifest (`workflow-kit.json`)

| Field | Type | Constraint |
|---|---|---|
| `schema_version` | string | Supported major only |
| `kit_version` | semver string | Exact release identity |
| `workflow_policy` | object | Relative path, version, SHA-256 |
| `workflow_graph` | object | Relative path, version, SHA-256 |
| `skill_catalog` | object | Relative path, version, SHA-256 |
| `schemas` | array | Stable ID, relative path, version, SHA-256 |
| `adapters` | array | Adapter ID, descriptor path, compatibility range |
| `templates` | array | Stable ID, relative path, merge strategy, SHA-256 |
| `translations` | array | Artifact ID plus explicit language-to-path mapping; suffix inference is forbidden |
| `archive_map` | object | Path, version, SHA-256 for legacy isolation rules |
| `authority_providers` | array | Provider IDs and operations they may attest; no credentials |
| `observation_sinks` | array | Plan-bindable path, allowed event names, event-schema digest, append-only mode, effective Policy version/digest, and Policy-resolved maximum record count |
| `release_validation_reason_order` | object | Relative path, version, and SHA-256 of the canonical eligibility-reason ordering data |
| `compatibility` | object | Supported Python and workflow-version ranges |

### 5.2 Skill Catalog entry

| Field | Type | Constraint |
|---|---|---|
| `id`, `version` | string | Unique ID and semver |
| `description` | string | Bounded discovery text |
| `triggers` | array | Task kinds or explicit invocation names |
| `required_tier` | string/range | Policy-known Tier or minimum Tier expression; no implicit default |
| `upstream_states` | array | Graph states from which invocation is legal; non-empty |
| `input_artifacts`, `output_artifacts` | array | Registered schema IDs |
| `required_roles` | array | Policy-known roles |
| `depends_on` | array | Skill ID plus compatible version range |
| `graph_nodes` | array | Existing graph node IDs |
| `evidence_types` | array | Registered evidence contracts |
| `entry_path` | string | Project-relative canonical `SKILL.md` |
| `invocation` | object | Stable command/Skill name, argument schema, and platform-neutral entry contract |
| `validation` | array | Required validator IDs and success predicates |
| `success_state` | string | One registered Graph state |
| `failure_states` | object | Reason-code-to-registered-state mapping, including blocked |
| `compatibility` | object | Kit, Policy, Graph, Schema, and Adapter version ranges |
| `platform_overlays` | object | Adapter-owned optional metadata only |

Catalog dependency cycles, duplicate IDs, missing schemas, unknown roles, and
unreachable required nodes are validation errors. Every listed field is
required by `skill-catalog.schema.json`; there are no behavioral defaults.
Additive optional metadata requires a Catalog minor version, while changing
invocation, validation, state, or compatibility semantics requires a major
version and an explicit migration rule.

### 5.3 Workflow Graph

The Graph contains versioned `nodes` and `transitions`. A node declares its ID,
capability, required artifacts, role, and terminal flag. A transition declares
source, target, predicate IDs, evidence requirements, human Gate, maximum loop
count, and failure target. Predicates are registered universal evaluators; the
Graph contains values and links, while Python contains only evaluation logic.

Routing input is an immutable `RouteContext` containing task ID, Tier, node,
available artifacts, evidence IDs, actor role, adapter capabilities, and loop
counters. Routing output is a `RouteDecision` with `allowed`, selected Skill
IDs, next node, reason code, unmet conditions, and graph/catalog digests. The
router does not mutate project state.

### 5.4 Adapter descriptor and capability matrix

Each descriptor stores adapter/schema versions, minimum detected runtime
version, ordered Skill roots and precedence, duplicate and mutation policies,
resolved-origin/runtime probe contracts, project/host target templates,
managed-block markers, capability states, invocation syntax, native activation
command templates, smoke fixture IDs, and source digests. Environment paths and
profile IDs are never in a checked-in descriptor; callers supply them to a
Plan/HostProbe and they appear only as redacted/project-relative values in
shared reports.

### 5.5 Operational, authority, and release records

- `KitPlan`: operation ID, kind, source/target versions, adapter ID, normalized
  targets, preimage/desired digests, action, conflicts, authority class, and
  plan digest. A mutating Plan also binds each authorized `observation_sink`;
  a sink is evidence output, not a managed target, and has no desired-content
  digest.
- `KitLock`: installed versions/digests, selected adapter, managed files and
  blocks, project overrides, compatibility result, and last Receipt ID.
- `OperationReceipt`: deterministic Receipt ID, plan digest, Grant ID/digest,
  GrantConsumption digest, result, applied operations, backup journal digest,
  Doctor report ID, recovery state, and timestamps.
- `KitEvent`: PRD §12 event name plus common schema fields; metadata is validated
  against event-specific allowlists.
- `PackageReport`: contract/schema version, deterministic `attempt_id`, unique
  `report_id`, operation, normalized-request digest, fixed input-presence and
  input-digest maps, sorted Adapter IDs, primary operation result/reason,
  deterministic event fact, artifact/trust facts, release-Gate inputs/results,
  `artifact_complete`, and `report_content_digest`, calculated as
  `sha256(canonical_json(PackageReport excluding report_content_digest))`. It contains no volatile
  event envelope, persistence result, or official-release eligibility.
- `ReportPersistenceResult`: schema/attempt/report IDs, nullable expected and
  observed report/event digests, persistence state, observation result/error,
  verified time, optional evidence-conflict facts, and
  `persistence_result_digest = sha256(canonical_json(record excluding
  persistence_result_digest))`. It contains no trust, official flag, or release
  validation and is strictly upstream of that validation.
- `ReleaseValidationResult`: schema/validation ID and time, subject kind/
  operation/attempt/report IDs, `valid|invalid|unknown` validation status,
  official-eligibility boolean, validation error, canonically ordered
  eligibility reasons, reason-order version/digest, observed evidence/Gate
  bindings, and `validation_result_digest = sha256(canonical_json(record
  excluding validation_result_digest))`. It consumes the persistence-result
  digest; no persistence record refers back to it.
- `PackageOccurrenceRecord`: one immutable fixed-slot record in the package
  report publication protocol defined in §5.7.
- `AuthorityGrant`: schema/grant ID, plan digest, operation kind, exact target
  scope, role, actor claim, authority provider, issued/expiry time, provider
  attestation, and single-use flag. It is immutable and never embeds a
  credential, consumption state, Receipt ID, or prompt transcript.
- `GrantConsumption`: Grant ID/digest, Plan digest, operation ID, operation bundle
  path/digest, reservation time, and provider ID. It is created once with
  exclusive-create semantics, is immutable, contains no Receipt ID, and
  reserves the Grant even if execution crashes.
- `HostProbeRequest`: adapter/descriptor digests, exact host read roots,
  permitted probe commands/fields, redaction policy, requester context, and
  deterministic request digest. A host-probe Grant binds this digest.
- `HostProbeReport`: HostProbeRequest digest, Kit/Adapter/descriptor/runtime versions and digests,
  explicitly authorized roots, effective Skill origins and precedence,
  duplicates, mutation permissions, activation state, redacted findings,
  generated time, and report digest.
- `PackagePayloadManifest`: deterministic pre-seal payload member digests,
  Adapter/Kit/source digests, normalized archive settings, and `payload_digest`;
  it excludes conformance, provenance, signatures, and archive digest.
- `PackageSetRequest`: schema version and a nonempty, adapter-ID-sorted
  `subjects[]`; each subject contains exactly one adapter ID, payload directory,
  PackagePayloadManifest path, and nonempty ConformanceReport path list. Paths
  are request inputs; the derived provenance retains only their verified
  digests.
- `ConformanceReport`: Kit manifest, source tree, Adapter descriptor, fixture
  set, platform runtime and `payload_digest`; per-fixture results,
  event-sequence digest, generation time, outcome, and report digest.
- `ProvenanceStatement`: source repository/commit/tree, Candidate and Commit
  Receipt IDs, and a nonempty adapter-ID-sorted `subjects[]`, where each subject
  contains adapter ID, `payload_digest`, and sorted ConformanceReport digests;
  plus builder identity claim, build command, trust class, and signer/verifier
  identity. It never contains its own signature or final archive digest.
- `ArchiveMap`: legacy path or root, successor, isolation mode, notice template,
  allowed historical referrers, forbidden active referrers, version, and digest.

Plans move through the state machine in §4.5. A fresh-project Plan declares its
bootstrap owner role and may be authorized only by a Kit-configured bootstrap
provider. Its consumed Grant establishes the initial Manifest actor mapping.
For an adopted project, Grant role and actor claim must match the active
Manifest. Host activation always requires a human-owner Grant scoped to exact
host targets. A Plan digest alone is never approval.

The required local interactive provider reads a challenge directly from a
controlling TTY, displays operation/targets/digests, rejects piped stdin, and
binds the confirmed challenge into the Grant. CI or platforms may instead use
a configured signed-attestation verifier. The core proves attestation binding
and provider policy, not the real-world identity behind the configured trust
provider.

Locks are replaced only after a successful staged-state Doctor. Receipts,
events, accepted Grant copies, and GrantConsumption records are append-only.
Single use is enforced by exclusive creation of the consumption path, never by
modifying a Grant. V3 evidence is linked by digest and never imported into
mutable V4 records.

### 5.6 Storage and consistency

All records are UTF-8 canonical JSON except JSONL events and Markdown Skills.
Object keys sort lexicographically; JSON uses LF, no insignificant whitespace,
Unicode NFC strings, and a terminal newline. SHA-256 binds canonical bytes.

Every result separates `deterministic_payload` from `audit_envelope`. Content
digests cover only the deterministic payload: normalized project-relative
paths, source/preimage/desired digests, decisions, sorted operations, and
versioned contracts. `event_id`, random nonce, `occurred_at`, `issued_at`,
`expires_at`, host absolute paths, and Receipt correlation IDs are volatile
audit fields and never enter deterministic package/result digests. Plan IDs are
derived from the deterministic Plan digest; AuthorityGrant digests cover the
Plan digest plus their audit/attestation fields.

ZIP output uses lexicographically sorted NFC member paths, fixed timestamp
`1980-01-01T00:00:00Z`, mode `0644` for files and `0755` for directories, LF
text, and a fixed compression method/level declared in Kit Manifest. Cross-file
operations use the §4.5 write-ahead journal and atomic per-file replacement;
there is no claim of filesystem-wide atomicity.

### 5.7 Package occurrence, observation, and recovery

Package identity has three layers. `attempt_id` is
`sha256(canonical_json(attempt_projection))`, where the versioned projection
has fixed keys for contract/schema version, operation, normalized-request
digest, sorted Adapter IDs, `input_presence`, and `input_digests` for source,
payload manifest, package set, conformance, provenance, signature, and trust
root. A safely readable but semantically invalid input uses its raw snapshot
digest; an unreadable input has presence false and digest null. Each execution
has a unique `report_id` and event ID, so retries share an attempt ID but never
an occurrence.

The output-filesystem no-clobber capability is part of package eligibility.
Before primary work, each invocation probes its actual explicit output
filesystem inside the target occurrence. It verifies same-directory hard-link
publication, `EEXIST` no-clobber behavior, byte/digest stability, and directory
fsync. Unsupported, cross-device, cleanup, or durability failure is a
pre-eligibility `E_PLATFORM` or `E_WRITE`: it returns only the standard CLI
failure envelope. The deterministic `capability-proof.json` contains only
schema/primitive/probe-suite versions, a non-sensitive filesystem-identity
digest, required semantics, `verified`, and a content digest calculated with
that digest field excluded. Each invocation re-probes; an exact proof is
reused, while a different proof is `E_CONFLICT`. Raw probe artifacts stay
under the explicit occurrence output, are excluded from all product digests,
and only exact owner-created artifacts may be cleaned before eligibility.

Each occurrence uses immutable no-clobber files. A unique owner temp is written
and fsynced, then `os.link` atomically publishes the fixed final path; an exact
existing digest is idempotent, and any other digest is `E_CONFLICT`. No replace
fallback exists. The fixed journal slots are:

1. `journal/000-disposition.json`: either a complete `claimed` record binding
   request/input snapshots, attempt/report/owner IDs, original event ID/claim
   time, artifact paths, and capability proof; or a complete `abandoned`
   record. Both variants compete for this single CAS slot.
2. `journal/010-primary.json`: terminal primary result/reason and digests of
   artifact, trust, and Gate facts.
3. `journal/020-prepared.json`: exact digests and owner-staging names for the
   fsynced immutable `report.json` and original `event.json` bytes.
4. `journal/030-published.json`: exact final report/event digests, written only
   after both final files and required directories are durable.

Every record binds the previous record digest and computes
`record_digest = sha256(canonical_json(record excluding record_digest))`.
Records must be continuous and schema-valid. A missing suffix is incomplete,
not tamper evidence; reorder, fork, duplicate, skipped slot, or digest mismatch
is a conflict. The abandoned variant forbids later slots and produces no
PackageReport or original package event.

A disposition temp that has been fsynced but not linked to slot 000 is inert
pre-eligibility scratch, not journal, authority, staged product content, or
evidence. It cannot be adopted by ordinary recovery. Abandonment requires no
final disposition, later slot, report/event, or primary artifact; foreign or
aborted disposition temps do not block the abandoned CAS and are not deleted.
The losing claim later observes the abandoned slot and returns `E_CONFLICT`.
Only the creating process may remove its exact owner/digest temp; cleanup
failure remains pre-eligibility `E_WRITE`.

Every schema above is versioned and rejects unknown major versions. Contracts
with a content/record digest verify the specified digest projection; all public
records validate required/nullable fields, enums, and cross-record bindings.

Original package commands become eligible only after a claimed disposition is
durable. Report recovery becomes eligible only after that existing claim is
fully verified; abandonment becomes eligible only after the abandoned variant
is durable. The original command alone owns the journal facts. Recovery may
idempotently reconstruct missing original slots/files from uniquely provable
snapshots and exact durable artifacts, but cannot rewrite an original result.
Its own event is response-only or uses a separately authorized sink. Parallel
publishers are single-winner; a loser may accept an exact digest or returns
`E_CONFLICT`, never overwrites.

The original `report.json` and `event.json` are detached from deterministic
archive and provenance digests. Official validation re-reads both, the full
claimed-to-published chain, current filesystem identity, trust, source,
conformance, provenance Gates, and required observation evidence. `assemble`
is never official. `seal`/`seal_all` is eligible only when primary success,
artifact completeness, verified trust, all Gates, exact durable report/event,
and observation success hold. Any persisted final release decision uses the
separate Candidate/Receipt/evidence contract and does not self-attest.

`ReportPersistenceResult` state semantics are jointly enforced by its JSON
Schema and the registered `package-evidence-bindings-v1` semantic validator:

- `persisted`: all expected/observed report/event digests are non-null and each
  expected value equals observed; observation succeeded and error is null.
- `abandoned`: all four digests are null; observation is `not_applicable` and
  error is null.
- `absent`: both observed digests are null; the expected pair is both present
  only when valid PREPARED exists, otherwise both null; observation failed with
  `E_WRITE` or `E_RECOVERY`.
- `unknown`: each digest pair is complete or all-null according to verified
  facts; observation failed with `E_WRITE`, `E_VERIFY`, or `E_RECOVERY`.
- `conflict`: observation failed with `E_CONFLICT`, and either comparable
  digests differ or `evidence_conflict=true` binds a non-null
  `conflict_facts_digest`. Conflict facts cover only owner-scoped report/event
  staging paths from PREPARED and fixed final report/event paths. Probe remnants,
  pre-link disposition temps, and other declared inert scratch are excluded.

JSON Schema enforces types, nullability, enums, and expressible conditionals;
`package-evidence-bindings-v1` enforces equality, mismatch, pair completeness,
slot continuity, subject identity, and one-way persistence-to-validation
bindings. `validate-sources` and every package API invoke it; unknown validator
versions fail closed.

Release validation has an explicit subject. A `package_occurrence` subject has
operation `assemble|seal|seal_all` and IDs matching PackageReport, claimed
disposition, and persistence result. An `abandoned_occurrence` has operation
`abandoned`, matches abandoned disposition/persistence IDs, and has no report.
Recovery's invocation identity stays only in the outer CLI envelope; ordinary
recovery validates the original package subject, so a repaired original seal
may become official. Abandon remains non-official.

The RVR `bindings` object has fixed nullable fields for persistence-result,
report, event, capability-proof, disposition, primary, prepared, published,
source, Kit, conformance, provenance, signature, trust-root, and each required
observation digest. Missing/not-applicable facts are null, never omitted. The
semantic validator checks them against disk inputs. Conflict-facts digest is
computed from a versioned canonical projection of only the allowed observed
publication/content/path facts, excluding its own digest.

Validation status and official eligibility are independent. Invalid/unknown
is always non-official; valid may still be non-official. The latter includes
assemble, local-untrusted seal, and abandoned subjects. All applicable
eligibility reasons appear exactly once in the order declared by the Kit-bound
versioned reason-order data. Unknown validation includes
`VALIDATION_UNKNOWN`; invalid includes `VALIDATION_INVALID`, plus
`EVIDENCE_BINDING_INVALID` for binding failures; valid forbids those reasons.
Official true requires valid status and an empty reasons array; official false
requires a nonempty array. The engine never derives authority from JSON Schema
enum order.

## §6 API Surface

The public surface is `python3 scripts/manage_workflow_kit.py`. Every command
supports `--project-root`, `--format text|json`, and stable exit categories from
§7. JSON responses contain `schema_version`, `command`, `result`, `reason_code`,
an always-present ordered `events[]`, and command-specific data. Pre-eligibility
failures return exactly `events: []`. Breaking JSON or CLI changes require a major Kit
version; additive fields require a minor version.

### 6.1 Adoption API

| Command | Request contract | Response contract | Authority | Errors |
|---|---|---|---|---|
| `plan init --adapter <id> [--source <dir>]` | Adapter is installed | Project-only `KitPlan`; fresh-project Plan includes bootstrap-owner claim and whether host activation is required | Project read only; host state is not read | E_INPUT, E_SCHEMA, E_PATH, E_CONFLICT, E_COMPAT |
| `authorize --plan <file> --provider <id> --role <role> --actor-id <id>` | Plan passes validation; provider is allowed for operation/role | Single-use `AuthorityGrant` bound to exact Plan/scope | Provider proves confirmation; CLI arguments alone are insufficient | E_AUTHORITY, E_EXPIRED, E_ATTESTATION |
| `apply --plan <file> --grant <file>` | Plan, Grant, preimages, and sources match; no active recovery journal | `OperationReceipt` plus staged-state/final Doctor reports | Exact unexpired Grant; project and host operations require separate Grants | E_STALE_PLAN, E_AUTHORITY, E_WRITE, E_VERIFY, E_RECOVERY, E_PLATFORM |
| `plan probe-host --adapter <id> --host-target <path>` | Descriptor resolves allowed read roots/commands without reading them | Deterministic read-only `HostProbeRequest` Plan | Project/source read only | E_PATH, E_PLATFORM, E_SCHEMA |
| `probe-host --plan <file> --grant <file>` | Active project Manifest/evidence root exists; Grant operation is `host-probe` and binds the HostProbeRequest digest | Sanitized `HostProbeReport` plus terminal `OperationReceipt` | Exact read-only host-probe Grant; project evidence writes only, never host writes | E_AUTHORITY, E_PATH, E_PLATFORM, E_INTEGRITY, E_WRITE, E_RECOVERY |
| `plan activate-host --adapter <id> --host-report <file>` | Applicable report supplies current values/origins; project Kit supplies desired values | Host-activation Plan binding old value, desired value, exact native command, paths, and recovery command | Read project plus report only | E_STALE_REPORT, E_CONFLICT, E_PLATFORM, E_PATH |
| `doctor [--adapter <id>] [--strict] [--host-report <file>]` | Existing project Kit or proposed package; optional report matches adapter/digests and freshness policy | Ordered checks and remediation; no host reads | Project read only | E_SCHEMA, E_INTEGRITY, E_COMPAT, E_DRIFT, E_PLATFORM |
| `plan rollback --receipt <file>` | Recoverable Receipt and retained journal exist | Rollback `KitPlan`; no writes | Read project recovery state | E_NOT_FOUND, E_CONFLICT, E_RECOVERY |
| `recover --operation-id <id>` | Either an incomplete journal, or an immutable GrantConsumption plus verified recovery/evidence bundle with the journal absent | Reconstructed `CLAIMED` when needed, then terminal Recovery Receipt plus Doctor report | Limited to the reserved operation and originally granted scope/preimages | E_NOT_FOUND, E_INTEGRITY, E_RECOVERY, E_VERIFY |

Host activation is never folded silently into project initialization. The
project-only `plan init → authorize → apply` first establishes the active
Manifest and `.workflow` evidence root. The subsequent host-bootstrap order is
`plan probe-host → authorize → probe-host → plan
activate-host → authorize → apply`. Thus the human previews exact read roots
before probing and exact old/desired values, native commands, paths, and
recovery before mutation. Hermes activation uses descriptor-declared native
`hermes config get/set` commands and validates the set/get round trip. If the
detected runtime cannot safely round-trip a list value, the Adapter produces a
`human_required` instruction and cannot claim activation until a new
HostProbeReport verifies it.

`probe-host` consumes its single-use Grant before the first host read by using
the same durable bundle, exclusive GrantConsumption, `CLAIMED`, deterministic
Receipt, and restart-reconciliation rules as §4.5, with its journal/report
under `.workflow/evidence/host-probes/`. It never changes host configuration.
Success returns the report and Receipt; interruption is closed by `recover`
with an interrupted terminal Receipt, and retry requires a newly authorized
Plan and Grant.

### 6.2 Catalog and routing API

| Command | Request contract | Response contract | Authority | Errors |
|---|---|---|---|---|
| `catalog list [--capability <id>] [--adapter <id>]` | Optional registered filters | Sorted Skill summaries and source digest | Read only | E_INPUT, E_SCHEMA, E_DEPENDENCY |
| `catalog show --skill <id>` | Existing Skill ID | Full declared contract, not Skill body | Read only | E_NOT_FOUND, E_SCHEMA |
| `route --context <json> --adapter <id>` | `RouteContext` schema; graph/catalog/adapter compatible | One deterministic `RouteDecision` | Read only; does not invoke Skill | E_STATE, E_GATE, E_CAPABILITY, E_LOOP, E_COMPAT |
| `coverage [--adapter <id>|--all]` | Canonical sources | Lifecycle-to-Skill/schema/test/platform matrix | Read only | E_COVERAGE, E_CAPABILITY, E_SCHEMA |

### 6.3 Upgrade and migration API

| Command | Request contract | Response contract | Authority | Errors |
|---|---|---|---|---|
| `plan upgrade --source <dir> --adapter <id>` | Existing Lock plus target Kit | Upgrade Plan and compatibility report | Read only | E_COMPAT, E_CONFLICT, E_INTEGRITY |
| `plan migrate-v3 --adapter <id>` | V3 project with or without active Manifest | Migration plan with unresolved items | Read only | E_AMBIGUOUS, E_SCHEMA, E_CONFLICT |
| `apply --plan <file> --grant <file>` | Upgrade/migration Plan and matching Grant | Receipt, new Lock, Doctor report | Exact-plan Grant only | Same as §6.1 |

Migration represents historical records as immutable external references. An
unresolved approval, candidate, actor, or project-owned override blocks apply
until the plan is regenerated with an explicit decision.

### 6.4 Maintainer and distribution API

| Command | Request contract | Response contract | Authority | Errors |
|---|---|---|---|---|
| `validate-sources` | Canonical repository tree | Schema, digest, dependency, graph, coverage report | Read only | E_SCHEMA, E_INTEGRITY, E_DEPENDENCY, E_COVERAGE |
| `package assemble --adapter <id> --output <dir>` | Canonical sources, archive audit, coverage, output capability, and claimed occurrence pass | Deterministic payload plus PackageReport, original package event, persistence result, and release-validation result (always non-official) | Write explicit output and its occurrence only | E_SCHEMA, E_COVERAGE, E_ARCHIVE, E_PATH, E_PLATFORM, E_CONFLICT, E_WRITE |
| `conformance --adapter <id> --fixtures <dir> --host-report <file> --payload-manifest <file>` | Official descriptor, exact fixtures/report, and unsealed payload digest | Digested `ConformanceReport` bound to `payload_digest` plus fixture/event results | Fixture writes only | E_PLATFORM, E_CAPABILITY, E_VERIFY |
| `archive-audit [--strict]` | ArchiveMap and repository tree | Active/historical reference report, missing notices, forbidden authorities | Read only | E_ARCHIVE, E_DRIFT, E_NOT_FOUND |
| `plan archive-v3` | Passing ArchiveMap schema and current repository snapshot | Plan to create/update isolation map, active indexes, and migration notices; never deletes history | Read only | E_ARCHIVE, E_CONFLICT, E_PATH |
| `provenance create --package-set <file> --candidate <file> --receipt <file> --output <file>` | PackageSetRequest has one or more unique adapters; every payload/report digest matches the same clean source tree | Unsigned `ProvenanceStatement` with one sorted subject per adapter; no archive digest | Write explicit statement file | E_PROVENANCE, E_VERIFY, E_PATH, E_SCHEMA |
| `provenance verify --statement <file> --signature <file> --trust-root <file>` | Detached signature/trust root are explicitly supplied | Verification result bound to statement digest and signer/trust class | Read only; external verifier is configured | E_PROVENANCE, E_VERIFY, E_ATTESTATION |
| `package seal --payload <dir> --conformance-report <file>... --provenance <file> [--signature <file> --trust-root <file>] --output <dir>` | Full request cardinality, paired attestation, digest graph, output capability, and claimed occurrence pass | Sealed ZIP/checksum plus immutable PackageReport/event, persistence result, and externally derived release validation | Write explicit output and its occurrence only | E_INPUT, E_SCHEMA, E_COVERAGE, E_VERIFY, E_PROVENANCE, E_ATTESTATION, E_PATH, E_PLATFORM, E_CONFLICT, E_WRITE |
| `package seal --all --package-set <file> --provenance <file> [--signature <file> --trust-root <file>] --output <dir>` | Exactly Codex, Hermes, and OpenClaw subjects; same checks and occurrence protocol as single seal | Three sealed packages/matrix plus the same detached report/event/validation contracts | Same as single seal | E_INPUT, E_SCHEMA, E_COVERAGE, E_VERIFY, E_PROVENANCE, E_ATTESTATION, E_PATH, E_PLATFORM, E_CONFLICT, E_WRITE |
| `package report-recover --output <dir> --attempt-id <id> --report-id <id> [--abandon-unclaimed]` | IDs are safe path segments under the explicit output; actual-filesystem proof passes; ordinary recovery verifies a claimed disposition, while abandon requires no disposition or original/staged artifact | Nullable `original_package_report`, `ReportPersistenceResult`, external release validation, and one recovery response event after eligibility; abandon returns no original report and never creates later slots | May complete only the selected occurrence's original report/event/journal, or atomically abandon an unclaimed occurrence; no archive, canonical, project, or host writes | E_NOT_FOUND, E_SCHEMA, E_PATH, E_PLATFORM, E_CONFLICT, E_WRITE, E_VERIFY, E_PROVENANCE, E_RECOVERY |

For one or many adapters, the release graph is strictly `assemble payloads →
conformance(each payload_digest) → provenance(subjects[]) → detached signature
→ seal archives → detached archive digests`. Payload digests exclude
reports/provenance; each provenance subject binds exactly one adapter payload
and its reports; the statement excludes its signature and archive digests; each
archive digest is computed only after sealing. Therefore no record hashes
itself or a downstream object, and `--all` does not reuse a single-payload
statement for three packages.

Packaging never uploads, publishes, commits, or tags. A package built without a
verified release signature is labeled `local-untrusted` and cannot satisfy the
official release Gate. Official provenance binds a clean reviewed Git tree,
Candidate/Commit Receipt, all source and conformance digests, and either a
configured detached signature verifier or a trusted release-channel digest.
The verifier command/trust root is release configuration, not engine logic.
Install planning reports the trust class and requires a human-owner Grant for a
development or otherwise untrusted source.

Archive isolation is configuration-driven. `ArchiveMap` may retain numbered
legacy directories in place but removes them from active indexes, adds a
superseded notice with the canonical successor, and forbids README, AGENTS,
active Skills, adapters, templates, config, and non-archive docs from treating
them as authority. Historical documents may cross-reference each other.
`archive-audit --strict` is required by `validate-sources` and `package`.

### 6.5 PRD user-story traceability

| PRD story | API coverage |
|---|---|
| US-1 | `package assemble/seal`, generated Quickstart, `doctor`, `archive-audit` |
| US-2 | `plan init`, `authorize`, `apply`, `doctor`, `plan rollback` |
| US-3 | `catalog list/show`, `route` |
| US-4 | `coverage`, `route`, existing lifecycle CLI |
| US-5 | `doctor` |
| US-6 | `plan upgrade`, `authorize`, `apply`, `plan rollback` |
| US-7 | `conformance`, `package seal --all`, three adapter descriptors |
| US-8 | `validate-sources`, `package assemble`, `conformance`, provenance, `package seal` |
| US-9 | `plan migrate-v3`, `plan archive-v3`, `archive-audit`, `apply`, `doctor` |

## §7 Error Model

CLI JSON failures use `result: "failed"` or `result: "blocked"`, a stable code,
human message, machine details, and remediation. Text output derives from the
same object. Engine modules raise typed domain exceptions; the CLI catches
them once, emits one result, and returns the mapped exit code.

| Category | Exhaustive public codes | Retryable | Exit |
|---|---|---:|---:|
| Usage/input | E_INPUT, E_NOT_FOUND, E_SCHEMA | No, correct input | 2 |
| Safety block | E_PATH, E_CONFLICT, E_STALE_PLAN, E_STALE_REPORT, E_AUTHORITY, E_EXPIRED, E_ATTESTATION, E_GATE, E_LOOP, E_STATE, E_AMBIGUOUS | No, resolve/re-plan/re-authorize | 3 |
| Compatibility | E_COMPAT, E_CAPABILITY, E_PLATFORM, E_COVERAGE, E_ARCHIVE | No, change version/adapter/source map | 4 |
| Integrity | E_INTEGRITY, E_DEPENDENCY, E_DRIFT | No, restore canonical content | 5 |
| Operation | E_WRITE, E_VERIFY, E_RECOVERY, E_PROVENANCE | Only after state inspection | 6 |
| Internal | E_INTERNAL | No automatic retry | 10 |

Rules:

- A validation or observation failure never converts a failed operation into
  success.
- Apply stops at the first failed write, begins recovery, and reports both the
  initiating error and recovery outcome.
- No command retries writes automatically. Read-only callers may retry only
  after an interrupted process and must compare source digests.
- Messages never include credentials, prompt text, absolute home paths, or file
  content. Machine details use project-relative paths and stable reason codes.
- Unknown exceptions map to E_INTERNAL with a local correlation/event ID.
- Adding a public error code requires assigning it to exactly one row in this
  exhaustive table; otherwise source validation fails.
- Results have four layers: `operation_result` is the truthful primary
  `success|failed|blocked`; the original event copies that result/reason;
  observation/persistence has its own result and `E_WRITE`; the top-level CLI
  result applies precedence. If primary succeeded and observation failed, the
  command is failed/E_WRITE/exit 6 while primary/event remain success. If
  primary was already failed or blocked, that primary result/code/exit remains
  top-level and the observation failure is nested.

## §8 Failure Modes

| Scenario | Detection signal | Recovery or safe behavior |
|---|---|---|
| Existing `AGENTS.md` has valid user content and no Kit block | Marker parser proves absence and file decodes safely | Append one managed block and preserve all user bytes outside the insertion boundary |
| Existing Kit block matches the Lock digest | Marker parser and digest agree | Update only that block and refresh its digest |
| Existing Kit block is modified, duplicated, or malformed | Marker parser/digest disagreement or ambiguous boundaries | Emit conflict; never replace the file; require merge decision and re-plan |
| Plan becomes stale between preview and apply | Any target preimage or source digest differs | E_STALE_PLAN before first write; regenerate plan |
| Grant is missing, expired, reused, wrong-role, or wrong-scope | AuthorityGrant validation against Plan/provider/Manifest fails | E_AUTHORITY/E_EXPIRED/E_ATTESTATION before first write; obtain a new exact Grant |
| Crash occurs between consumption reservation and `CLAIMED` | Consumption points to a verified bundle but journal is absent | Reconstruct and fsync `CLAIMED`; block all unrelated mutation until recovery reaches a terminal Receipt |
| Process stops before/after a target replace | Incomplete journal with `PENDING`/`DONE` target record | Compare current/preimage/desired digests and restore every possibly replaced target; a third digest requires manual restoration |
| Crash occurs during `FINALIZING` | Lock is promoted but deterministic Receipt or terminal journal is missing | Idempotently create/verify the Receipt, fsync it, then advance journal to `APPLIED` |
| Grant is replayed in another process | Exclusive GrantConsumption path already exists | Block the second apply; only the reserved operation may recover or complete its Receipt |
| Disk full or permission denied | Atomic temp write/fsync/replace error | Stop, recover prior targets, retain journal and E_WRITE report |
| One official adapter omits a required capability | Coverage/conformance result is unsupported or missing | Block that adapter and `package seal --all`; require mapped or human-required safe path |
| Platform changes native Skill discovery semantics | Minimum-version probe or platform smoke fixture fails | E_PLATFORM; retain prior compatible lock/package; update descriptor in a new Kit version |
| Any platform resolves a duplicate or higher-precedence Skill | HostProbeReport origin/precedence/digest differs from Adapter contract | Block Doctor/conformance; do not edit the shadowing Skill automatically |
| OpenClaw workspace differs from repository | HostProbeReport reports workspace mismatch | Produce a separate host-activation Plan; never guess or copy without approval |
| HostProbeReport is absent, stale, or for another runtime | Report binding/freshness/digest validation fails | Project-only Doctor may run, but platform-ready status and packaging are blocked |
| Catalog dependency cycle or Graph unreachable node | Source validator strongly-connected/reachability checks | Block routing and packaging; report the exact cycle or unreachable node |
| Event append fails after operation result is known | Event writer returns E_WRITE | Operation result remains truthful; Receipt records observation failure and release checks fail |
| Package process stops before/after any fixed occurrence slot or report/event publication | Missing suffix or exact staged/final digest | `package report-recover` completes only uniquely provable original facts; otherwise E_RECOVERY; a third digest is E_CONFLICT and is never overwritten |
| Two package/recovery processes race | Atomic no-clobber slot or final link already exists | Exact digest is idempotent; different digest/variant is E_CONFLICT; one publisher wins |
| Output filesystem lacks required no-clobber or durability semantics | Actual-output capability probe fails before disposition | Pre-eligibility E_PLATFORM/E_WRITE; no Kit event, PackageReport, or recoverable claim |
| Unclaimed occurrence is explicitly abandoned | Abandoned disposition wins the single first-slot CAS | Return recovery response event; create no primary/prepared/published slots, report, event, or eligibility |
| Journal suffix is missing or a record is reordered/tampered | Continuous fixed-slot and digest validation | Missing suffix is incomplete and recoverable when facts are unique; invalid chain is E_CONFLICT/not official |
| Recovery itself cannot restore a target | Post-recovery digest mismatch | E_RECOVERY, retain backups/journal, stop all mutation and give manual restoration paths |
| Malicious or escaping Skill path | Realpath escapes canonical/project root or archive member is unsafe | E_PATH before read/package/extract; no partial installation |
| Conformance report belongs to older source, fixtures, or runtime | Any bound digest/version differs | E_PROVENANCE; rerun Host probe and conformance for exact build inputs |
| Legacy handbook remains an active authority | Archive audit finds a forbidden active referrer or missing successor notice | E_ARCHIVE; update map/index/notice before packaging |

## §9 Performance Budget

Budgets are measured offline on a medium fixture with 64 Skills, 40 Graph
nodes, 120 transitions, 1,000 project files, and three adapters. Test Plan will
pin the benchmark host class and collect at least 100 warm samples for p50/p95
and 1,000 for p99-sensitive routing. CI enforces p95; scheduled/release tests
report p99 to avoid noisy per-commit failures.

| Operation | p50 | p95 | p99 | Throughput/scale |
|---|---:|---:|---:|---|
| `catalog list/show` | 50 ms | 150 ms | 300 ms | 20 sequential queries/s |
| `route` | 75 ms | 250 ms | 500 ms | 20 decisions/s; no I/O mutation |
| `coverage` | 150 ms | 500 ms | 1 s | All 3 adapters in one run |
| `plan init/upgrade` | 300 ms | 1 s | 2 s | 1,000 project files |
| `authorize` validation | 50 ms | 150 ms | 300 ms | Excludes human response/external signer latency |
| `plan probe-host` / report validation | 100 ms | 300 ms | 750 ms | 20 declared roots; excludes runtime process launch |
| `probe-host` engine + native probes | 750 ms | 3 s | 10 s | 20 roots, at most 3 subprocesses; 30 s hard wall-clock ceiling |
| `plan activate-host` / `plan rollback` | 250 ms | 1 s | 2 s | 20 host values or 100 managed files |
| `archive-audit` / `plan archive-v3` | 400 ms | 2 s | 4 s | 2,500 repository files |
| `validate-sources` | 500 ms | 2 s | 5 s | Full canonical tree, 64 Skills, 3 adapters |
| `doctor` excluding platform process launch | 300 ms | 1 s | 2 s | 200 checks |
| `apply` / `recover` engine path | 500 ms | 2 s | 5 s | 100 managed files; includes local journal/fsync |
| migration plan | 400 ms | 2 s | 4 s | 1,000 project files and 200 evidence records |
| payload assemble / `provenance create` | 500 ms | 2 s | 5 s | One adapter; three-adapter provenance p95 4 s, p99 8 s |
| `provenance verify` | 250 ms | 1 s | 3 s | Local verifier engine; external verifier has 30 s hard ceiling |
| single-adapter `package seal` | 750 ms | 3 s | 6 s | 1 package, 64 Skills |
| `package seal --all` | 1.5 s | 5 s | 10 s | 3 packages, 64 Skills |
| `package report-recover` | 500 ms | 2 s | 5 s | One occurrence; includes actual-filesystem probe and durable reconciliation |
| shared conformance suite | 3 s | 15 s | 30 s | All offline fixtures |

Resource ceilings for the medium fixture are 128 MiB peak RSS, one CPU core by
default, 50 MiB temporary disk beyond output/backups, and zero network bytes.
Parallelism is optional and capped by configuration; deterministic output must
not depend on task order. Runtime monetary cost is $0 because V4 invokes no
paid service. Platform process smoke tests have separate distributions in Test
Plan and cannot weaken engine budgets. A human TTY challenge expires after 5
minutes; each Hermes/OpenClaw native subprocess has a 15-second ceiling and all
probes have a 30-second aggregate ceiling; each external signature provider
call has a 30-second ceiling. Timeout returns the command's declared E_EXPIRED,
E_PLATFORM, or E_ATTESTATION failure and never continues mutation. Filesystem-
specific fsync variance remains inside the `apply`/`recover` percentiles. Test
Plan records these wall-clock distributions and ceilings.

## §10 Security & Privacy

This section implements PRD §5, §10, and §12.5.

### 10.1 Authentication and authority

The local CLI does not independently authenticate a real-world human,
operating-system user, or Agent. It validates a machine-readable AuthorityGrant
against the Plan, configured provider policy, role, actor claim, time window,
scope, and active Manifest. Actual identity assurance belongs to the provider
(controlling-TTY challenge, signed CI/platform attestation, OS, or repository
controls). A saved Plan, an `apply` invocation, or an actor string is never
approval by itself. Fresh-project bootstrap uses the Kit-configured bootstrap
provider and writes the owner claim whose exclusive consumption reservation was
established into the first Manifest; the Grant itself remains immutable.

| Role | Read/plan | Project apply | Host activation | Candidate/Review | Package | Publish/commit |
|---|---:|---:|---:|---:|---:|---:|
| Developer / Agent without authority | Yes | No | No | Candidate only if assigned | Local validate only | No |
| Human owner | Yes | Explicit approval | Explicit, exact target | May approve scope; not independent by default | May authorize local build | Separate authorization |
| Product reviewer | Yes | No implicit right | No | Product Gate only | Review coverage | No |
| Independent technical reviewer | Yes | No implicit right | No | Review exact Candidate | Review evidence | No |
| Authorized committer | Yes | Only if separately assigned | No implicit right | Commit exact approved Candidate | Local build if assigned | Commit only; push/release separate |
| CI identity | Yes | Fixture workspace only | Never personal host config | Verify evidence | Build local artifacts | Publish only in separately configured release job |

Project Apply needs a Grant permitted for its operation and the Manifest role.
Host activation needs a separate human-owner Grant for the exact host command
and paths. Recovery is authorized only to restore preimages already covered by
the consumed original Grant; it cannot introduce a new desired state.

### 10.2 Path and supply-chain protections

- Resolve all read/write/archive paths against declared roots and reject
  traversal, unsafe symlinks, device files, and duplicate normalized targets.
- Verify every canonical and packaged file against Kit and package manifests.
- Never execute code contained in a Skill during installation, Doctor, or
  packaging. Conformance helpers run only repository-owned fixture commands.
- Treat installed Skill content as privileged instructions. Quickstart requires
  preview, source identity, version, checksum, and review guidance.
- Host configuration paths must be passed explicitly and are outside project
  init authority.
- Official package status requires verified provenance and a configured release
  trust root; internal checksums alone never establish publisher authenticity.

### 10.3 Sensitive data and privacy

The product needs no PII. Prohibited persisted/shared fields are names, email,
phone, IP address, credentials, environment-variable values, prompt/session
transcripts, source content, private business data, and absolute home paths.
Actor IDs are non-secret opaque audit claims. Local plan journals may contain
managed-file preimages, so they remain project-controlled, are excluded from
packages, and follow a configurable retention count defined in Policy rather
than hardcoded engine logic.

### 10.4 Audit

Event eligibility, cardinality, and sinks are normative:

| Command family | Eligibility (identity fields available) | Ordered response events | Durable observation |
|---|---|---|---|
| `plan init/migrate-v3/upgrade` | Parsed operation, safe root, event schema/allowlist, operation/Adapter context | One `workflow_kit_plan_created` | Response only unless an explicitly authorized sink exists |
| init/upgrade/migration `apply` | Valid Plan schema/digest and recognized operation kind | One initialized, upgrade-completed, or migration-completed event | Plan-bound sink only |
| `doctor` | Command/optional Adapter context and event contract available | One `workflow_doctor_completed` | Response only unless explicitly authorized |
| `route` | RouteContext identity and loadable Graph/Catalog/Adapter bindings | Skill-resolved, then zero or one final-transition event | Response only unless explicitly authorized |
| `conformance` | Component ID plus safe fixture/output context | One `workflow_conformance_completed` | Response plus report-bound event-sequence digest; optional authorized sink |
| package execute/recover | §5.7 durable disposition boundary | One package-completed event; a reconstructed original event is not a new recovery-response event | Original execute event in occurrence; recovery event response or separate sink |
| rollback and host operations | Not applicable | Zero Kit events | OperationReceipt/HostProbeReport |

Common envelope fields are required. Success has null `reason_code`;
failed/blocked has a public stable reason. `kit-event.schema.json` conditionals
enforce these event-specific rules:

- Plan success requires target version, counts, and blocked flag; current
  version may be null for fresh init. Unknown failed/blocked fields are null.
- Init success requires Kit/Policy/Graph/Catalog versions, Adapter ID, and
  Receipt ID; those fields are nullable on failed/blocked paths.
- Doctor Kit/Adapter versions are nullable; all four completed-check counts are
  always nonnegative integers.
- Skill `selected` iff root result is success, IDs are non-null, and reason is
  null. `rejected` requires failed/blocked, nullable IDs, and a route reason.
- Transition metadata uses `transition_result`: allowed maps to success;
  blocked/rejected maps to blocked/failed with a stable route reason.
- Upgrade and migration proof fields are non-null on success and nullable on
  failed/blocked paths.
- Conformance always has component ID and nonnegative counts; version/fixture
  may be null on failure, while success requires them and zero failures.
- Package execute requires `action=execute` and prohibits original-persistence
  fields. `report_recover` requires action `recover|abandon_unclaimed` plus
  `original_persistence_state` and `original_report_present`; it never reports
  its own event persistence.

`events[]` order is command emission order. Its digest is the SHA-256 of the
canonical ordered projections with `projection_version`,
`event_schema_version`, `event_name`, `result`, `reason_code`, and validated
`metadata`; event IDs, timestamps, and other volatile fields are excluded.

The exact event mapping is: init/migrate/upgrade dry-run emits
`workflow_kit_plan_created`; terminal init apply emits
`workflow_kit_initialized`; Doctor emits `workflow_doctor_completed`; route
emits both `workflow_skill_resolved` and `workflow_transition_evaluated` when a
transition is evaluated; terminal upgrade emits
`workflow_kit_upgrade_completed`; terminal migration emits
`workflow_migration_completed`; conformance emits
`workflow_conformance_completed`; and eligible assemble, seal, seal-all, and
report-recover invocations emit `workflow_package_completed`. Rollback and host
probe/activation use OperationReceipt and HostProbeReport without inventing a
duplicate event. Read-only commands keep events in their response unless an
authorized sink is supplied. Package occurrences durably publish the original
package event per §5.7; recovery's own event remains response-only or uses a
separate authorized sink. Receipts use Policy retention; observation sinks
safe-stop with E_WRITE at their bound limit and never implicitly truncate.

## §11 Open Questions

There are no unresolved questions that block Plan or Test Plan. The following
decisions are fixed for this draft and any change requires a Spec revision and
renewed technical approval:

- Shared project Skills use `.agents/skills`; adapter-native differences stay
  declarative.
- Project initialization never silently edits personal/host configuration.
- Official distribution is a deterministic directory plus ZIP and SHA-256
  manifest. Official status additionally requires verified provenance and a
  release signature or trusted-channel digest; publishing remains separate.
- The runtime remains Python 3.9+ standard library for V4.0.

Any newly discovered platform incompatibility is due by the Spec Gate of the
affected revision and cannot be deferred into implementation unresolved.

## §12 References

- Positioning: [`docs/roadmap/agent-workflow-kit.md`](../roadmap/agent-workflow-kit.md)
- Approved PRD: [`docs/prd/workflow-kit-v4.md`](../prd/workflow-kit-v4.md)
- Current lifecycle: [`docs/workflow/core-lifecycle.md`](../workflow/core-lifecycle.md)
- Executable Policy: [`config/workflow-policy.json`](../../config/workflow-policy.json)
- Existing core Spec: [`docs/specs/core-workflow-stabilization.md`](core-workflow-stabilization.md)
- Codex official repository documentation for
  [AGENTS.md](https://github.com/openai/codex/blob/main/docs/agents_md.md) and
  [Skills](https://github.com/openai/codex/blob/main/docs/skills.md)
- Hermes official [Context Files](https://hermes-agent.nousresearch.com/docs/user-guide/features/context-files),
  [Skills System](https://hermes-agent.nousresearch.com/docs/user-guide/features/skills/),
  and [Configuration CLI](https://hermes-agent.nousresearch.com/docs/user-guide/configuration/)
- OpenClaw official [Skills](https://github.com/openclaw/openclaw/blob/main/docs/tools/skills.md)
  and [Agent Workspace](https://github.com/openclaw/openclaw/blob/main/docs/concepts/agent-workspace.md)
- Agent Skills open format: [agentskills.io](https://agentskills.io/)
- Local task ID: `WORKFLOW-KIT-V4`. `kanban.md` delegates task status to an
  external system; implementation must bind a formal external task or retain an
  explicit exemption in the Plan.
- Base commit for this worktree: `11643af`.

## Design Sign-off

- [x] PRD approved by the human owner on 2026-08-11.
- [x] Twelve required sections are present in order.
- [x] Architecture includes component, data-flow, deployment, and state diagrams.
- [x] API Surface contracts are complete and trace every PRD story.
- [x] Error, failure, performance, security, privacy, and authority contracts are explicit.
- [x] No implementation code has started.
- [x] Human owner re-approved this exact revised technical design on 2026-08-12.

**Independent review**: `independent-v4-plan-review` — APPROVED, no P0/P1/P2 findings
**Reviewer**: `repository-owner` (human owner)
**Date**: 2026-08-12
