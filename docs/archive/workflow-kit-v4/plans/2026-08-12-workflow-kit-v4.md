# Plan: Agent Engineering Workflow Kit V4

> **Version**: v1.4
> **Date**: 2026-08-12
> **Owner**: coordinator agent under Human-owner Gates
> **Approved Spec**: [`docs/specs/workflow-kit-v4.md`](../specs/workflow-kit-v4.md)
> **PRD**: [`docs/prd/workflow-kit-v4.md`](../prd/workflow-kit-v4.md)
> **Positioning**: [`docs/roadmap/agent-workflow-kit.md`](../roadmap/agent-workflow-kit.md)
> **Impact**: [`docs/impact/workflow-kit-v4.md`](../impact/workflow-kit-v4.md)
> **Test Plan**: planned as `docs/test-plans/workflow-kit-v4.md` after Plan Gate
> **Status**: Draft — awaiting independent review and Human-owner Plan Gate

## §1 Summary

Implement the approved V4 Workflow Kit for Codex, Hermes, and OpenClaw in six
dependency-ordered phases and 70 independently verifiable XS/S/M tasks. The
sequence builds contract primitives first, delivers response-only discovery,
then adds Plan/Grant-authorized observation, completes all real Skills and
Adapters, classifies and removes active legacy authority before strict source
validation, and only then builds the recoverable package/release chain.

Sizing uses XS = 0.5 h, S = 1.5 h, and M = 4 h. There are 1 XS, 11 S, and 58 M
tasks: **249 engineering hours / 31.125 person-days**. Add 2 review days, 1 Gate/
evidence day, and 20% engineering contingency (6.225 days): **40.4 person-days**
after rounding only the final sum to one decimal. macOS/Linux
CI queues may add 1–3 elapsed days without adding engineering effort.

Done means all public commands, errors, events, evidence records, 16 lifecycle
capabilities, three current platform Adapters, migration, archive isolation,
package recovery, and official-eligibility contracts have implementation and
test owners; the exact-copy canary leaves the source worktree byte-identical;
all approved Test Plan/repository checks pass; and an independent reviewer
approves the exact Candidate. The Plan authorizes no commit, push, merge,
publication, deployment, external message, or unplanned host mutation.

## §2 Phases

| Phase | Goal | Deliverables | Quantified exit |
|---|---|---|---|
| P0 Contracts/harness | Establish schemas, deterministic I/O, CLI/error/event/sink primitives | Policy registrations, six schema groups, I/O modules, dispatch/errors, event/sink primitives | All schemas have positive/negative/unknown-major tests; all responses contain `events[]`; every error maps once; sink primitive makes no authority decision |
| P1 Canonical capability system | Load fixture Kit, Catalog, Graph, Adapters; deliver real thin Skills/templates | Loaders, coverage, V3 reuse, seven Skill groups, real Graph/Catalog/templates | 16 capabilities bind real Skills/artifacts/tests; fixture Kit and synthetic coverage pass; route response path emits ordered 1..2 events; no production-Kit completeness claim |
| P2 Safe project operations | Add Plans, authority, authorized observation, apply/recovery, Doctor | Planner, authority, observation validator, handler integrations, WAL/Receipts, Doctor | Plan/Grant/sink bindings pass; all event emitters have post-eligibility error tests; every consumed Grant reaches one Receipt; Doctor writes zero bytes |
| P3 Current platform behavior | Implement host flow and three official Adapters | Host engine, Codex/Hermes/OpenClaw descriptors/templates, shared smoke | Three Adapters pass init/Doctor/first-route/safe-stop and native origin/precedence/activation checks |
| P4 Archive, migration, distribution | Classify/archive legacy authority, clean active references, bind final Kit, validate, then package | Archive classifier, notices/cleanup, migration, semantic validator, final Kit, package/recovery/release chain | Notices complete; live audit has forbidden=0/unclassified=0; final Kit binds all sources; strict validation passes before package; operation-aware recovery and crash/concurrency fixtures pass |
| P5 Product readiness | Verify product in isolation and produce reviewable evidence | Exact-copy canary, CI, performance/cross-OS evidence, Candidate/Review | Canary source hash/status unchanged; all required lanes and Spec budgets pass; exact Candidate receives independent APPROVED |

## §3 Task Breakdown

Every task is capped at half a day. `Kanban` and `Actual` are deliberately
task-specific. If any task forecast exceeds M, stop and split it before editing
its files.

