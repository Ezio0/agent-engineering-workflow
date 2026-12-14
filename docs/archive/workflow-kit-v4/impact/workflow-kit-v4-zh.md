# Agent Engineering Workflow Kit V4——影响分析

> **状态**：已修订——等待重新独立复审
> **创建日期**：2026-08-12
> **关联 PRD**：[`docs/prd/workflow-kit-v4-zh.md`](../prd/workflow-kit-v4-zh.md)
> **已确认 Spec**：[`docs/specs/workflow-kit-v4-zh.md`](../specs/workflow-kit-v4-zh.md)
> **范围**：Codex、Hermes、OpenClaw 都是 V4.0 本次交付目标

## 1. 执行摘要

V4 把本仓库从“以可阅读手册为主、附带可执行验证内核”转变成可安装的 Workflow Kit 产品。
这是一项全仓库变更：新增 canonical Graph、Catalog、schema、Adapter、package、authority、
recovery 和 migration 契约；把 Skills 转为轻量 capability 入口；并通过一个公共 CLI 提供采用、
健康检查、routing、upgrade、conformance 和本地 package generation。

现有 V3.1 Policy、Manifest、Candidate、Review、Commit Receipt、Tier 和 incident 契约继续作为
lifecycle kernel。V4 绑定并分发这些契约，不取代其 authority，也不改写历史 evidence。本次不
引入数据库、daemon、hosted control plane、付费服务、生产部署或自动 Git/外部操作。

变更影响大但可恢复。Project 与 host mutation 分别绑定 Plan、独立授权、journal 和 Receipt。
生成 package 只从 canonical sources 派生，永远不能反向成为权威输入。

## 2. 仓库组件影响

### 2.1 新增 canonical 组件

| 区域 | 计划路径 | 影响 |
|---|---|---|
| Kit 契约 | `config/workflow-kit.json` | 绑定 Policy、Graph、Catalog、schemas、Adapters、templates、translations、archive map 和 compatibility ranges |
| Routing 模型 | `config/workflow-graph.json` | 定义 lifecycle nodes、合法 transitions、predicates、evidence、Gates 与 loop limits |
| Capability discovery | `config/skill-catalog.json` | 让 Skill identity、inputs、outputs、dependencies、roles、evidence 与 failure routes 可机读 |
| Schemas | `config/schemas/*.schema.json` | 验证 Kit、Graph、Catalog、Adapter、Plan、Lock、Event、Grant、Consumption、Host Probe、package、conformance、provenance 与 archive records |
| 平台 Adapters | `adapters/codex/`、`adapters/hermes/`、`adapters/openclaw/` | 声明 runtime discovery、precedence、activation、smoke 与 safe degradation，不让 engine 按平台分支 |
| Project templates | `templates/project/` | 提供有边界的 `AGENTS.md` block 与 managed project files |
| Fixtures | `tests/fixtures/workflow-kit/` | 提供 shared lifecycle、platform smoke、migration、crash 与 package fixtures |

全部 policy values、thresholds、平台路径、command templates 和 compatibility ranges 都属于配置
数据。通用 Python modules 不硬编码用户或环境专属值。

### 2.2 新增 engine 与 CLI 组件

`core/` 下新增：

- `kit_manifest.py`：加载并绑定 canonical source versions/digests。
- `skill_catalog.py`：验证 capability 声明与 dependency graph。
- `workflow_graph.py`：验证并 route lifecycle state transitions。
- `adapter_contract.py`：加载声明式平台行为与 render context。
- `kit_authority.py`：验证不可变 Grant 与 exclusive consumption。
- `kit_planner.py`：plan、apply、recover、rollback 并写 Receipt。
- `kit_doctor.py`：验证 adoption integrity、compatibility、drift 与 smoke。
- `kit_coverage.py`：计算声明式 capability coverage，不在 engine branch 中嵌入平台专属要求。
- `kit_errors.py`：定义稳定的公共 error envelope 与 precedence。
- `kit_host.py`：执行独立授权的 host probe/activation，并绑定 report、Receipt 与 restart recovery。
- `kit_io.py`：强制 canonical serialization、digests、path confinement、no-clobber publication 与
  durability primitives。