| ID | Phase | Size | Estimate | Actual | Owner | Kanban | Description | Exact files | Acceptance | Depends | Blocks |
|---|---:|---:|---:|---|---|---|---|---|---|---|---|
| T-001 | P0 | XS | 0.5h | TBD — Retro | implementation agent | TBD — register/individual exemption before Entry Gate | Register only Policy-owned V4 IDs | `config/workflow-policy.json`; `tests/unit/test_workflow_policy.py` | [ ] Kit-only values remain outside Policy<br>[ ] regression passes | None | T-002,T-003,T-004,T-005,T-006,T-007,T-008,T-020 |
| T-002 | P0 | M | 4h | TBD — Retro | implementation agent | TBD — register/individual exemption before Entry Gate | Kit/Graph/Catalog/Adapter schemas | `config/schemas/kit-manifest.schema.json`; `config/schemas/workflow-graph.schema.json`; `config/schemas/skill-catalog.schema.json`; `config/schemas/adapter.schema.json`; `tests/unit/test_kit_base_schemas.py` | [ ] required/nullability/enums pass<br>[ ] unknown majors fail | T-001 | T-009,T-011,T-015,T-016,T-017,T-018,T-053 |
| T-003 | P0 | M | 4h | TBD — Retro | implementation agent | TBD — register/individual exemption before Entry Gate | Plan/Lock/Event schemas | `config/schemas/kit-plan.schema.json`; `config/schemas/kit-lock.schema.json`; `config/schemas/kit-event.schema.json`; `tests/unit/test_kit_plan_event_schemas.py` | [ ] nine result/action conditionals pass<br>[ ] invalid event combinations fail | T-001 | T-009,T-011,T-013,T-015,T-053 |
| T-004 | P0 | M | 4h | TBD — Retro | implementation agent | TBD — register/individual exemption before Entry Gate | Authority/host schemas | `config/schemas/authority-grant.schema.json`; `config/schemas/grant-consumption.schema.json`; `config/schemas/host-probe-request.schema.json`; `config/schemas/host-probe-report.schema.json`; `tests/unit/test_kit_authority_host_schemas.py` | [ ] Grants immutable<br>[ ] host request/report bindings pass | T-001 | T-009,T-011,T-015,T-030,T-036,T-053 |
| T-005 | P0 | M | 4h | TBD — Retro | implementation agent | TBD — register/individual exemption before Entry Gate | PackageReport/RPR/RVR schemas | `config/schemas/package-report.schema.json`; `config/schemas/report-persistence-result.schema.json`; `config/schemas/release-validation-result.schema.json`; `tests/unit/test_package_result_schemas.py` | [ ] state/subject/reason conditions pass<br>[ ] self-digest projections exclude self | T-001 | T-009,T-011,T-015,T-052,T-053,T-055,T-056,T-060,T-065 |
| T-006 | P0 | M | 4h | TBD — Retro | implementation agent | TBD — register/individual exemption before Entry Gate | Occurrence/capability-proof schemas | `config/schemas/package-occurrence-record.schema.json`; `config/schemas/package-capability-proof.schema.json`; `tests/unit/test_package_occurrence_schemas.py` | [ ] slot/disposition variants pass<br>[ ] tamper/unknown-major fail | T-001 | T-009,T-011,T-015,T-052,T-053,T-055,T-056,T-060,T-065 |
| T-007 | P0 | M | 4h | TBD — Retro | implementation agent | TBD — register/individual exemption before Entry Gate | Release/provenance schemas | `config/schemas/package-payload-manifest.schema.json`; `config/schemas/package-set-request.schema.json`; `config/schemas/conformance-report.schema.json`; `config/schemas/provenance.schema.json`; `tests/unit/test_release_provenance_schemas.py` | [ ] multi-subject cardinality pass<br>[ ] downstream/self binding rejected | T-001 | T-009,T-011,T-015,T-041,T-052,T-053,T-059,T-060 |
| T-008 | P0 | M | 4h | TBD — Retro | implementation agent | TBD — register/individual exemption before Entry Gate | Archive schema and release-reason order data | `config/schemas/archive-map.schema.json`; `config/release-validation-reason-order.json`; `tests/unit/test_archive_reason_schemas.py` | [ ] reference classes constrained<br>[ ] reason version/digest/order deterministic | T-001 | T-009,T-011,T-015,T-041,T-052,T-053 |
| T-009 | P0 | M | 4h | TBD — Retro | implementation agent | TBD — register/individual exemption before Entry Gate | Canonical serialization/digest/ZIP | `core/kit_io.py`; `tests/unit/test_kit_serialization.py` | [ ] canonical JSON/ZIP bytes repeat<br>[ ] self-digest helpers correct | T-002,T-003,T-004,T-005,T-006,T-007,T-008 | T-010,T-011,T-013,T-014,T-015,T-016,T-017,T-018,T-030,T-036,T-041,T-052,T-055,T-056,T-059,T-060,T-065 |
| T-010 | P0 | M | 4h | TBD — Retro | implementation agent | TBD — register/individual exemption before Entry Gate | Path confinement/no-clobber/fsync primitives | `core/kit_io.py`; `tests/unit/test_kit_filesystem.py` | [ ] traversal/symlink/device/cross-device fail<br>[ ] hard-link CAS/fsync tests pass | T-009 | T-011,T-014,T-015,T-030,T-036,T-041,T-052,T-055,T-056,T-059,T-060,T-065 |
| T-011 | P0 | M | 4h | TBD — Retro | implementation agent | TBD — register/individual exemption before Entry Gate | CLI parser/dispatch and always-present events array | `scripts/manage_workflow_kit.py`; `tests/integration/test_kit_cli_dispatch.py` | [ ] every Spec command has one handler slot<br>[ ] pre-eligibility returns `events: []` | T-002,T-003,T-004,T-005,T-006,T-007,T-008,T-009,T-010 | T-012,T-013,T-015,T-016,T-017,T-018,T-030,T-036,T-041,T-055,T-056,T-059,T-060,T-064,T-065 |
| T-012 | P0 | S | 1.5h | TBD — Retro | implementation agent | TBD — register/individual exemption before Entry Gate | Error taxonomy and four-layer CLI envelope | `core/kit_errors.py`; `tests/integration/test_kit_error_contract.py` | [ ] every public code maps once<br>[ ] primary/observation/top-level precedence passes | T-011 | T-013,T-014,T-015,T-030,T-036,T-041,T-052,T-055,T-056,T-059,T-060,T-064,T-065 |
| T-013 | P0 | M | 4h | TBD — Retro | implementation agent | TBD — register/individual exemption before Entry Gate | Event serialization/conditionals/sequence digest/privacy | `core/kit_events.py`; `tests/unit/test_kit_events.py` | [ ] nine events construct on all post-eligibility results<br>[ ] route order/versioned digest/redaction pass | T-003,T-009,T-011,T-012 | T-014,T-017,T-029,T-034,T-035,T-042,T-056,T-057,T-058,T-060,T-064,T-065 |
| T-014 | P0 | M | 4h | TBD — Retro | implementation agent | TBD — register/individual exemption before Entry Gate | Append-only sink primitive only | `core/kit_observation.py`; `tests/unit/test_observation_sink_primitive.py` | [ ] limit/fsync/E_WRITE/no-truncate pass<br>[ ] no Plan/Grant/role decision exists | T-009,T-010,T-012,T-013 | T-029,T-031,T-057,T-060,T-064,T-065 |
| T-015 | P1 | S | 1.5h | TBD — Retro | implementation agent | TBD — register/individual exemption before Entry Gate | Fixture-first Kit loader | `core/kit_manifest.py`; `tests/fixtures/workflow-kit/fixture-kit.json`; `tests/unit/test_kit_manifest.py` | [ ] fixture binding deterministic<br>[ ] no production completeness claim | T-002,T-003,T-004,T-005,T-006,T-007,T-008,T-009,T-010,T-011,T-012 | T-016,T-017,T-018,T-020,T-028,T-029,T-030,T-053 |
| T-016 | P1 | M | 4h | TBD — Retro | implementation agent | TBD — register/individual exemption before Entry Gate | Catalog loader/list/show | `core/skill_catalog.py`; `tests/unit/test_skill_catalog.py`; `tests/integration/test_catalog_cli.py` | [ ] dependency/cycle/artifact validation pass<br>[ ] CLI deterministic | T-002,T-009,T-011,T-015 | T-017,T-019,T-021,T-022,T-023,T-024,T-025,T-026,T-027,T-028 |
| T-017 | P1 | M | 4h | TBD — Retro | implementation agent | TBD — register/individual exemption before Entry Gate | Graph/route response-only path | `core/workflow_graph.py`; `tests/unit/test_workflow_graph.py`; `tests/integration/test_route_cli.py` | [ ] SCC/reachability/loop pass<br>[ ] ordered 1..2 response events<br>[ ] no persistent-sink claim | T-002,T-009,T-011,T-013,T-015,T-016 | T-019,T-021,T-022,T-023,T-024,T-025,T-026,T-027,T-028,T-032 |
| T-018 | P1 | S | 1.5h | TBD — Retro | implementation agent | TBD — register/individual exemption before Entry Gate | Declarative Adapter loader | `core/adapter_contract.py`; `tests/unit/test_adapter_contract.py` | [ ] capability states/precedence/probe/mutation rules pass | T-002,T-009,T-011,T-015 | T-019,T-028,T-036,T-037,T-038,T-039,T-047,T-053 |
| T-019 | P1 | S | 1.5h | TBD — Retro | implementation agent | TBD — register/individual exemption before Entry Gate | Coverage engine/CLI | `core/kit_coverage.py`; `tests/unit/test_kit_coverage.py`; `tests/integration/test_coverage_cli.py` | [ ] 16-capability matrix complete<br>[ ] unsupported required capability blocks | T-016,T-017,T-018 | T-028,T-035,T-040,T-054 |
| T-020 | P1 | M | 4h | TBD — Retro | implementation agent | TBD — register/individual exemption before Entry Gate | Narrow V3 reuse interfaces | `core/workflow_policy.py`; `core/workflow_manifest.py`; `core/workflow_validation.py`; `core/workflow_evidence.py`; `core/workflow_types.py`; `tests/unit/test_kit_workflow_interfaces.py` | [ ] current regression green<br>[ ] no copied Tier/Gate constants | T-001,T-015 | T-029,T-042,T-050 |
| T-021 | P1 | M | 4h | TBD — Retro | implementation agent | TBD — register/individual exemption before Entry Gate | Skills: Positioning/PRD/Spec | `skills/product-positioning/SKILL.md`; `skills/prd-authoring/SKILL.md`; `skills/spec-authoring/SKILL.md`; `tests/unit/test_skill_group_requirements.py` | [ ] three typed thin contracts<br>[ ] no copied Policy values | T-016,T-017 | T-028,T-046 |
| T-022 | P1 | M | 4h | TBD — Retro | implementation agent | TBD — register/individual exemption before Entry Gate | Skills: Impact/ADR/Plan | `skills/impact-analysis/SKILL.md`; `skills/adr-authoring/SKILL.md`; `skills/plan-authoring/SKILL.md`; `tests/unit/test_skill_group_design.py` | [ ] three artifact/Gate contracts pass | T-016,T-017 | T-028,T-046 |
| T-023 | P1 | M | 4h | TBD — Retro | implementation agent | TBD — register/individual exemption before Entry Gate | Skills: Test Plan/launch/multi-agent | `skills/test-plan-authoring/SKILL.md`; `skills/global-launch-review/SKILL.md`; `skills/multi-agent-coordination/SKILL.md`; `tests/unit/test_skill_group_test_coordination.py` | [ ] legacy launch authority removed<br>[ ] reviewer independence retained | T-016,T-017 | T-028,T-046 |
| T-024 | P1 | M | 4h | TBD — Retro | implementation agent | TBD — register/individual exemption before Entry Gate | Skills: Governance/pre-execution | `skills/project-governance/SKILL.md`; `skills/pre-execution-guard/SKILL.md`; `tests/unit/test_skill_group_governance.py` | [ ] Policy/authority and safe-stop references typed | T-016,T-017 | T-028,T-046 |
| T-025 | P1 | M | 4h | TBD — Retro | implementation agent | TBD — register/individual exemption before Entry Gate | Skills: Implementation/verification | `skills/implementation/SKILL.md`; `skills/verification/SKILL.md`; `tests/unit/test_skill_group_execution.py` | [ ] test-first/exact-target contracts pass | T-016,T-017 | T-028,T-046 |
| T-026 | P1 | M | 4h | TBD — Retro | implementation agent | TBD — register/individual exemption before Entry Gate | Skills: Candidate/review | `skills/candidate/SKILL.md`; `skills/review-gate/SKILL.md`; `tests/unit/test_skill_group_review.py` | [ ] immutable Candidate and independent review pass | T-016,T-017 | T-028,T-046 |
| T-027 | P1 | M | 4h | TBD — Retro | implementation agent | TBD — register/individual exemption before Entry Gate | Skills: Commit/Retro/Incident | `skills/commit-receipt/SKILL.md`; `skills/retro/SKILL.md`; `skills/incident/SKILL.md`; `tests/unit/test_skill_group_delivery_close.py` | [ ] later authority not broadened<br>[ ] T3 follow-up typed | T-016,T-017 | T-028,T-046,T-049 |
| T-028 | P1 | M | 4h | TBD — Retro | implementation agent | TBD — register/individual exemption before Entry Gate | Real Catalog/Graph/templates, fixture-bound | `config/skill-catalog.json`; `config/workflow-graph.json`; `templates/project/AGENTS.md.tmpl`; `templates/project/workflow-entry.md`; `tests/integration/test_canonical_kit_sources.py` | [ ] all capabilities bind real Skills<br>[ ] generated output never input | T-015,T-016,T-017,T-018,T-019,T-021,T-022,T-023,T-024,T-025,T-026,T-027 | T-029,T-037,T-038,T-039,T-041,T-053 |
| T-029 | P2 | M | 4h | TBD — Retro | implementation agent | TBD — register/individual exemption before Entry Gate | Read-only init/upgrade/rollback Plan handlers | `core/kit_planner.py`; `tests/unit/test_kit_planner.py`; `tests/integration/test_plan_cli.py` | [ ] deterministic exact targets/sinks<br>[ ] response events/pre-eligibility pass | T-013,T-014,T-015,T-020,T-028 | T-031,T-033,T-034,T-035,T-037,T-038,T-039,T-042 |
| T-030 | P2 | M | 4h | TBD — Retro | implementation agent | TBD — register/individual exemption before Entry Gate | Provider/Grant/bootstrap/consumption authority | `core/kit_authority.py`; `tests/unit/test_kit_authority.py`; `tests/integration/test_authorize_cli.py` | [ ] expiry/role/scope/replay pass<br>[ ] strings alone cannot authorize | T-004,T-009,T-010,T-011,T-012,T-015 | T-031,T-034,T-036 |
| T-031 | P2 | M | 4h | TBD — Retro | implementation agent | TBD — register/individual exemption before Entry Gate | Plan/Grant/Policy observation authorization | `core/kit_observation.py`; `tests/integration/test_observation_authorization.py` | [ ] path/event/schema/Policy/max-count/Grant scope bind<br>[ ] authority logic reused, not copied | T-014,T-029,T-030 | T-032,T-033,T-034,T-035,T-057,T-058,T-060,T-064,T-065 |
| T-032 | P2 | S | 1.5h | TBD — Retro | implementation agent | TBD — register/individual exemption before Entry Gate | Route authorized-sink integration | `core/workflow_graph.py`; `tests/integration/test_route_cli.py` | [ ] authorization/limit/E_WRITE/four-layer precedence pass<br>[ ] response-only still works | T-017,T-031 | T-040 |
| T-033 | P2 | S | 1.5h | TBD — Retro | implementation agent | TBD — register/individual exemption before Entry Gate | Plan-handler authorized-sink integration | `core/kit_planner.py`; `tests/integration/test_plan_cli.py` | [ ] authorized sink optional<br>[ ] sink failure preserves plan result | T-029,T-031 | T-034 |
| T-034 | P2 | M | 4h | TBD — Retro | implementation agent | TBD — register/individual exemption before Entry Gate | Apply/recover WAL, events, Receipt | `core/kit_planner.py`; `tests/integration/test_kit_recovery.py`; `tests/integration/test_apply_recover_cli.py` | [ ] reservation/CLAIMED/PENDING/DONE/FINALIZING crashes pass<br>[ ] one Receipt/consumption | T-013,T-029,T-030,T-031,T-033 | T-035,T-036,T-042 |
| T-035 | P2 | M | 4h | TBD — Retro | implementation agent | TBD — register/individual exemption before Entry Gate | Strictly read-only Doctor plus authorized observation | `core/kit_doctor.py`; `tests/unit/test_kit_doctor.py`; `tests/integration/test_doctor_cli.py` | [ ] zero project writes<br>[ ] nullable counts/event and sink failures pass | T-013,T-019,T-029,T-031,T-034 | T-036,T-037,T-038,T-039,T-040,T-066 |
| T-036 | P3 | M | 4h | TBD — Retro | implementation agent | TBD — register/individual exemption before Entry Gate | Host probe/activation/Receipt/recovery | `core/kit_host.py`; `tests/unit/test_kit_host.py`; `tests/integration/test_host_cli.py` | [ ] Grant before host read<br>[ ] second Grant for mutation<br>[ ] timeout/redaction/recovery and zero KitEvent pass | T-004,T-009,T-010,T-011,T-012,T-018,T-030,T-034,T-035 | T-038,T-039,T-040,T-058 |
| T-037 | P3 | M | 4h | TBD — Retro | implementation agent | TBD — register/individual exemption before Entry Gate | Codex Adapter/template/native smoke | `adapters/codex/adapter.json`; `adapters/codex/templates/AGENTS.md.tmpl`; `tests/integration/test_codex_adapter.py` | [ ] origin/duplicate/init/Doctor/route pass | T-018,T-028,T-029,T-035 | T-040,T-047,T-053,T-061 |
| T-038 | P3 | M | 4h | TBD — Retro | implementation agent | TBD — register/individual exemption before Entry Gate | Hermes Adapter/templates/native round trip | `adapters/hermes/adapter.json`; `adapters/hermes/templates/AGENTS.md.tmpl`; `adapters/hermes/templates/hermes.md.tmpl`; `tests/integration/test_hermes_adapter.py` | [ ] precedence and safe round trip pass<br>[ ] unsafe path human_required | T-018,T-028,T-029,T-035,T-036 | T-040,T-047,T-053,T-061 |
| T-039 | P3 | M | 4h | TBD — Retro | implementation agent | TBD — register/individual exemption before Entry Gate | OpenClaw Adapter/template/workspace smoke | `adapters/openclaw/adapter.json`; `adapters/openclaw/templates/AGENTS.md.tmpl`; `tests/integration/test_openclaw_adapter.py` | [ ] workspace precedence/separate Plan/no unauthorized copy pass | T-018,T-028,T-029,T-035,T-036 | T-040,T-047,T-053,T-061 |
| T-040 | P3 | M | 4h | TBD — Retro | implementation agent | TBD — register/individual exemption before Entry Gate | Shared three-platform and routed-observation suite | `tests/integration/test_platform_conformance.py`; `tests/fixtures/workflow-kit/platform-matrix.json` | [ ] three CUJs/native smokes pass<br>[ ] response-only and authorized-sink routes pass on all platforms<br>[ ] required degradation blocks | T-019,T-032,T-035,T-036,T-037,T-038,T-039 | T-054,T-058,T-061,T-067,T-068 |
| T-041 | P4 | M | 4h | TBD — Retro | implementation agent | TBD — register/individual exemption before Entry Gate | Archive classifier/audit/Plan and baseline inventory | `core/kit_archive.py`; `config/archive-map.json`; `tests/unit/test_kit_archive.py`; `tests/integration/test_archive_cli.py`; `tests/fixtures/workflow-kit/archive-reference-baseline.json` | [ ] four classes and access modes validated<br>[ ] unclassified/write-to-archive fail<br>[ ] baseline is classifier fixture only | T-007,T-008,T-009,T-010,T-011,T-012,T-028 | T-042,T-043,T-044,T-045,T-046,T-047,T-048,T-049,T-050,T-051 |
| T-042 | P4 | M | 4h | TBD — Retro | implementation agent | TBD — register/individual exemption before Entry Gate | Non-destructive V3 migration/event path | `core/kit_migration_v4.py`; `tests/unit/test_kit_migration_v4.py`; `tests/integration/test_migrate_v3_cli.py` | [ ] history byte-identical<br>[ ] explicit migration mode only<br>[ ] ambiguity/event rules pass | T-013,T-020,T-029,T-034,T-041 | T-066 |
| T-043 | P4 | M | 4h | TBD — Retro | implementation agent | TBD — register/individual exemption before Entry Gate | Successor notices for stages 00–04 | `docs/00-positioning/_index_en.md`; `docs/00-positioning/_index_zh.md`; `docs/01-prd/_index_en.md`; `docs/01-prd/_index_zh.md`; `docs/02-spec/_index_en.md`; `docs/02-spec/_index_zh.md`; `docs/03-plan/_index_en.md`; `docs/03-plan/_index_zh.md`; `docs/04-test-plan/_index_en.md`; `docs/04-test-plan/_index_zh.md` | [ ] each root has bilingual-visible canonical successor<br>[ ] notice tests pass | T-041 | T-051 |
| T-044 | P4 | M | 4h | TBD — Retro | implementation agent | TBD — register/individual exemption before Entry Gate | Successor notices for stages 05–08 | `docs/05-multi-agent-coordination/_index_en.md`; `docs/05-multi-agent-coordination/_index_zh.md`; `docs/06-implementation/_index_en.md`; `docs/06-implementation/_index_zh.md`; `docs/07-review/_index_en.md`; `docs/07-review/_index_zh.md`; `docs/08-commit/_index_en.md`; `docs/08-commit/_index_zh.md` | [ ] each root has bilingual-visible successor<br>[ ] notice tests pass | T-041 | T-051 |
| T-045 | P4 | M | 4h | TBD — Retro | implementation agent | TBD — register/individual exemption before Entry Gate | Successor notices for 09–12 and 90 | `docs/09-retro/_index_zh.md`; `docs/09-retro/superseded.md`; `docs/10-coding-practices/_index_en.md`; `docs/10-coding-practices/_index_zh.md`; `docs/11-governance/_index_en.md`; `docs/11-governance/_index_zh.md`; `docs/12-pre-execution-guard/_index_en.md`; `docs/12-pre-execution-guard/_index_zh.md`; `docs/90-pitfalls/_index_en.md`; `docs/90-pitfalls/_index_zh.md` | [ ] every root has English/Chinese-visible successor<br>[ ] no history deletion | T-041 | T-051 |
| T-046 | P4 | M | 4h | TBD — Retro | implementation agent | TBD — register/individual exemption before Entry Gate | Product entry active-reference cleanup | `README.md`; `QUICKSTART.md`; `QUICKSTART.zh.md`; `docs/CONVENTIONS.md`; `CHANGELOG.md`; `CHANGELOG.zh.md`; `skills/archive/README.md` | [ ] active authority uses V4 sources<br>[ ] changelog history classified, not rewritten as authority | T-021,T-022,T-023,T-024,T-025,T-026,T-027,T-041 | T-051,T-066 |
| T-047 | P4 | M | 4h | TBD — Retro | implementation agent | TBD — register/individual exemption before Entry Gate | Platform active-reference cleanup | `docs/platforms/codex.md`; `docs/platforms/hermes.md`; `docs/platforms/openclaw.md`; `docs/platforms/claude-code.md` | [ ] first three align descriptors<br>[ ] Claude Code explicitly outside V4 official baseline | T-018,T-037,T-038,T-039,T-041 | T-051,T-066 |
| T-048 | P4 | M | 4h | TBD — Retro | implementation agent | TBD — register/individual exemption before Entry Gate | Normative-doc active-reference cleanup | `docs/adr/_index_zh.md`; `docs/agent_engineering_workflow_structure_and_naming_v1.0_2026-07-12.en.md`; `docs/agent_engineering_workflow_structure_and_naming_v1.0_2026-07-12.zh.md` | [ ] forbidden current-authority references removed<br>[ ] historical context retained | T-041 | T-051,T-066 |
| T-049 | P4 | M | 4h | TBD — Retro | implementation agent | TBD — register/individual exemption before Entry Gate | Retro compatibility entries stop archive writes | `scripts/retro-init.sh`; `scripts/retro-check.py`; `tests/unit/test_retro_compatibility.py` | [ ] init is no-write deprecated entry<br>[ ] normal V4 reads Manifest evidence only<br>[ ] explicit legacy mode is read-only | T-027,T-041 | T-051,T-066 |
| T-050 | P4 | M | 4h | TBD — Retro | implementation agent | TBD — register/individual exemption before Entry Gate | Gate compatibility reachability | `scripts/gate-check.py`; `tests/test_gate_check.py` | [ ] normal path delegates current validator without legacy reads<br>[ ] explicit legacy mode is read-only | T-020,T-041 | T-051,T-066 |
| T-051 | P4 | M | 4h | TBD — Retro | implementation agent | TBD — register/individual exemption before Entry Gate | Final live-reference policy/inventory Gate | `core/kit_archive.py`; `config/archive-map.json`; `tests/integration/test_archive_reference_policy.py`; `tests/fixtures/workflow-kit/archive-reference-final.json` | [ ] live forbidden=0/unclassified=0<br>[ ] final allowed refs match class/rule/access mode<br>[ ] normal V4 reachability excludes legacy roots | T-041,T-043,T-044,T-045,T-046,T-047,T-048,T-049,T-050 | T-053,T-054,T-066,T-069 |
| T-052 | P4 | M | 4h | TBD — Retro | implementation agent | TBD — register/individual exemption before Entry Gate | Package-evidence semantic validator | `core/kit_release_validation.py`; `tests/unit/test_package_evidence_bindings.py` | [ ] RPR→RVR only<br>[ ] state/subject/reason/cycle/stale bindings pass | T-005,T-006,T-007,T-008,T-009,T-010,T-012 | T-053,T-054,T-055,T-056,T-057,T-059,T-060,T-062,T-064,T-065 |
| T-053 | P4 | S | 1.5h | TBD — Retro | implementation agent | TBD — register/individual exemption before Entry Gate | Final production Kit binding | `config/workflow-kit.json`; `tests/integration/test_final_kit_binding.py` | [ ] all schemas/config/Skills/templates/three Adapters/archive/reason data bind exact digests<br>[ ] no fixture source | T-002,T-003,T-004,T-005,T-006,T-007,T-008,T-015,T-018,T-028,T-037,T-038,T-039,T-051,T-052 | T-054,T-066 |
| T-054 | P4 | M | 4h | TBD — Retro | implementation agent | TBD — register/individual exemption before Entry Gate | Strict final source validation | `core/kit_source_validation.py`; `tests/unit/test_kit_source_validation.py`; `tests/integration/test_validate_sources_cli.py` | [ ] archive notices/classification/coverage/schema/semantic checks pass<br>[ ] no package operation starts before success | T-019,T-040,T-051,T-052,T-053 | T-055,T-057,T-066,T-067,T-068,T-069 |
| T-055 | P4 | M | 4h | TBD — Retro | implementation agent | TBD — register/individual exemption before Entry Gate | Output capability and immutable occurrence claim primitives | `core/kit_occurrence.py`; `tests/unit/test_package_output_capability.py` | [ ] actual-output filesystem probe passes or fails pre-eligibility<br>[ ] owner-temp/hard-link CAS/no-clobber/fsync guarantees pass<br>[ ] no report, event, operation, or recovery policy exists | T-005,T-006,T-009,T-010,T-011,T-012,T-052,T-054 | T-056,T-057,T-060,T-062,T-063,T-065 |
| T-056 | P4 | M | 4h | TBD — Retro | implementation agent | TBD — register/individual exemption before Entry Gate | Fixed-slot occurrence publication state machine | `core/kit_occurrence.py`; `tests/unit/test_package_occurrence_state.py` | [ ] claimed/prepared/published slots and digest chain pass<br>[ ] report/event/RPR/RVR fixed destinations are immutable<br>[ ] no operation-specific recovery or public CLI | T-005,T-006,T-009,T-010,T-011,T-012,T-013,T-052,T-055 | T-057,T-060,T-062,T-063,T-065 |
| T-057 | P4 | M | 4h | TBD — Retro | implementation agent | TBD — register/individual exemption before Entry Gate | Deterministic assemble occurrence | `core/kit_packaging.py`; `tests/integration/test_package_assemble_cli.py` | [ ] strict validation and claimed occurrence required<br>[ ] payload plus original report/event/evidence publish through fixed slots<br>[ ] assemble is valid but never official | T-013,T-014,T-031,T-052,T-054,T-055,T-056 | T-058,T-062,T-064,T-065,T-067,T-068 |
| T-058 | P4 | M | 4h | TBD — Retro | implementation agent | TBD — register/individual exemption before Entry Gate | Per-Adapter conformance with authorized observation | `core/kit_provenance.py`; `tests/unit/test_kit_conformance.py`; `tests/integration/test_conformance_cli.py` | [ ] exact payload/runtime/fixture binding<br>[ ] ordered event digest and sink failure pass | T-013,T-031,T-036,T-040,T-057 | T-059,T-061,T-065,T-067,T-068 |
| T-059 | P4 | S | 1.5h | TBD — Retro | implementation agent | TBD — register/individual exemption before Entry Gate | Multi-subject provenance create/verify | `core/kit_provenance.py`; `tests/unit/test_kit_provenance.py`; `tests/integration/test_provenance_cli.py` | [ ] sorted subjects/reports bind<br>[ ] no self/downstream digest | T-007,T-009,T-010,T-011,T-012,T-052,T-058 | T-060,T-061,T-065,T-067,T-068 |
| T-060 | P4 | M | 4h | TBD — Retro | implementation agent | TBD — register/individual exemption before Entry Gate | Single-seal occurrence/trust/RVR/observation | `core/kit_packaging.py`; `tests/integration/test_package_seal_cli.py` | [ ] paired attestation and claimed occurrence required<br>[ ] local-untrusted valid/non-official<br>[ ] verified eligibility is external | T-005,T-006,T-007,T-009,T-010,T-011,T-012,T-013,T-014,T-031,T-052,T-055,T-056,T-059 | T-061,T-062,T-064,T-065,T-067,T-068 |
| T-061 | P4 | M | 4h | TBD — Retro | implementation agent | TBD — register/individual exemption before Entry Gate | Three-subject seal-all occurrence | `core/kit_packaging.py`; `tests/integration/test_package_seal_all_cli.py` | [ ] exactly Codex/Hermes/OpenClaw<br>[ ] fixed-slot occurrence has no partial official result<br>[ ] bytes repeat | T-037,T-038,T-039,T-040,T-058,T-059,T-060 | T-062,T-064,T-065,T-066,T-067,T-068 |
| T-062 | P4 | M | 4h | TBD — Retro | implementation agent | TBD — register/individual exemption before Entry Gate | Operation-aware occurrence reconciliation engine | `core/kit_occurrence_recovery.py`; `tests/unit/test_package_reconciliation.py` | [ ] assemble/seal/seal-all primary and Gate facts reconcile separately<br>[ ] claimed/prepared/partial/published states recover only unique facts<br>[ ] third digest/tamper is conflict, never overwrite | T-052,T-055,T-056,T-057,T-060,T-061 | T-063,T-064,T-065 |
| T-063 | P4 | M | 4h | TBD — Retro | implementation agent | TBD — register/individual exemption before Entry Gate | Unclaimed occurrence abandonment and race semantics | `core/kit_occurrence_recovery.py`; `tests/unit/test_package_abandonment.py` | [ ] abandoned disposition competes for slot 000 by CAS<br>[ ] foreign temps are retained and later slots forbidden<br>[ ] claim-versus-abandon loser returns conflict | T-055,T-056,T-062 | T-064,T-065 |
| T-064 | P4 | M | 4h | TBD — Retro | implementation agent | TBD — register/individual exemption before Entry Gate | Public report-recover CLI and operation integrations | `core/kit_occurrence_recovery.py`; `scripts/manage_workflow_kit.py`; `tests/integration/test_package_report_recover_cli.py` | [ ] recover and abandon nullable response unions pass<br>[ ] all three operations reconstruct only original facts<br>[ ] one recovery response event, authorized sink, and full error precedence pass | T-011,T-012,T-013,T-014,T-031,T-052,T-057,T-060,T-061,T-062,T-063 | T-065,T-066,T-067,T-068 |
| T-065 | P4 | M | 4h | TBD — Retro | implementation agent | TBD — register/individual exemption before Entry Gate | Exhaustive package crash/concurrency/evidence Gate | `tests/integration/test_package_occurrence_recovery.py`; `tests/fixtures/workflow-kit/package-crash-matrix.json` | [ ] every temp/link/fsync boundary for three operations/recovery<br>[ ] two recoverers and claim-versus-abandon races<br>[ ] third digest never overwritten | T-005,T-006,T-009,T-010,T-011,T-012,T-013,T-014,T-031,T-052,T-055,T-056,T-057,T-058,T-059,T-060,T-061,T-062,T-063,T-064 | T-066,T-067,T-068,T-069 |
| T-066 | P5 | M | 4h | TBD — Retro | implementation agent | TBD — register/individual exemption before Entry Gate | Exact-copy repository canary only | `tests/integration/test_kit_repository_canary.py` | [ ] temp copy receives full adoption outputs<br>[ ] Doctor/source validation/recovery pass there<br>[ ] source worktree hash/status unchanged | T-035,T-042,T-046,T-047,T-048,T-049,T-050,T-051,T-053,T-054,T-061,T-064,T-065 | T-067,T-068,T-069 |
| T-067 | P5 | S | 1.5h | TBD — Retro | implementation agent | TBD — register/individual exemption before Entry Gate | CI lanes | `.github/workflows/workflow-ci.yml`; `tests/integration/test_workflow_ci_contract.py` | [ ] required/T1/T2/three-platform/archive/package/recovery/canary lanes<br>[ ] no auto publish/deploy | T-040,T-054,T-057,T-058,T-059,T-060,T-061,T-064,T-065,T-066 | T-068,T-069 |
| T-068 | P5 | M | 4h | TBD — Retro | implementation agent | TBD — register/individual exemption before Entry Gate | Performance and cross-run/OS reproducibility | `tests/performance/test_kit_performance.py`; `tests/integration/test_package_reproducibility.py`; `tests/fixtures/workflow-kit/benchmark-profile.json` | [ ] Spec p95 enforced<br>[ ] p99/ceilings reported<br>[ ] macOS/Linux digests match | T-040,T-054,T-057,T-058,T-059,T-060,T-061,T-064,T-065,T-066,T-067 | T-069 |
| T-069 | P5 | S | 1.5h | TBD — Retro | coordinator agent | TBD — register/individual exemption before Entry Gate | Execute Test Plan, sanitize evidence, create Candidate | None — no worktree-content mutation; preflighted Git-index transaction and Manifest-bound detached evidence only | [ ] snapshot index and planned target blobs before mutation; any pre-existing out-of-scope staged path fails closed and leaves the index byte-identical to the snapshot<br>[ ] pre-existing in-scope staged content is reused only when identical to the planned Candidate, otherwise stop with the index unchanged<br>[ ] after a clean preflight, stage exactly Manifest targets and prove the worktree content digest unchanged<br>[ ] any failure adds no out-of-scope staged path; staging never clears or overwrites preflighted user content<br>[ ] Candidate binds the exact staged tree and grants no commit/push authority | T-051,T-054,T-065,T-066,T-067,T-068 | T-070 |
| T-070 | P5 | S | 1.5h | TBD — Retro | independent reviewer | TBD — register/individual exemption before Entry Gate | Review exact Candidate | None — read-only detached Review evidence | [ ] reviewer independent<br>[ ] APPROVED or findings<br>[ ] no later authority inferred | T-069 | None |

### 3.1 Dependency and task integrity

`Depends` and `Blocks` are exact reverse mappings. A Plan test parses all 70
rows and proves unique IDs, exact reversals, DAG acyclicity, phase monotonicity,
and these semantic constraints: event/sink primitives precede emitters; sink
authorization depends on Plan and authority; P1 route claims response only;
notices and reference classification are separate; all forbidden active
references are removed before final Kit/source validation; final source
validation precedes every package operation; the release chain is occurrence
primitives → assemble → conformance → provenance → seal → seal-all → operation-
aware reconciliation → public recovery → crash/concurrency Gate.

### 3.2 Command, event, and error ownership

| Contract | Implementation/test owner |
|---|---|
| CLI dispatch and all error envelopes | T-011/T-012 |
| Catalog/route/coverage | T-016/T-017/T-019; route persistent sink T-032 |
| Plans/authorize/apply/recover/Doctor | T-029/T-030/T-034/T-035; Plan sink T-033 |
| Host plan/probe/activate/apply/recover | T-036 |
| Migration/archive/validate-sources | T-042/T-041+T-051/T-054 |
| Package occurrence/assemble/conformance/provenance/seal/all/recover | primitives T-055/T-056; operations T-057–T-061; recovery T-062–T-064; crash Gate T-065 |
| Nine event schemas/order/privacy | T-003/T-013; handler integrations T-017,T-029,T-032–T-035,T-042,T-057,T-058,T-060,T-061,T-064 |
| E_INPUT,E_NOT_FOUND,E_SCHEMA,E_INTERNAL | T-002–T-012; trigger tests in each handler |
| E_PATH,E_CONFLICT,E_STALE_PLAN,E_STALE_REPORT | T-010,T-029,T-034,T-036,T-055–T-065 |
| E_AUTHORITY,E_EXPIRED,E_ATTESTATION | T-030,T-031,T-059,T-060 |
| E_GATE,E_LOOP,E_STATE,E_AMBIGUOUS | T-017,T-042 |
| E_COMPAT,E_CAPABILITY,E_PLATFORM,E_COVERAGE,E_ARCHIVE | T-015,T-018,T-019,T-036,T-041,T-051,T-054,T-055,T-064 |
| E_INTEGRITY,E_DEPENDENCY,E_DRIFT | T-015,T-016,T-035,T-041,T-054 |
| E_WRITE,E_VERIFY,E_RECOVERY,E_PROVENANCE | T-010,T-014,T-031,T-034,T-052,T-055–T-065 |