- `kit_observation.py`：授权并追加 Plan-bound local observation sinks。
- `kit_occurrence.py`：实现 output capability proof 与不可变 fixed-slot package occurrence publication。
- `kit_occurrence_recovery.py`：按 operation reconcile package facts，并显式 recover/abandon，且不改变
  primary result。
- `kit_packaging.py`：assemble/seal 确定性 packages。
- `kit_provenance.py`：绑定 multi-subject conformance 与 provenance。
- `kit_release_validation.py`：验证单向 PackageReport persistence 与外部 release-eligibility evidence。
- `kit_source_validation.py`：在 canonical、archive、coverage、schema 与 semantic source checks 全部
  通过前阻止 packaging。
- `kit_archive.py`：强制 legacy authority isolation。
- `kit_migration_v4.py`：规划 V3 到 V4 的采用，不改写 evidence。
- `kit_events.py`：生成已验证、privacy-safe 的本地 events。

`scripts/manage_workflow_kit.py` 成为 V4 公共 CLI。现有 `scripts/check_workflow.py` 继续作为
lifecycle validator；V4 通过稳定模块边界调用或复用它，不复制规则。

精确 verification ownership 如下：

| Engine component | 精确 unit/integration verification targets |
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
| `core/kit_events.py` | `tests/unit/test_kit_events.py`; 上述 handler integrations 与 `tests/integration/test_kit_cli_dispatch.py` |

以上路径都已被 Human-approved Authority Envelope allowlist，但仍只是规划中的 implementation/
verification targets，尚未进入 active Manifest。任何 implementation write 之前，已通过 Gate 的
Plan 与 Test Plan 必须把每个精确路径加入 active Manifest。平台要求与 package selection 继续由
版本化 Adapter/Kit/config data 声明；测试只验证绑定，不在 engine branches 中重新定义这些数据。

### 2.3 修改现有组件

- 精确修改的 kernel 文件为 `core/workflow_policy.py`、`core/workflow_manifest.py`、
  `core/workflow_validation.py`、`core/workflow_evidence.py` 与 `core/workflow_types.py`；它们只开放
  Kit 所需的稳定 Policy、Manifest、validation、evidence 与 type interfaces。现有 classification
  与 migration modules 保持不变并直接复用；V4 专属 migration 位于 `core/kit_migration_v4.py`。
- `config/workflow-policy.json`：仅在 lifecycle Policy 拥有 authority 时注册 V4 artifact、
  evidence、role identifiers；Kit 专属值留在 Kit 配置中。
- `skills/*`：让 active Skills 收敛为 thin capability contracts，删除复制的 Policy rules。
- 根 `AGENTS.md` 是同步的 Delivery Graph 项目指令文件，不是 V4 产品 adoption output。V4 的
  init、migration 或 canary 都不创建或修改它。被采用项目的 `AGENTS.md` 继续是由
  `templates/project/` 管理的生成/合并目标，只在 isolated fixtures 与 exact temporary
  repository copy 中执行。在目标项目中，有边界 managed markers 之外的内容仍归用户所有并按
  byte 保持不变。
- `README.md` 与 active Quickstart/product docs：呈现产品采用路径与三个正式支持平台。
- `docs/platforms/`：与 Adapter descriptor 对齐，但解释性页面不成为 executable authority。
- `.github/workflows/`：运行 canonical validation、conformance fixtures、reproducibility 与
  exact-copy repository canary。Canary 只在临时副本运行，断言全部生成 adoption outputs，并证明
  执行前后 source worktree 与根 `AGENTS.md` digest 均 byte-identical；它不是 live self-adoption。