The Test Plan must enumerate every public code at least once and every event's
handler-entry eligibility, `events: []` pre-boundary, success/failure/conflict/
safe-stop paths, result-conditional metadata, sink failure, and cardinality.
Route emits Skill resolution first and zero/one final transition second;
rollback/host emit zero Kit events and use Receipt/HostProbeReport.

## §4 Dependencies

| Type | Item | Status | Mitigation/owner |
|---|---|---|---|
| Internal | Approved PRD/Spec/Impact/ADRs and 95-test V3 baseline | Available | Semantic change returns to upstream Gate; regression each phase |
| Internal | External task cards or individual exemptions T-001–T-070 | Pending | Human owner/coordinator completes before Entry Gate |
| External | Codex, Hermes, OpenClaw runtimes | Available with local/fixture probes | Version/origin/timeout fail closed; no network correctness dependency |
| Infrastructure | macOS/Linux benchmark runners | Pending before T-068 | Candidate waits; queue time stays calendar-only |
| Infrastructure | Release signature verifier/trust root | Pending before official T-059/T-060 path | Local-untrusted tests proceed; official classification blocks |

### 4.1 Implementation Entry Gate

- [ ] Human owner approved this exact Plan and the later Test Plan.
- [ ] Manifest `target_files` is a monotonic extension of the current approved
      V4 target set: retain `.workflow/manifest.json`, Positioning, PRD, Spec,
      Impact, Plan, and all ADRs; add the approved Test Plan and the exact union
      of every non-`None` repository file in T-001–T-068. Remove no approved
      target; use no directory or glob.
- [ ] Every task has a card ID or individual approved exemption.
- [ ] Machine check proves 70 tasks, sizes/effort, reverse edges, phase order,
      semantic ordering, shared-file serialization, and DAG.
- [ ] `python3 scripts/check_workflow.py check --project-root .` passes.
- [ ] Any newly discovered target stops work until Plan/Test Plan/Manifest are
      revised and their applicable Gate renewed.

## §5 Risks & Mitigations

| Development risk | When | Probability | Impact | Mitigation |
|---|---|---:|---:|---|
| Schema and semantic-validator drift | P0/P4 | Medium | High | Split contract families; versioned validator; final binding/source Gate |
| Archive cleanup misses an active path | P4 | High | High | Baseline classifier fixture plus dynamic final scan; unclassified fail closed |
| Shared planner/events/packaging edits conflict | P2/P4 | Medium | High | Explicit serial dependencies; one active owner per shared file |
| Native behavior diverges from docs | P3 | Medium | High | Effective-origin/native smoke for every official Adapter |
| Crash matrix creates slow feedback | P4/P5 | Medium | Medium | Fast deterministic subset per PR; full matrix at package/Candidate Gate |
| Cross-OS nondeterminism arrives late | P4/P5 | Medium | High | Canonical primitives in P0; supported-OS Gate blocks Candidate |