- `.gitignore`：按需排除生成的 `dist/` 与本地 operation evidence，但不隐藏 canonical schemas
  或 fixture evidence。

### 2.4 明确不改变的组件

- Git 继续作为版本化 source store 和 Candidate tree anchor。
- Candidate approval 仍只授权 exact staged tree。
- Commit、push、merge、deployment、publication 与 external messages 继续拥有独立 authority。
- 现有历史 evidence 与 Git history 永不改写。
- V4 engine 继续使用 Python 3.9+ 标准库。

## 3. Canonical 数据与生成状态影响

### 3.1 事实源

Canonical dependency chain 变为：

```text
workflow-policy.json
  + workflow-graph.json
  + skill-catalog.json
  + schemas
  + canonical Skills/templates
  + adapter descriptors
          ↓ 由 workflow-kit.json 绑定
deterministic project/package outputs
```

生成的 `dist/`、adopted-project copies、Doctor reports 和 package reports 不得反馈进 canonical
compilation。每个派生输出绑定其 source 与 contract digests。

### 3.2 Adopted-project 状态

采用项目可接收 managed `AGENTS.md` 内容、`.agents/skills/<skill-id>/`，以及以下
`.workflow/` 状态：

- Kit Lock、绑定的 Graph、Catalog 与 Adapter report。
- 不可变的 AuthorityGrant copies 与 GrantConsumption reservations。
- Plans、Receipts、privacy-safe events 与 Doctor reports。
- 含脱敏报告、绝不含 host credentials 的 Host-probe evidence。
- 含 managed-file preimages 与 desired staged files 的 recovery bundles。

Project evidence 可能包含 preimages 与 operation metadata。它留在项目控制范围内、排除出
distribution packages，并遵循配置驱动的 retention。Active 或 failed recovery 数据绝不自动删除。

### 3.3 Release 数据

Release creation 新增 PackagePayloadManifest、PackageSetRequest、ConformanceReport、
ProvenanceStatement、detached signatures、archive checksums、compatibility reports、不可变
PackageReports/原 package events、fixed occurrence records、capability proofs 与外部 persistence/
release-validation results。Digest graph 无环：payload 先于 conformance，provenance 绑定排序后的
Adapter subjects，archive digest 只在 seal 后计算。Package report、event、occurrence、probe 与
validation evidence 保持 detached，并排除于 archive/provenance content digests，避免自引用。

Canonical schema surface 扩展为 PackageReport、ReportPersistenceResult、
PackageOccurrenceRecord、PackageCapabilityProof 与 ReleaseValidationResult。Unknown major
version fail closed。Test design 必须覆盖 result-conditional event metadata、route 的有序多 event
response、valid/invalid/unknown-major records、仅对含 self-digest 的 record 做自摘要 tamper，以及
全部 cross-record binding。

Persistence 与 release validation 形成单向图：ReportPersistenceResult 只描述 observed report/event
publication 并拥有自身 digest；ReleaseValidationResult 绑定该 digest 与显式 original/abandoned
occurrence subject。它分别报告 validation status 与 official eligibility，并按
`release-validation-reason-order.json` 绑定的 canonical order 给出全部适用 reasons。Plan/Test Plan
必须覆盖 state-conditional nullable digest pairs、非法跨字段组合、stale observation、subject
mismatch、reverse-reference/cycle rejection、reason ordering 与 semantic-validator failure。

Package output 成为显式 evidence boundary，可包含
`reports/<attempt-id>/<report-id>/` occurrence。No-clobber records 允许通过
`package report-recover` 安全 reconciliation。Recovery 只写调用者选择的 occurrence，不改写原
operation result，也不触碰 canonical sources、项目 `.workflow` 或 host config。Unclaimed
occurrence 被 abandon 时保留不可变 disposition，不删除目录。

Disposition temp 在 no-clobber publication 前崩溃时只是 inert scratch，不是 authority 或 staged
product content，因此不阻断显式 abandonment；abandon/recovery 都不会静默删除 foreign scratch。
Plan/Test Plan 除 later slots 与 report/event 双发布外，还必须覆盖 first-slot crash 及
claim-versus-abandon race。

## 4. Runtime 与平台影响

### Codex

- 使用仓库 `AGENTS.md` 以及 project/personal Skill discovery。
- Duplicate Skill IDs 或无法证明 effective origin 时 fail closed。
- Project adoption 不需要 host activation。

### Hermes

- 使用 `AGENTS.md`，或与已有更高优先级 `.hermes.md` 合并。
- Local Skills 可能覆盖 configured external directories；managed Skill 可写或 origin 异常时阻断
  conformance。
- Host activation 使用独立 Plan，调用原生 `hermes config get/set skills.external_dirs` 并验证
  round trip。

### OpenClaw

- 使用 workspace `AGENTS.md` 并遵循 workspace Skill precedence。
- Workspace 不在仓库内时要求独立 host-probe 与 host-activation Plan；V4 不猜测或静默复制。

### 共享 runtime 行为

- 三个平台消费相同 Policy、Graph、schemas、Catalog 和 canonical Skill payload。
- Shared conformance fixtures 是必需项，platform smoke tests 是增量项。
- 必需 capability 缺失、无安全路径的 degraded 状态或不兼容都会阻断该 Adapter 与 combined
  official release。
- 普通 offline routing/source validation 不调用平台 runtime。显式 probe 有 timeout 和脱敏输出。

## 5. 文档、Skill 与 Archive 影响

Active documentation 分为三种职责：

- 产品文档：discovery、installation、initialization、Doctor、upgrade、rollback、support matrix
  与 trust boundaries。
- 规范机读来源：Policy、Graph、Catalog、schemas 与 Adapter descriptors。
- 历史手册：保留解释与决策历史，但通过 ArchiveMap/successor notices 与 active authority 隔离。

每个必需 lifecycle capability 必须映射到 thin Skill、Catalog entry、Graph node、artifact schema、
validator 与 Adapter capability。复制 Policy thresholds 或 lifecycle rules 的长 Skill 会被迁移、
标记 superseded 或归档，不会静默删除。

现有编号 `docs/NN-*` 目录继续可浏览。启用 archive isolation 后，active README、AGENTS、Skills、
Adapters、templates、configuration 与非 archive docs 不得把这些目录引用为当前 authority。

## 6. 用户与团队流程影响

### 新采用者

用户获得统一的 preview-first 流程：选择 Adapter、创建 Plan、授权 exact Plan、应用 Project Kit、
运行 Doctor。Managed boundary 外的现有项目内容保持不变。

### 现有 V3 采用者

用户获得 dry-run migration report，覆盖当前 Manifest/Policy、project overrides、ambiguous sources、
Skill collisions 与所需 human decisions。Migration 创建新的 V4 bindings 并启动新的 V4 operation
state；历史 evidence 只按 digest 引用，绝不伪造 approval。

### Agents

Agent 通过结构化 Catalog/Graph 契约 routing，不再扫描整套手册。Gate、role、evidence 或
capability 缺失时返回稳定 reason code 与 remediation。Agent 能调用 CLI 不代表获得 authority。

### Reviewers 与 release maintainers

Independent Candidate review 继续与 implementation 分离。Package provenance 还要求 clean
reviewed tree、Candidate/Commit Receipt binding、passing conformance 与 official status 所需的
configured trust。Packaging 只生成本地文件；publication 仍需独立授权。

Official eligibility 由外部推导。`assemble` 与 recovery actions 永不 official；`seal/seal_all`
还要求 primary success、artifact complete、trust verified、全部 source/conformance/provenance
Gates，以及 journal-bound 原 report/event durable observation。Report 不能声明自身 persistence
或 release status。

## 7. Compatibility、Migration 与 Breaking Behavior

### 保留的兼容性