## §6 Rollout Strategy

- **Mechanism**: shadow/fixture rollout; no production-service flag.
- **Stages**: 0% external projects → one isolated fixture per Adapter → one
  exact temporary repository copy → reviewed opt-in package. The source
  worktree and personal host config are never rollout targets.
- **Promotion**: 100% CUJs; all three Adapters; forbidden/unclassified legacy
  references = 0; active recovery = 0; P0/P1/P2 findings = 0; p95 and supported-
  OS reproducibility pass.
- **Rollback triggers**: any unauthorized mutation/data loss, third digest
  overwrite, Receipt mismatch, non-reproducible output, Adapter regression, or
  active legacy authority.
- **Rollback**: stop mutation, run explicit recover/rollback against retained
  evidence, restore prior Lock/package, and create a separately reviewed revert
  Candidate. Fixture/canary recovery target is <10 minutes; release correction
  target is one engineering day. No evidence/history deletion.

## §7 Verification Plan

- **Unit**: all schema conditionals, canonical I/O, path/CAS, Catalog/Graph,
  event/sink primitives, archive classifier, semantic validator.
- **Integration**: every Spec command/error, authority/WAL, optional sinks,
  migration/compatibility reachability, three Adapters, package/recovery chain.
- **E2E**: five PRD CUJs plus three platform first-run smokes, migration, exact-
  copy canary, and three-subject local package.