- 现有 V3.1 Manifest、Policy、Candidate、Review、Receipt、incident 与 Retro records 继续可读且
  不可变。
- `scripts/check_workflow.py` 及其稳定 JSON/error contracts 保持 active。
- Project-owned files 只在 recognized managed blocks 或 exact approved targets 中改变。
- Codex、Hermes、OpenClaw 差异由 versioned Adapter descriptors 隔离，不分叉 workflow semantics。

### 有意引入的 breaking/fail-closed 行为

- V4 package 必须具备合法 Kit、Graph、Catalog、schema、Adapter、archive 与 coverage bindings；
  只复制手册不构成有效安装。
- Duplicate IDs、dependency cycles、unreachable nodes、unknown schema majors、stale reports 与
  source-digest mismatch 都会阻断。
- Project 与 host mutation 要求独立 exact Plans 和 single-use Grants。
- Host probing 要求 initialized project evidence root，并在读取 host state 前消费 Grant。
- 三平台 official release 是 all-or-nothing；任一 subject 失败都会阻断 `package seal --all`。
- 未验证 packages 只能作为明确标记的 local-untrusted input，并要求 human-owner 授权采用。

### Migration 边界

Migration 先 dry-run，遇到 ambiguity 即停止，绝不删除 source files、legacy evidence 或 user
overrides。Rollback 只恢复 consumed Plan/Grant 覆盖的 targets，不能创建未规划的新 desired state。

## 8. Test 与 CI 影响

Test Plan 必须为每个 schema、loader、graph predicate、Catalog dependency rule、Adapter contract、
authority record、journal state、deterministic serializer、archive rule 与 error mapping 添加 unit
coverage。

Integration coverage 必须包括：

- 三个平台的 fresh init、existing `AGENTS.md` merge、Doctor、upgrade、rollback 与 V3 migration。
- 从 Positioning 到 Retro/T3 paths 的 shared lifecycle routing。
- 三个平台上的 Skill duplicate 与 higher-precedence origin detection。
- Reservation/`CLAIMED`、每个 target `PENDING/DONE`、`FINALIZING`/Receipt 边界 crash injection。
- Host-probe interruption、terminal Receipt、replay rejection 与独立 host-activation authorization。
- 重复 builds 与 supported OS fixtures 上的 deterministic package reproduction。
- 单/三 Adapter provenance、半套 signature 参数拒绝、stale conformance 与
  official/local-untrusted trust classes。
- Archive isolation 与 forbidden active-reference failures。

Verification owner 明确如下：`tests/unit/` 下对应测试负责各 `kit_*` schema/engine contract；
`tests/integration/` 负责 command 与 lifecycle behavior；
`tests/integration/test_kit_repository_canary.py` 负责 exact-copy/source-digest preservation；
`.github/workflows/workflow-ci.yml` 与 `tests/integration/test_workflow_ci_contract.py` 负责 required
lane wiring。平台值与 package selection 继续来自声明式 Adapter/Kit/config data；测试只验证绑定，
不重新定义数据。

现有 95 项 tests 保持 regression gate。CI 时间与 fixture 数量增加，但 core validation 保持
offline，不需要付费 runtime。

## 9. Operational、Performance 与 Cost 影响

- CLI 仍是短生命周期 local/CI process；不运营服务。
- 普通 validation 使用 0 network bytes，不需要外部数据库。
- 生成 packages 与临时 recovery data 增加有上限的 disk usage。
- Native platform probes 与 signature verification 是显式、受 timeout 约束的 subprocesses。
- Performance regression checks 强制 Spec p95 budgets；release runs 记录 p99 与 external
  wall-clock distributions。
- Core V4 operation 的 runtime monetary cost 为 0。三平台 fixture lanes 与 reproducibility
  builds 会增加 CI consumption。
- `dist/` 是可丢弃的生成物；canonical source 与 retained evidence 不作为 build artifact 清理。