- **Manual**: controlling-TTY confirmation and `human_required` instructions;
  never substitutes for automated contracts.
- **Detailed Stage 4 design**: `docs/test-plans/workflow-kit-v4.md`, created only
  after this Plan Gate under `test-plan-authoring`.

## §8 Open Questions

| # | Question | Decision deadline | Impact/resolution |
|---|---|---|---|
| Q1 | External card IDs or individual task exemptions? | Before Entry Gate | Populate each Kanban cell; no implementation before resolution |
| Q2 | Exact macOS/Linux runner images? | Before T-068 | Record in Test Plan/config; no Spec semantic change |
| Q3 | Signature verifier/trust root? | Before official T-059/T-060 tests | Configure fixture/provider or keep official path blocked |

No wishlist is parked here. API, authority, platform, evidence-direction, or
lifecycle changes return to Spec/ADR Gate; configuration decisions update Plan,
Test Plan, and Manifest before use.

## §9 References

- [Approved Spec](../specs/workflow-kit-v4.md)
- [Approved PRD](../prd/workflow-kit-v4.md)
- [Approved Impact](../impact/workflow-kit-v4.md)
- [Positioning](../roadmap/agent-workflow-kit.md)
- [ADR-0003](../adr/0003-canonical-kit-and-adapter-boundary.md)
- [ADR-0004](../adr/0004-plan-bound-authority-and-recovery.md)
- [ADR-0005](../adr/0005-deterministic-multi-subject-provenance.md)
- Base commit: `11643af`

## §10 History

| Date | Version | Change |
|---|---|---|
| 2026-08-12 | v1.0 | Initial 24-task Plan |
| 2026-08-12 | v1.1 | 39 tasks and initial ownership matrices |
| 2026-08-12 | v1.2 | 51 tasks aligned to revised event/package contracts |
| 2026-08-12 | v1.3 | 66 bounded tasks; pre-validation archive cleanup/classifier; split schemas/I/O/CLI; authorized-sink staging; standard 10 sections and per-task tracking |
| 2026-08-12 | v1.4 | 70 tasks; Candidate-closed route sink; monotonic Manifest targets; operation-aware occurrence/recovery split; exact index/evidence authority |

### Plan Gate

- [x] Approved upstream documents are referenced without redefining semantics.
- [x] Six phases have deliverables and quantified, attainable exits.
- [x] Every task has ID/Phase/Size/Estimate/Actual/Owner/Kanban/Description/
      Exact files/checkbox Acceptance/Depends/Blocks.
- [x] Commands, errors, events, evidence, archive classes, Skills, and three
      Adapters have implementation/test ownership.
- [x] Test Plan is correctly deferred until Plan approval.
- [ ] Independent reviewer approves this exact Plan without P0/P1/P2.
- [ ] Human owner approves this exact Plan.