不新增 deployment workflow。V4 的“交付”是生成 reviewed local artifacts；发布需要独立授权和
release tooling。

## 10. Security、Privacy 与 Authority 影响

新增或加强的正向控制：

- Exact Plan digest 与 single-use immutable GrantConsumption 防止 replay/scope expansion。
- Write-ahead recovery 与 deterministic Receipt 关闭 process-crash gaps。
- Host reads 与 host mutations 分别 preview 和授权。
- Path 限制在 root；拒绝 traversal、unsafe symlink、device、duplicate target 与 unsafe archive
  member。
- Package provenance 绑定 reviewed source、Adapter subjects、conformance 与 configured trust，
  且不存在 circular hash。
- Reports/events 排除 credentials、prompts、source bodies、private data 与 absolute home paths。

残余风险与缓解：

- Local evidence 可能暴露 managed-file preimages：保持 project-controlled、排除出 packages、
  分享前脱敏。
- Configured authority/signature provider 可能被攻陷：trust roots 与 provider commands 属于配置，
  与 engine code 分开 review，且不能靠字符串自我认证。
- 恶意 higher-precedence Skill 可能 shadow Kit：Doctor/conformance 验证 effective origin/digest，
  不符即 fail closed。
- Crash recovery 可能遇到第三方修改：停止全部 mutation，报告 exact backup、staged 与 conflicting
  target paths 供人工恢复。

产品不要求 PII。Actor IDs 只是 opaque audit claims，不能单独证明真实身份。

## 11. Rollout 与 Rollback

建议 rollout 顺序：

1. 记录必需 ADR，并确认 implementation/test plans。
2. 以 TDD 添加 schemas 与 canonical loaders。
3. 添加 Graph、Catalog、routing 与 coverage validation。
4. 添加 authority、Plan/apply/recover、Doctor 与 operation evidence。
5. 添加 canonical Skills/templates 与三个 Adapter descriptors。
6. 添加 deterministic assembly、conformance、provenance 与 sealing。
7. 添加 V3 migration 与 archive isolation。
8. 只在 isolated fixtures 与 exact temporary repository copy 中 adopt；canary 必须保持 source
   worktree 与根 `AGENTS.md` byte-identical，随后才能生成 reviewed V4 release Candidate。

Rollback 分为三层：

- Failed operation：从 durable journal 与原 preimages recover。
- Adopted project：应用绑定 retained Receipt 的显式 rollback Plan。
- Repository release：通过新的 reviewed commit revert 并保留旧 Kit packages/locks；绝不改写
  evidence 或 Git history。

任何 rollout step 都不会自动 deploy、publish、commit、push、merge 或修改 personal host config。

## 12. ADR 判断

实现前需要三个 ADR，因为这些选择建立长期 authority、安全和 distribution boundary，并存在可信
替代方案：

1. **ADR-0003——Canonical Workflow Kit compilation 与声明式 Adapter boundary。** 选择
   Policy + Graph + Catalog + schemas 为 authority，thin Skills/Adapters 为 projections；而不是
   继续让 handbook 或平台专属 package 成为并列事实源。
2. **ADR-0004——Plan-bound authority、exclusive consumption 与 recoverable mutation。** 选择
   immutable single-use Grants、operation bundles、WAL states 与 deterministic Receipts；而不是
   Prompt confirmation、mutable Grant 或 best-effort file replacement。
3. **ADR-0005——Deterministic multi-subject release provenance。** 选择 assemble → conformance
   → subjects-based provenance → detached signature → seal；而不是嵌入 downstream archive
   digests 或让多个平台 package 共用单 payload claim。

ADR-0001（Manifest/Policy authority）和 ADR-0002（Candidate tree review anchor）仍是有效上游
决策，不被本次替代。

Impact Analysis 结论：只有 ADR-0003 至 ADR-0005 以及 V4 Plan/Test Plan 完成后，才能进入实现。
无需修改 PRD 或 Spec scope。
