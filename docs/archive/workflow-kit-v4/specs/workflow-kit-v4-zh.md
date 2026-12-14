# Agent Engineering Workflow Kit V4——技术规格

> **状态**：已确认——修订后的技术方案已确认
> **负责人**：项目维护者
> **创建日期**：2026-08-11
> **上游 PRD**：[`docs/prd/workflow-kit-v4-zh.md`](../prd/workflow-kit-v4-zh.md)
> **方案门**：本精确中英文 PRD/Spec/Impact 修订已通过独立复审，无 P0/P1/P2 finding，
> 并由 Human owner 于 2026-08-12 重新确认。

## §1 Overview

Workflow Kit V4 把一份平台中立工作流契约编译为可安装的 Project Kit，并正式提供 Codex、
Hermes、OpenClaw 三个平台 Adapter。开发者、Coding Agent、维护者和 CI 通过离线 Python
CLI 调用；三个 Agent Runtime 消费生成的项目指令和薄 Skills，但都不是规则权威来源。

```mermaid
flowchart LR
    M["维护者 / CI"] --> CLI["Workflow Kit CLI"]
    D["开发者"] --> CLI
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

该设计扩展现有纯 Python 标准库验证器，不要求 daemon、数据库、托管控制面或网络连接。
各平台原生命令继续负责执行；Kit CLI 负责安装、验证、路由决定、发行包生成和可移植证据。

## §2 Goals

以下目标派生自 PRD FR-1 至 FR-16 和 Positioning 的 UNDERLYING LOGIC：

1. **三平台一致性**：Codex、Hermes、OpenClaw 在生成正式 V4 包之前，各自通过 100% 必需
   共享生命周期 fixtures 和本平台 smoke suite。
2. **确定性采用**：相同源版本、Adapter、项目快照和选项在 macOS/Linux fixture 上产生
   相同的 `plan`、`init`、`doctor`、`package` 归一化结果和内容摘要。
3. **能力完整覆盖**：每个必需生命周期节点至少映射一个 Catalog Skill、Graph route、
   artifact contract、验证检查，以及三个正式 Adapter 上的支持或安全降级行为。
4. **安全变更**：100% 项目或 host 修改必须先生成 Plan；未知冲突不产生部分写入，所有已应用
   操作都有机器可读 Receipt 或恢复记录。
5. **本地交互性能**：§9 中等 fixture 上 Catalog/route p95 小于 250 ms，plan/Doctor p95
   小于 1 秒。

## §3 Non-Goals

本章只落实 PRD §10 和 Positioning ANTI-POSITIONING，不扩张范围：

- **不建设通用 Agent Runtime 或调度器**：Codex、Hermes、OpenClaw 负责 turn 和工具执行；
  V4 只交付工作流契约和路由决定。
- **不建设持久化分布式 Graph executor**：本期采用流程只需要本地合法转换验证。
- **不正式支持第四个平台**：其他平台可实现公开 Adapter 契约，但不是 V4.0 发行门。
- **不替代 IDE、聊天、任务管理或版本控制产品**：CLI 和项目文件只与其集成。
- **不自动执行不可逆动作**：Commit、Push、Merge、Deploy、Release 发布、外部消息和 host
  配置修改都保留独立授权边界。
- **不建设中央遥测服务**：结构化事件默认保留本地，只有项目显式配置才允许 Adapter 导出。
- **不重写历史证据**：迁移不得生成或修改 V3 Candidate、Review、Receipt、Incident、Retro。

## §4 Architecture

### 4.1 组件与数据流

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

Canonical sources 由人编写和版本化，生成物不得反向成为编译输入。Loader 遇到未知 schema
major、越界路径、重复 ID、错误摘要或跨源版本不兼容时 fail closed。

### 4.2 模块边界

| 模块 | 职责 | 拥有的数据 |
|---|---|---|
| `core/kit_manifest.py` | 加载并验证 Kit Bundle 及版本绑定 | 不可变 Kit model |
| `core/skill_catalog.py` | 加载 Skills、验证依赖、建立能力索引 | Catalog model、依赖图 |
| `core/workflow_graph.py` | 验证节点/转换、解析下一能力 | Graph model；不保存会话状态 |
| `core/adapter_contract.py` | 验证 Adapter 能力并渲染映射 | Adapter model、render context |
| `core/kit_authority.py` | 验证 Plan-bound Grant 和 bootstrap owner 建立 | AuthorityGrant、消费状态 |
| `core/kit_planner.py` | 对比期望/现状并原子应用或恢复 | Plan、backup map、Receipt |
| `core/kit_doctor.py` | 完整性、兼容、漂移和 smoke 检查 | Doctor report |
| `core/kit_packaging.py` | 生成可重现平台目录和 archive | Package manifest、checksums |
| `core/kit_provenance.py` | 把 conformance/release provenance 绑定到精确源码和 package digest | Conformance、provenance models |
| `core/kit_archive.py` | 审计旧手册隔离、successor mapping 和活动引用 | Archive map、audit report |
| `core/kit_migration_v4.py` | 转换 V3 bindings 且不修改历史证据 | Migration plan/report |
| `core/kit_events.py` | 验证并追加隐私安全 JSONL 事件 | 本地事件记录 |
| 现有 `core/workflow_*` | Tier、Manifest、Candidate、Review、Receipt | 现有生命周期记录 |

所有新模块把路径、policy values、platform IDs、阈值和 clock 作为参数接收。平台名和路径映射
属于 Adapter descriptor，不以 `if platform == ...` 分支写入业务核心。

### 4.3 Canonical 与生成目录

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
dist/                         # 生成物，永远不是权威来源
```

采用后的项目只接收选中的受管文件：

```text
AGENTS.md                     # 有边界的生成/合并工作流入口块
.agents/skills/<skill-id>/... # 三平台共享项目 Skill payload
.workflow/
  manifest.json
  kit-lock.json
  graph.json
  catalog.json
  adapters/<platform>.json
  authority/grants/           # immutable accepted AuthorityGrant copies
  authority/consumptions/     # 每个 Grant 一个 exclusive immutable reservation
  events/events.jsonl
  receipts/
  evidence/host-probes/       # requests、脱敏 reports、read-only operation journals
  recovery/<operation-id>/    # write-ahead journal、staged files、preimages
```

显式 managed block 之外的项目内容不被修改。

### 4.4 Adapter 契约

三套 Adapter 从相同 Catalog 渲染，并以 `.agents/skills` 作为可移植项目 Skill payload：

| Adapter | 原生项目入口 | 与 V4 有关的实际优先级 | Host activation |
|---|---|---|---|
| Codex | 根/子目录 `AGENTS.md` | Descriptor 枚举全部被发现的 project/personal Skill roots；无法证明 effective origin 的重复 ID 一律阻断 | Project mode 无需 |
| Hermes | `AGENTS.md` 或与更高优先级已有 `.hermes.md` 合并 | Hermes local Skills 覆盖 `external_dirs`；writable external Skill 可被 `skill_manage` 修改，因此必须探测 origin/digest 并对 Kit Skills 使用只读策略 | 独立 Plan 调用原生 `hermes config get/set skills.external_dirs` 并验证 round trip，不直接编辑 YAML |
| OpenClaw | Workspace `AGENTS.md` | `<workspace>/skills` 覆盖 `<workspace>/.agents/skills`；其余 roots/collision 行为由 Descriptor 声明 | workspace 不同时，单独预览并安装/复制到指定 workspace |

Descriptor 声明 `entry_files`、ordered `skill_roots`、`precedence`、`duplicate_policy`、
`resolved_origin_probe`、`mutation_policy`、`runtime_probe`、`activation_mode`、
`invocation_syntax`、`authority_mapping`、`unsupported_capabilities`、
`safe_degradation`、`minimum_version` 和 template digests。能力值仅允许 `native`、
`mapped`、`human_required`、`unsupported`；必需能力为 `unsupported` 时阻断正式发行。
重复 ID、意外高优先级 origin、可写 managed Skill 或未验证 runtime version 都阻断 Doctor
和 conformance。

### 4.5 Plan、应用与恢复

```mermaid
stateDiagram-v2
    [*] --> Planned: 生成 plan
    Planned --> Blocked: 冲突 / 不兼容 / 不安全路径
    Planned --> Claimed: durable bundle + exclusive Grant reservation
    Claimed --> Prepared: reconciled journal + unchanged preimages
    Claimed --> Recovering: reconciliation / validation 失败
    Prepared --> Applying: 开始 target WAL
    Prepared --> Recovering: 写入前显式 abort
    Applying --> Finalizing: 全部写入 + Doctor 通过
    Finalizing --> Applied: durable Receipt 后写 terminal journal
    Applying --> Recovering: 写入或验证失败
    Finalizing --> Recovering: finalization 验证失败
    Recovering --> Recovered: 恢复 managed preimages
    Applied --> RolledBack: 显式 rollback Receipt
    Blocked --> [*]
    Recovered --> [*]
    RolledBack --> [*]
```

Planner 归一化路径并计算现状/期望摘要，把操作分类为 `create`、`update-managed`、
`merge-managed-block`、`keep`、`conflict` 或 `host-activation`。没有 Kit marker 的合法用户
`AGENTS.md` 追加一个 managed block；与 Lock digest 一致的 block 可更新；marker 损坏、block
被用户修改、重复 block 或结构歧义全部判 conflict。

Apply 要求保存 Plan、适用且不可变的 AuthorityGrant 和未变化的 preimages。首次 target 写入前，
系统在 `.workflow/recovery/<operation-id>/` materialize 并 fsync recovery bundle，其中包含不可变
Plan/Grant copies、content-addressed preimages、desired staged files 和 bundle digest。随后以
exclusive create 建立并 fsync 唯一且不可变的
`authority/consumptions/<grant-id>.json` reservation，绑定 bundle、Grant、Plan 和 operation ID，
再原子写入/fsync `CLAIMED` journal state。已有 reservation 阻断 replay，但允许同一 operation
reconciliation/recovery。若 reservation 已 durable 而 `CLAIMED` 尚未写入即崩溃，
`recover --operation-id` 从 reservation 和已验证 bundle 重建并 fsync `CLAIMED`。Doctor 只报告
和阻断，绝不写 recovery state。没有 reservation 的 bundle 未产生 project
mutation；retention cleanup 只有重新确认不存在 matching consumption 或 target mutation 后才可
丢弃并报告它。

系统重新验证全部 preimages 后记录 `PREPARED`，之后才允许 target mutation；每次 state
transition 都 atomic 且 fsynced。

随后记录 `APPLYING`。每次 replace 前，journal 先追加并 fsync `PENDING` 条目，包含 target、
preimage digest、desired digest；replace 和 target/directory fsync 后再追加/fsync `DONE`。
Recovery 检查全部 `PENDING/DONE`：current digest 等于 desired 时恢复 preimage；等于 preimage
时 no-op；出现第三种 digest 时产生 E_RECOVERY conflict 和人工恢复路径。这样同时覆盖 replace
前后两个 crash boundary。

全部非 Lock targets 完成后，Doctor 使用 staged Lock 验证 desired state；通过后才把
`kit-lock.json` 作为最后 managed target 晋升，journal 随即进入 `FINALIZING`。Receipt ID 由
operation ID、Plan digest 和 GrantConsumption digest 确定性派生；绑定 Grant/consumption 的
Receipt 通过 exclusive create 写入并 fsync。只有 exact Receipt durable 后，journal 才进入
terminal `APPLIED`。

重启后 Doctor 和除 `recover` 外的所有 mutation command 同时扫描 consumption records 以及
`CLAIMED`、`PREPARED`、`APPLYING`、`FINALIZING`、`RECOVERING` journals 并阻断新操作。
Doctor 严格只读；显式 `recover` 在存在 reservation 但无 journal 时重建 `CLAIMED`；
`CLAIMED/PREPARED` 尚未写 target 时，只能通过验证并产生
terminal Recovery Receipt 来释放；`APPLYING` 依据 `PENDING/DONE` 逆序恢复；`FINALIZING`
幂等地 exclusive-create 或验证确定性 Receipt；Receipt 已 durable 而 journal 未 terminal 时推进
到 `APPLIED`。Recovery 验证 preimage digest 并记录 `RECOVERED`。因此每个 consumed Grant 即使
跨越 operation 首尾崩溃窗口，也恰有一个 terminal OperationReceipt。Policy 配置
applied/recovered journal 保留数量；active 或 failed recovery 数据绝不自动删除。

### 4.6 部署拓扑

- Engine/CLI 是开发机或 CI 上短生命周期 Python 3.9+ 单进程。
- Canonical files 和项目状态是普通 Git 文件。
- `.workflow` 保存本地 operation evidence；Candidate evidence 继续使用现有
  `.git/workflow-evidence` 边界。
- 无数据库、容器、server、后台 worker 或网络依赖。
- `package` 只生成本地确定性 archive/report，不具备发布权限。

## §5 Data Model

### 5.1 Kit Manifest

| 字段 | 类型 | 约束 |
|---|---|---|
| `schema_version` | string | 仅支持已知 major |
| `kit_version` | semver string | 精确发行身份 |
| `workflow_policy` | object | 相对路径、版本、SHA-256 |
| `workflow_graph` | object | 相对路径、版本、SHA-256 |
| `skill_catalog` | object | 相对路径、版本、SHA-256 |
| `schemas` | array | 稳定 ID、相对路径、版本、SHA-256 |
| `adapters` | array | Adapter ID、descriptor path、兼容范围 |
| `templates` | array | 稳定 ID、相对路径、merge strategy、SHA-256 |
| `translations` | array | Artifact ID + 显式 language-to-path mapping；禁止靠 suffix 猜测 |
| `archive_map` | object | 旧资料隔离规则的路径、版本、SHA-256 |
| `authority_providers` | array | Provider ID 和可证明的 operation；不含凭证 |
| `observation_sinks` | array | 可绑定 Plan 的 path、event allowlist、event-schema digest、append-only mode、有效 Policy version/digest 及 Policy 解析后的最大记录数 |
| `release_validation_reason_order` | object | Canonical eligibility-reason ordering 数据的相对 path、version 与 SHA-256 |
| `compatibility` | object | Python 和 workflow version 范围 |

### 5.2 Skill Catalog entry

| 字段 | 类型 | 约束 |
|---|---|---|
| `id`, `version` | string | 唯一 ID、semver |
| `description` | string | 有边界的发现文本 |
| `triggers` | array | Task kind 或显式 invocation name |
| `required_tier` | string/range | Policy-known Tier/minimum expression；无默认值 |
| `upstream_states` | array | 允许调用的 Graph states；非空 |
| `input_artifacts`, `output_artifacts` | array | 已注册 schema IDs |
| `required_roles` | array | Policy-known roles |
| `depends_on` | array | Skill ID + compatible version range |
| `graph_nodes` | array | 已存在 Graph node IDs |
| `evidence_types` | array | 已注册 evidence contracts |
| `entry_path` | string | 项目相对 canonical `SKILL.md` |
| `invocation` | object | 稳定 command/Skill name、argument schema、平台中立入口 |
| `validation` | array | Validator IDs 和成功 predicates |
| `success_state` | string | 已注册 Graph state |
| `failure_states` | object | reason code 到 registered state 的映射，含 blocked |
| `compatibility` | object | Kit/Policy/Graph/Schema/Adapter version ranges |
| `platform_overlays` | object | 仅 Adapter 拥有的可选 metadata |

以上字段全部由 `skill-catalog.schema.json` 强制，行为字段没有隐式默认值。依赖环、重复 ID、
缺失 schema、未知角色和不可达必需节点都是错误。新增可选 metadata 升 Catalog minor；修改
invocation、validation、state 或 compatibility 语义必须升 major 并提供 migration rule。

### 5.3 Workflow Graph

Graph 包含版本化 `nodes/transitions`。Node 声明 ID、capability、required artifacts、role、
terminal；Transition 声明 source/target、predicate IDs、evidence requirements、human Gate、
maximum loop count、failure target。Graph 保存规则值和连接，Python 只保存通用 evaluator。

不可变 `RouteContext` 包含 task ID、Tier、当前 node、available artifacts、evidence IDs、
actor role、adapter capabilities、loop counters。`RouteDecision` 返回 allowed、selected Skill
IDs、next node、reason code、unmet conditions、graph/catalog digests，不修改项目状态。

### 5.4 Adapter descriptor 与 capability matrix

Descriptor 保存 adapter/schema versions、最低 runtime version、ordered Skill roots/precedence、
duplicate/mutation policies、resolved-origin/runtime probes、project/host target templates、
managed-block markers、capability states、invocation syntax、native activation command templates、
smoke fixture IDs、source digests。环境路径和 Profile IDs 不进入版本库，由调用者向
Plan/HostProbe 提供，并在共享报告中脱敏或项目相对化。

### 5.5 Operation、authority 与 release records

- `KitPlan`：operation ID/kind、源/目标版本、Adapter、targets、preimage/desired digests、
  action、conflicts、authority class、plan digest。Mutating Plan 还绑定每个 authorized
  `observation_sink`；sink 是 evidence output，不是 managed target，也没有 desired digest。
- `KitLock`：安装版本/摘要、Adapter、managed files/blocks、project overrides、compatibility、
  last Receipt ID。
- `OperationReceipt`：deterministic Receipt ID、plan digest、Grant ID/digest、GrantConsumption
  digest、result、applied operations、backup journal digest、Doctor report ID、recovery state、
  timestamps。
- `KitEvent`：PRD §12 事件名和公共字段；metadata 必须通过 event-specific allowlist。
- `PackageReport`：contract/schema version、确定性 `attempt_id`、唯一 `report_id`、operation、
  normalized-request digest、固定 input-presence/input-digest maps、排序后的 Adapter IDs、primary
  result/reason、确定性 event fact、artifact/trust facts、release-Gate inputs/results、
  `artifact_complete` 与 `report_content_digest`；后者按
  `sha256(canonical_json(PackageReport excluding report_content_digest))` 计算；不含 volatile event envelope、persistence
  result 或 official-release eligibility。
- `ReportPersistenceResult`：schema/attempt/report IDs、nullable expected/observed report/event
  digests、persistence state、observation result/error、verified time、可选 evidence-conflict facts，
  以及排除自身字段计算的 `persistence_result_digest`。它不含 trust、official flag 或 release
  validation，严格位于 validation 上游。
- `ReleaseValidationResult`：schema/validation ID/time、subject kind/operation/attempt/report IDs、
  `valid|invalid|unknown` validation status、official-eligibility boolean、validation error、规范
  排序的 eligibility reasons、reason-order version/digest、observed evidence/Gate bindings，以及排除
  自身字段计算的 `validation_result_digest`。它消费 persistence-result digest；persistence record
  不反向引用。
- `PackageOccurrenceRecord`：§5.7 package-report publication protocol 的不可变 fixed-slot record。
- `AuthorityGrant`：schema/grant ID、plan digest、operation kind、exact target scope、role、
  actor claim、authority provider、issued/expiry time、provider attestation、single-use flag、
  grant digest；不含 credential/Prompt。Grant 是不可变事实，不包含未来 Receipt ID，也不原地标记
  consumed。
- `GrantConsumption`：Grant ID/digest、Plan digest、operation ID、operation bundle path/digest、
  reservation time、provider ID；通过 exclusive create 只建立一次，不可变，不含 Receipt ID，
  即使 execution 崩溃仍保留 Grant reservation。
- `HostProbeRequest`：Adapter/descriptor digests、exact host read roots、允许的只读 native
  commands/fields、redaction policy、requester context、deterministic request digest。
- `HostProbeReport`：HostProbeRequest digest、Kit/Adapter/descriptor/runtime versions/digests、
  显式授权 roots、effective
  Skill origins/precedence、duplicates、mutation permissions、activation state、redacted findings、
  generated time、report digest。
- `PackagePayloadManifest`：seal 前确定性 payload member digests、Adapter/Kit/source digests、
  normalized archive settings、payload digest；不含 conformance、provenance、signature 或
  archive digest。
- `PackageSetRequest`：schema version 与按 Adapter ID 排序的非空 `subjects[]`；每个 subject
  恰含一个 Adapter ID、payload directory、PackagePayloadManifest path 与非空
  ConformanceReport path list。Paths 是 request inputs；派生 provenance 只保留验证后的 digests。
- `ConformanceReport`：Kit manifest、source tree、Adapter descriptor、fixture set、platform
  runtime、payload digest；per-fixture results、event-sequence digest、generation time、
  outcome、report digest。
- `ProvenanceStatement`：source repo/commit/tree、Candidate/Commit Receipt IDs，以及按 Adapter
  ID 排序的非空 `subjects[]`；每个 subject 含 Adapter ID、`payload_digest` 与排序后的
  ConformanceReport digests；另含 builder identity claim、build command、trust class、
  signer/verifier identity；不包含自身 signature 或最终 archive digest。
- `ArchiveMap`：legacy path/root、successor、isolation mode、notice template、allowed historical
  referrers、forbidden active referrers、version、digest。

Plan 遵循 §4.5 状态机。Fresh-project Plan 声明 bootstrap owner，只能由 Kit 配置的 bootstrap
provider 授权；消费后的 Grant 建立初始 Manifest actor mapping。已采用项目的 Grant role/actor
必须匹配 active Manifest。Host activation 永远要求 scope 精确的 human-owner Grant；Plan
digest 本身不是批准。

必需的本地 interactive provider 直接从 controlling TTY 读取 challenge，展示 operation、targets、
digests，拒绝 piped stdin，并把确认 challenge 绑定进 Grant。CI/平台可使用配置的 signed
attestation verifier。Core 证明 attestation binding/provider policy，不证明配置的信任 provider
背后的真实世界身份。

Staged-state Doctor 成功后才替换 Lock；Receipt/Event、接受的 Grant copies 与 GrantConsumption
records 都 append-only。Grant single-use 由 exclusive consumption record 强制，而不是修改 Grant。
V3 evidence 只按 digest 引用，不导入 V4 可变记录。

### 5.6 存储与一致性

除 JSONL events 和 Markdown Skills 外均使用 UTF-8 canonical JSON：key 按字典序、LF、无
无意义空白、Unicode NFC、末尾 newline。SHA-256 绑定 canonical bytes。

每个 result 分为 `deterministic_payload` 和 `audit_envelope`。Digest 只覆盖 deterministic
payload：项目相对归一化 paths、source/preimage/desired digests、decisions、sorted operations、
versioned contracts。`event_id`、random nonce、`occurred_at`、`issued_at`、`expires_at`、host
absolute paths、Receipt correlation IDs 属于 volatile audit fields，不进入确定性 package/result
digest。Plan ID 从 deterministic Plan digest 派生；AuthorityGrant digest 覆盖 Plan digest 和自身
audit/attestation 字段。

ZIP member paths 按 NFC/字典序排序，timestamp 固定 `1980-01-01T00:00:00Z`，文件 mode `0644`、
目录 `0755`、文本 LF，compression method/level 由 Kit Manifest 固定。跨文件操作使用 §4.5
write-ahead journal 和逐文件原子 replace，不宣称 filesystem-wide atomicity。

### 5.7 Package occurrence、observation 与 recovery

`attempt_id = sha256(canonical_json(attempt_projection))`。版本化 projection 固定包含
contract/schema version、operation、normalized-request digest、排序后的 Adapter IDs，以及
source、payload manifest、package set、conformance、provenance、signature、trust root 的
`input_presence/input_digests`。可读但语义无效的输入使用 raw snapshot digest；不可读输入为
presence false/digest null。每次 execution 有唯一 `report_id/event_id`；retry 可共享 attempt ID，
但不共享 occurrence。

Output-filesystem no-clobber capability 属于 eligibility。Primary work 前，每次 invocation 都在
实际显式 output 的 occurrence 内验证同目录 hard-link publication、`EEXIST` no-clobber、byte/
digest stability 与 directory fsync。不支持、cross-device、cleanup 或 durability 失败是
pre-eligibility `E_PLATFORM/E_WRITE`，只返回标准 CLI failure envelope。确定性的
`capability-proof.json` 只含 schema/primitive/probe-suite versions、非敏感 filesystem-identity
digest、required semantics、`verified` 与排除自身字段计算的 content digest。每次调用重新 probe；
existing exact proof 幂等复用，不同 proof 为 `E_CONFLICT`。Raw probe artifacts 只在显式
occurrence output 内，排除于全部产品 digest；eligibility 前只能清理本进程按 owner/digest 精确
创建的 artifact。

每个 occurrence 使用 immutable no-clobber files：先在同目录写入并 fsync unique owner temp，再
用 `os.link` 原子发布 fixed final path；existing exact digest 幂等成功，其他 digest 为
`E_CONFLICT`，没有 replace fallback。固定 journal slots：

1. `journal/000-disposition.json`：完整 `claimed` record（request/input snapshots、attempt/report/
   owner IDs、原 event ID/claim time、artifact paths、capability proof），或完整 `abandoned`
   record；两个 variant 竞争同一 CAS slot。
2. `journal/010-primary.json`：terminal primary result/reason 与 artifact、trust、Gate fact digests。
3. `journal/020-prepared.json`：已 fsync 的 immutable `report.json` 与原 `event.json` bytes 的
   exact digests 及 owner-staging names。
4. `journal/030-published.json`：两个 final 文件和所需 directories durable 后的 exact digests。

每个 record 绑定前一 record digest，且
`record_digest = sha256(canonical_json(record excluding record_digest))`。Records 必须连续且
通过 Schema；缺失 suffix 是 incomplete，不是 tamper；reorder、fork、duplicate、slot 跳跃或
digest mismatch 为 conflict。Abandoned variant 禁止后续 slots，不生成 PackageReport 或原 event。

Disposition temp 已 fsync 但尚未 link 到 slot 000 时，只是 inert pre-eligibility scratch，不是
journal、authority、staged product content 或 evidence，也不能被 ordinary recovery 接管。
Abandonment 要求不存在 final disposition、later slot、report/event 或 primary artifact；foreign/
aborted disposition temp 不阻断 abandoned CAS，也不被删除。随后 claimed link 的 loser 看到
abandoned slot 后返回 `E_CONFLICT`。只有创建进程可删除 owner/digest 精确匹配的 temp；cleanup
失败仍是 pre-eligibility `E_WRITE`。

上述每个 Schema 均版本化并拒绝 unknown major。含 content/record digest 的 contract 验证指定
digest projection；全部 public record 验证 required/nullable fields、enums 与 cross-record bindings。

原 package command 在 claimed disposition durable 后进入 eligibility；ordinary recovery 在既有
claim 完整验证后进入；abandonment 在 abandoned variant durable 后进入。只有原命令拥有原 journal
facts。Recovery 可依据唯一可证明的 snapshots/durable artifacts 幂等补全原 slots/files，但不能
改写原 result；其自身 event 只在 response 或另行授权 sink。并发 publisher 只有一个赢家，loser
只能接受 exact digest，否则 `E_CONFLICT`，绝不覆盖。

原 `report.json/event.json` 排除于 deterministic archive/provenance digests。Official validator
重新读取两者、完整 claimed-to-published chain、当前 filesystem identity、trust、source、
conformance、provenance Gates 与所需 observation evidence。`assemble` 永不 official；
`seal/seal_all` 仅在 primary success、artifact complete、trust verified、全部 Gates、exact durable
report/event 及 observation success 同时成立时 eligible。最终 release decision 若持久化则使用
独立 Candidate/Receipt/evidence contract，不允许自证。

`ReportPersistenceResult` state semantics 由 JSON Schema 与注册的
`package-evidence-bindings-v1` semantic validator 共同强制：

- `persisted`：四个 expected/observed digest 非空且对应相等；observation success、error null。
- `abandoned`：四个 digest 全 null；observation=`not_applicable`、error null。
- `absent`：两个 observed digest 都为 null；仅当合法 PREPARED 存在时 expected pair 都非空，
  否则都为 null；observation failed，错误为 `E_WRITE|E_RECOVERY`。
- `unknown`：每个 digest pair 按已验证事实全有或全空；observation failed，错误为
  `E_WRITE|E_VERIFY|E_RECOVERY`。
- `conflict`：observation failed/E_CONFLICT，且可比较 digest 不同，或
  `evidence_conflict=true` 并绑定非空 `conflict_facts_digest`。Conflict facts 只覆盖 PREPARED
  owner-scoped report/event staging paths 与固定 final paths；probe remnants、pre-link disposition
  temps 及其他 inert scratch 排除。

JSON Schema 强制 types、nullability、enums 与可表达 conditionals；
`package-evidence-bindings-v1` 强制 equality/mismatch、pair completeness、slot continuity、subject
identity 与单向 persistence-to-validation binding。`validate-sources` 及全部 package API 调用它；
unknown validator version fail closed。

Release validation 具有显式 subject。`package_occurrence` 的 operation 为
`assemble|seal|seal_all`，IDs 必须匹配 PackageReport、claimed disposition 与 persistence result；
`abandoned_occurrence` 的 operation 为 `abandoned`，匹配 abandoned disposition/persistence IDs，
且没有 report。Recovery invocation identity 只在外层 CLI envelope；ordinary recovery 验证原
package subject，因此补齐后的原 seal 可变为 official；abandon 恒不 official。

RVR `bindings` object 固定包含 nullable persistence-result、report、event、capability-proof、
disposition、primary、prepared、published、source、Kit、conformance、provenance、signature、
trust-root 与每个 required-observation digest。Missing/not-applicable fact 显式为 null，不省略。
Semantic validator 对磁盘输入核验。Conflict-facts digest 对仅含允许 observed publication/content/
path facts 的版本化 canonical projection 求摘要，并排除自身 digest。

Validation status 与 official eligibility 独立。Invalid/unknown 必然 non-official；valid 也可
non-official，包括 assemble、local-untrusted seal 与 abandoned subject。全部适用 eligibility
reasons 按 Kit-bound versioned reason-order 数据排序且只出现一次。Unknown validation 必含
`VALIDATION_UNKNOWN`；invalid 必含 `VALIDATION_INVALID`，binding failure 还含
`EVIDENCE_BINDING_INVALID`；valid 禁止这些原因。Official true 要求 valid 和空 reasons；official
false 要求非空 reasons。Engine 不使用 JSON Schema enum 书写顺序作为 authority。

## §6 API Surface

公共入口是 `python3 scripts/manage_workflow_kit.py`。所有命令支持 `--project-root`、
`--format text|json` 和 §7 稳定退出分类。JSON 包含 `schema_version`、`command`、`result`、
`reason_code`、始终存在且按顺序排列的 `events[]` 和命令数据；pre-eligibility failure 固定返回
`events: []`。破坏 JSON/CLI 契约需升 Kit major；新增字段升 minor。

### 6.1 采用 API

| 命令 | 请求契约 | 响应契约 | 权限 | 错误 |
|---|---|---|---|---|
| `plan init --adapter <id> [--source <dir>]` | 已安装 Adapter | project-only `KitPlan`；fresh-project Plan 含 bootstrap-owner claim，并声明是否需要 host activation | 仅读项目，不读取 host state | E_INPUT, E_SCHEMA, E_PATH, E_CONFLICT, E_COMPAT |
| `authorize --plan <file> --provider <id> --role <role> --actor-id <id>` | Plan 通过验证；provider 可证明该 operation/role | 绑定 exact Plan/scope 的 single-use `AuthorityGrant` | Provider 证明确认；CLI arguments 本身不够 | E_AUTHORITY, E_EXPIRED, E_ATTESTATION |
| `apply --plan <file> --grant <file>` | Plan/Grant/preimages/sources 匹配且无 active recovery | `OperationReceipt` + staged/final Doctor reports | exact unexpired Grant；project/host 分别授权 | E_STALE_PLAN, E_AUTHORITY, E_WRITE, E_VERIFY, E_RECOVERY, E_PLATFORM |
| `plan probe-host --adapter <id> --host-target <path>` | Descriptor 可在不读取 host 的情况下解析允许的 read roots/commands | 确定性、只读 `HostProbeRequest` Plan | 仅读 project/source | E_PATH, E_PLATFORM, E_SCHEMA |
| `probe-host --plan <file> --grant <file>` | active project Manifest/evidence root 已存在；Grant operation 为 `host-probe` 且绑定 HostProbeRequest digest | 脱敏 `HostProbeReport` + terminal `OperationReceipt` | exact read-only host-probe Grant；只写 project evidence，绝不写 host | E_AUTHORITY, E_PATH, E_PLATFORM, E_INTEGRITY, E_WRITE, E_RECOVERY |
| `plan activate-host --adapter <id> --host-report <file>` | 适用 Report 提供 current values/origins；project Kit 提供 desired values | 绑定 old/desired value、exact native command、paths 和 recovery command 的 host-activation Plan | 仅读 project 与 Report | E_STALE_REPORT, E_CONFLICT, E_PLATFORM, E_PATH |
| `doctor [--adapter <id>] [--strict] [--host-report <file>]` | 已采用 Kit/待测 package；report 匹配 adapter/digests/freshness policy | 有序 checks/remediation；不读 host | 项目只读 | E_SCHEMA, E_INTEGRITY, E_COMPAT, E_DRIFT, E_PLATFORM |
| `plan rollback --receipt <file>` | 可恢复 Receipt/journal 存在 | Rollback `KitPlan`；不写入 | 读项目 recovery state | E_NOT_FOUND, E_CONFLICT, E_RECOVERY |
| `recover --operation-id <id>` | 存在 incomplete journal，或存在 immutable GrantConsumption + verified recovery/evidence bundle 但 journal 缺失 | 必要时重建 `CLAIMED`，再产生 terminal Recovery Receipt + Doctor report | 仅限 reserved operation 与原授权 scope/preimages | E_NOT_FOUND, E_INTEGRITY, E_RECOVERY, E_VERIFY |

先用 project-only `plan init → authorize → apply` 建立 active Manifest 和 `.workflow` evidence
root；之后 Host bootstrap 的固定顺序是 `plan probe-host → authorize → probe-host → plan
activate-host → authorize → apply`，因此读取 host state 和修改 host state 不存在授权循环。Hermes config 或
OpenClaw external workspace 修改必须作为独立 `host-activation` Plan，并要求独立 human-owner
Grant。Hermes activation 使用 Descriptor 声明的原生 `hermes config get/set`，保存 resolved
old value、验证 set/get round trip，失败时恢复旧值。如果 runtime 无法安全 round-trip list
value，Adapter 只生成 `human_required` 指令，直到新 HostProbeReport 验证成功前不得声称已激活。

`probe-host` 在首次 host read 前消费 single-use Grant：使用与 §4.5 相同的 durable bundle、
exclusive GrantConsumption、`CLAIMED`、deterministic Receipt 与 restart-reconciliation rules，
journal/report 位于 `.workflow/evidence/host-probes/`。它绝不修改 host config。成功返回 report
与 Receipt；中断由 `recover` 关闭并产生 interrupted terminal Receipt，重试必须重新 Plan 并授权
新的 Grant。

### 6.2 Catalog 与 routing API

| 命令 | 请求契约 | 响应契约 | 权限 | 错误 |
|---|---|---|---|---|
| `catalog list [--capability <id>] [--adapter <id>]` | 注册过滤条件 | 排序 Skill summaries + source digest | 只读 | E_INPUT, E_SCHEMA, E_DEPENDENCY |
| `catalog show --skill <id>` | 已存在 Skill ID | 完整声明契约，不返回 Skill body | 只读 | E_NOT_FOUND, E_SCHEMA |
| `route --context <json> --adapter <id>` | 合法 `RouteContext` 和兼容 sources | 单个确定性 `RouteDecision` | 只读，不调用 Skill | E_STATE, E_GATE, E_CAPABILITY, E_LOOP, E_COMPAT |
| `coverage [--adapter <id>|--all]` | Canonical sources | 生命周期到 Skill/schema/test/platform matrix | 只读 | E_COVERAGE, E_CAPABILITY, E_SCHEMA |

### 6.3 Upgrade 与 migration API

| 命令 | 请求契约 | 响应契约 | 权限 | 错误 |
|---|---|---|---|---|
| `plan upgrade --source <dir> --adapter <id>` | 现有 Lock + 目标 Kit | Upgrade plan + compatibility report | 只读 | E_COMPAT, E_CONFLICT, E_INTEGRITY |
| `plan migrate-v3 --adapter <id>` | V3 项目，可有/无 active Manifest | Migration plan + unresolved items | 只读 | E_AMBIGUOUS, E_SCHEMA, E_CONFLICT |
| `apply --plan <file> --grant <file>` | Upgrade/migration Plan + matching Grant | Receipt、新 Lock、Doctor report | exact-plan Grant | 同 §6.1 |

Migration 把历史记录作为不可变外部引用。无法判断的 approval、candidate、actor、project
override 阻断 Apply，直到显式决策并重新 Plan。

### 6.4 Maintainer 与 distribution API

| 命令 | 请求契约 | 响应契约 | 权限 | 错误 |
|---|---|---|---|---|
| `validate-sources` | Canonical repo tree | Schema/digest/dependency/graph/coverage report | 只读 | E_SCHEMA, E_INTEGRITY, E_DEPENDENCY, E_COVERAGE |
| `package assemble --adapter <id> --output <dir>` | canonical sources、archive audit、coverage、output capability 与 claimed occurrence 通过 | 确定性 payload + PackageReport、原 package event、persistence result、永不 official 的 release-validation result | 只写显式 output 及其 occurrence | E_SCHEMA, E_COVERAGE, E_ARCHIVE, E_PATH, E_PLATFORM, E_CONFLICT, E_WRITE |
| `conformance --adapter <id> --fixtures <dir> --host-report <file> --payload-manifest <file>` | 官方 descriptor、exact fixtures/report 与未 seal payload digest | 绑定 `payload_digest` 的 digested `ConformanceReport` + fixture/event results | 仅 fixture 写入 | E_PLATFORM, E_CAPABILITY, E_VERIFY |
| `archive-audit [--strict]` | ArchiveMap + repo tree | active/historical references、missing notices、forbidden authorities | 只读 | E_ARCHIVE, E_DRIFT, E_NOT_FOUND |
| `plan archive-v3` | 合法 ArchiveMap schema + 当前 repo snapshot | 更新 isolation map、active indexes、migration notices 的 Plan；不删除历史 | 只读 | E_ARCHIVE, E_CONFLICT, E_PATH |
| `provenance create --package-set <file> --candidate <file> --receipt <file> --output <file>` | PackageSetRequest 有一个或多个 unique Adapters；全部 payload/report digests 属于同一 clean source tree | 含每个 Adapter sorted subject 的 unsigned `ProvenanceStatement`；不含 archive digest | 写显式 statement file | E_PROVENANCE, E_VERIFY, E_PATH, E_SCHEMA |
| `provenance verify --statement <file> --signature <file> --trust-root <file>` | configured verifier/trust root 与 detached signature 可用 | verification result + signer/trust class | 只读 | E_PROVENANCE, E_VERIFY, E_ATTESTATION |
| `package seal --payload <dir> --conformance-report <file>... --provenance <file> [--signature <file> --trust-root <file>] --output <dir>` | 完整 cardinality、paired attestation、digest graph、output capability 与 claimed occurrence 通过 | sealed ZIP/checksum + immutable PackageReport/event、persistence result 与外部推导的 release validation | 只写显式 output 及其 occurrence | E_INPUT, E_SCHEMA, E_COVERAGE, E_VERIFY, E_PROVENANCE, E_ATTESTATION, E_PATH, E_PLATFORM, E_CONFLICT, E_WRITE |
| `package seal --all --package-set <file> --provenance <file> [--signature <file> --trust-root <file>] --output <dir>` | 恰含 Codex、Hermes、OpenClaw subjects；与单包 seal 使用同一检查和 occurrence protocol | 三个 sealed packages/matrix + 相同 detached report/event/validation contracts | 同单包 seal | E_INPUT, E_SCHEMA, E_COVERAGE, E_VERIFY, E_PROVENANCE, E_ATTESTATION, E_PATH, E_PLATFORM, E_CONFLICT, E_WRITE |
| `package report-recover --output <dir> --attempt-id <id> --report-id <id> [--abandon-unclaimed]` | IDs 是显式 output 下安全 path segments；actual-filesystem proof 通过；普通恢复验证 claimed disposition，abandon 要求无 disposition 或原/staged artifact | 可空 `original_package_report`、`ReportPersistenceResult`、外部 release validation，以及 eligibility 后一个 recovery response event；abandon 不返回原 report 且不建后续 slots | 只能补全所选 occurrence 的原 report/event/journal，或原子 abandon unclaimed occurrence；不写 archive、canonical、project 或 host | E_NOT_FOUND, E_SCHEMA, E_PATH, E_PLATFORM, E_CONFLICT, E_WRITE, E_VERIFY, E_PROVENANCE, E_RECOVERY |

对一个或多个 Adapter，无循环 release graph 固定为：assemble payloads →
conformance(each `payload_digest`) → provenance(`subjects[]`) → detached signature → seal
archives → detached archive digests。Payload digest 不含 reports/provenance；每个 provenance
subject 恰绑定一个 Adapter payload 与其 reports；statement 不嵌入 signature 或最终 archive
digests；archive checksum 是 seal 后的外部结果。因此 `--all` 不会拿单 payload statement 复用
到三个 packages。

`package seal` 不上传、不发布、不 Commit、不 Tag。未验证 release signature 的包标记为
`local-untrusted`，不能通过 official release Gate。Official provenance 绑定 clean reviewed Git
tree、Candidate/Commit Receipt、全部 source/conformance digests，以及 configured detached
signature verifier 或 trusted release-channel digest。Verifier command/trust root 属于 release
配置，不属于 engine logic。Install Plan 显示 trust class；development/untrusted source 要求
human-owner Grant。

Archive isolation 由配置驱动。`ArchiveMap` 可以保留原 numbered legacy directories，但要从
active indexes 移除，增加指向 canonical successor 的 superseded notice，并禁止 README、
AGENTS、active Skills、adapters、templates、config 和 non-archive docs 把它们当权威来源。
历史文档可互相引用。`validate-sources` 和 `package assemble/seal` 强制运行
`archive-audit --strict`。

### 6.5 PRD 用户故事追溯

| PRD story | API coverage |
|---|---|
| US-1 | `package assemble/seal`、生成 Quickstart、`doctor`、`archive-audit` |
| US-2 | `plan init`、`authorize`、`apply`、`doctor`、`plan rollback` |
| US-3 | `catalog list/show`、`route` |
| US-4 | `coverage`、`route`、现有 lifecycle CLI |
| US-5 | `doctor` |
| US-6 | `plan upgrade`、`authorize`、`apply`、`plan rollback` |
| US-7 | `conformance`、`package seal --all`、三个 Adapter descriptors |
| US-8 | `validate-sources`、`package assemble`、`conformance`、provenance、`package seal` |
| US-9 | `plan migrate-v3`、`plan archive-v3`、`archive-audit`、`apply`、`doctor` |

## §7 Error Model

CLI JSON failure 使用 `result: failed|blocked`、稳定 code、人类消息、machine details 和
remediation。Text 从同一对象渲染。Engine 抛 typed domain exceptions；CLI 统一捕获、输出一个
result 并返回对应 exit code。

| 类别 | 穷举 public codes | 可重试 | Exit |
|---|---|---:|---:|
| Usage/input | E_INPUT, E_NOT_FOUND, E_SCHEMA | 否，修输入 | 2 |
| Safety block | E_PATH, E_CONFLICT, E_STALE_PLAN, E_STALE_REPORT, E_AUTHORITY, E_EXPIRED, E_ATTESTATION, E_GATE, E_LOOP, E_STATE, E_AMBIGUOUS | 否，解决/重做 Plan/重新授权 | 3 |
| Compatibility | E_COMPAT, E_CAPABILITY, E_PLATFORM, E_COVERAGE, E_ARCHIVE | 否，换版本/Adapter/source map | 4 |
| Integrity | E_INTEGRITY, E_DEPENDENCY, E_DRIFT | 否，恢复 canonical content | 5 |
| Operation | E_WRITE, E_VERIFY, E_RECOVERY, E_PROVENANCE | 检查状态后才可 | 6 |
| Internal | E_INTERNAL | 不自动重试 | 10 |

验证/观测失败不能把失败操作变为成功；Apply 首个写入错误即停止并恢复，同时报告原始错误和
恢复结果；写操作不自动重试；只读调用者仅在进程中断后重试且必须比较 source digests；消息
禁止凭证、Prompt、home 绝对路径和文件正文；未知异常映射 E_INTERNAL 和本地
correlation/event ID。新增 public error code 必须恰好归入此穷举表的一行，否则 source
validation 失败。

Result 分四层：`operation_result` 如实记录 primary `success|failed|blocked`；原 event 复制其
result/reason；observation/persistence 独立返回结果与 `E_WRITE`；top-level CLI 按优先级决定。
Primary success 而 observation failed 时，top-level 为 failed/E_WRITE/exit 6，但 primary/event
仍为 success。Primary 已 failed/blocked 时保留原 top-level/code/exit，observation failure 嵌套。

## §8 Failure Modes

| 场景 | 检测信号 | 恢复/安全行为 |
|---|---|---|
| 现有 `AGENTS.md` 有合法用户内容且无 Kit block | Marker parser 证明不存在且文件安全解码 | 追加一个 managed block，保留 insertion boundary 外全部用户 bytes |
| 现有 Kit block 与 Lock digest 一致 | Marker parser/digest 一致 | 只更新该 block 并刷新 digest |
| 现有 Kit block 被修改、重复或损坏 | Marker/digest 不一致或边界歧义 | 标 conflict，不替换，要求 merge 决策后重做 Plan |
| Preview 后 Plan 过期 | 任一 target preimage/source digest 改变 | 首次写入前 E_STALE_PLAN，重新 Plan |
| Grant 缺失、过期、复用、role/scope 不符 | AuthorityGrant 对 Plan/provider/Manifest 验证失败 | 首次写入前 E_AUTHORITY/E_EXPIRED/E_ATTESTATION，重新获得 exact Grant |
| consumption reservation 与 `CLAIMED` 之间崩溃 | Consumption 指向 verified bundle 但 journal 缺失 | 重建并 fsync `CLAIMED`；recovery 产生 terminal Receipt 前阻断全部无关 mutation |
| Process 在 target replace 前/后中断 | 未完成 journal 含 `PENDING`/`DONE` target record | 比较 current/preimage/desired digests，恢复所有可能已替换 target；第三种 digest 要求人工恢复 |
| `FINALIZING` 期间崩溃 | Lock 已晋升但 deterministic Receipt 或 terminal journal 缺失 | 幂等 create/verify Receipt、fsync，再推进 journal 到 `APPLIED` |
| Grant 被另一 process replay | exclusive GrantConsumption path 已存在 | 阻断第二个 Apply；只有 reservation 绑定的 operation 可以 recover 或补全 Receipt |
| 磁盘满或权限不足 | temp write/fsync/replace 错误 | 停止、恢复先前 targets、保留 journal/E_WRITE |
| 正式 Adapter 缺必需能力 | coverage/conformance missing/unsupported | 阻断该 Adapter 和 `package seal --all` |
| 平台修改 Skill discovery 语义 | minimum-version probe/platform smoke 失败 | E_PLATFORM，保留上一兼容 Lock/package，新版本更新 descriptor |
| 任一平台解析到 duplicate/higher-precedence Skill | HostProbeReport origin/precedence/digest 不符合 Adapter contract | 阻断 Doctor/conformance，不自动修改 shadowing Skill |
| OpenClaw workspace 与仓库不同 | HostProbeReport 报 mismatch | 生成独立 host-activation Plan，不猜测/不未授权复制 |
| HostProbeReport 缺失、过期或属于其他 runtime | Report binding/freshness/digest 失败 | 可运行 project-only Doctor，但阻断 platform-ready 和 package |
| Catalog dependency cycle/Graph 不可达 | SCC/reachability check | 阻断 routing/package，返回完整环或 node |
| 操作结果后 event append 失败 | Event writer E_WRITE | 操作结果保持真实，Receipt 标 observation failure，发行门失败 |
| Package 在任一 fixed slot 或 report/event 发布前后中断 | 缺失 suffix 或 exact staged/final digest | `package report-recover` 只补全可唯一证明的原事实；否则 E_RECOVERY；第三 digest 为 E_CONFLICT 且绝不覆盖 |
| 两个 package/recovery process 竞争 | Atomic no-clobber slot/final link 已存在 | Exact digest 幂等；不同 digest/variant 为 E_CONFLICT；只有一个 publisher 获胜 |
| Output filesystem 缺少 no-clobber/durability 语义 | Actual-output capability probe 在 disposition 前失败 | Pre-eligibility E_PLATFORM/E_WRITE；无 Kit event、PackageReport 或 recoverable claim |
| 显式 abandon unclaimed occurrence | Abandoned disposition 赢得首槽 CAS | 返回 recovery response event；不建后续 slots、report、event 或 eligibility |
| Journal suffix 缺失或 record 重排/tamper | 连续 fixed-slot 与 digest 验证 | 缺 suffix 为 incomplete，事实唯一时可恢复；非法链为 E_CONFLICT/not official |
| Recovery 无法恢复 target | recovery digest mismatch | E_RECOVERY，保留 backups/journal，停止所有 mutation，并输出每个冲突 target、preimage backup 与 desired staged file 的人工恢复路径 |
| Skill path 恶意越界 | realpath/archive member 越出 root | 读取/打包/解压前 E_PATH，无部分安装 |
| Conformance report 属于旧 source/fixtures/runtime | 任一绑定 digest/version 不同 | E_PROVENANCE；对 exact inputs 重跑 Host probe/conformance |
| Legacy handbook 仍是 active authority | Archive audit 发现 forbidden referrer/missing successor notice | E_ARCHIVE；package 前更新 map/index/notice |

## §9 Performance Budget

预算在 64 Skills、40 Graph nodes、120 transitions、1,000 项目文件、3 Adapters 的离线中等
fixture 上测量。Test Plan 固定 benchmark host；p50/p95 至少 100 个 warm samples，routing
p99 至少 1,000 个。CI 阻断 p95；scheduled/release 测试报告 p99。

| 操作 | p50 | p95 | p99 | 吞吐/规模 |
|---|---:|---:|---:|---|
| `catalog list/show` | 50 ms | 150 ms | 300 ms | 20 sequential queries/s |
| `route` | 75 ms | 250 ms | 500 ms | 20 decisions/s；无写入 |
| `coverage` | 150 ms | 500 ms | 1 s | 单次覆盖 3 Adapters |
| `plan init/upgrade` | 300 ms | 1 s | 2 s | 1,000 files |
| `authorize` validation | 50 ms | 150 ms | 300 ms | 不含 human response/external signer latency |
| `plan probe-host` / report validation | 100 ms | 300 ms | 750 ms | 20 declared roots；不含 runtime process launch |
| `probe-host` engine + native probes | 750 ms | 3 s | 10 s | 20 roots、最多 3 subprocesses；30 s hard wall-clock ceiling |
| `plan activate-host` / `plan rollback` | 250 ms | 1 s | 2 s | 20 host values 或 100 managed files |
| `archive-audit` / `plan archive-v3` | 400 ms | 2 s | 4 s | 2,500 repository files |
| `validate-sources` | 500 ms | 2 s | 5 s | 完整 canonical tree、64 Skills、3 Adapters |
| `doctor`（不启动平台进程） | 300 ms | 1 s | 2 s | 200 checks |
| `apply` / `recover` engine path | 500 ms | 2 s | 5 s | 100 managed files；包含 local journal/fsync |
| migration plan | 400 ms | 2 s | 4 s | 1,000 project files + 200 evidence records |
| payload assemble / `provenance create` | 500 ms | 2 s | 5 s | 单 Adapter；三 Adapter provenance p95 4 s、p99 8 s |
| `provenance verify` | 250 ms | 1 s | 3 s | local verifier engine；external verifier hard ceiling 30 s |
| 单 Adapter `package seal` | 750 ms | 3 s | 6 s | 1 package、64 Skills |
| `package seal --all` | 1.5 s | 5 s | 10 s | 3 packages、64 Skills |
| `package report-recover` | 500 ms | 2 s | 5 s | 一个 occurrence；含 actual-filesystem probe 与 durable reconciliation |
| shared conformance suite | 3 s | 15 s | 30 s | 全部离线 fixtures |

中等 fixture 资源上限：128 MiB peak RSS、默认 1 CPU core、output/backups 外临时磁盘 50 MiB、
网络 0 bytes、runtime 货币成本 $0。并行可选且由配置限制，输出不得依赖任务顺序。平台 process
smoke tests 在 Test Plan 记录独立分布，不能放宽 engine budget。Human TTY challenge 在 5 分钟
后过期；每个 Hermes/OpenClaw native subprocess ceiling 为 15 秒，全部 probes aggregate ceiling
为 30 秒；每次 external signature provider call ceiling 为 30 秒。Timeout 返回该命令声明的
E_EXPIRED、E_PLATFORM 或 E_ATTESTATION，且不得继续 mutation。Filesystem-specific fsync
variance 已包含在 `apply/recover` percentiles；Test Plan 记录这些 wall-clock 分布与 ceilings。

## §10 Security & Privacy

本章落实 PRD §5、§10、§12.5。

### 10.1 Authentication 与 authority

CLI 不独立认证真实世界的人类、OS 用户或 Agent。它对 Plan、configured provider policy、
role、actor claim、time window、scope 和 active Manifest 验证机器可读 AuthorityGrant。真实
身份由 provider（controlling-TTY challenge、signed CI/platform attestation、OS 或仓库控制）
证明。保存 Plan、`apply` 调用或 actor string 本身都不是批准。Fresh-project bootstrap 使用 Kit
配置的 bootstrap provider，并把已建立 exclusive consumption reservation 的 owner claim 写入首个
Manifest；Grant 本身保持不可变。

| 角色 | Read/plan | Project apply | Host activation | Candidate/Review | Package | Publish/commit |
|---|---:|---:|---:|---:|---:|---:|
| 无授权 Developer/Agent | 是 | 否 | 否 | 被分配时只能 Candidate | 仅本地 validate | 否 |
| Human owner | 是 | 显式批准 | 显式 exact target | 可批 scope；默认不独立 Review | 可授权本地 build | 独立授权 |
| Product reviewer | 是 | 无隐含权限 | 否 | 仅 Product Gate | Review coverage | 否 |
| Independent technical reviewer | 是 | 无隐含权限 | 否 | Review exact Candidate | Review evidence | 否 |
| Authorized committer | 是 | 仅另行分配 | 无隐含权限 | Commit exact approved Candidate | 被分配时本地 build | 仅 Commit；push/release 分离 |
| CI identity | 是 | 仅 fixture workspace | 不改 personal config | Verify evidence | Build local artifacts | 仅独立配置 release job |

Project Apply 需要 Manifest role 允许该 operation 的 Grant；Host activation 需要独立
human-owner Grant，绑定 exact host command/paths。Recovery 只能恢复 consumed original Grant
已覆盖的 preimages，不能引入新的 desired state。

### 10.2 Path 与供应链保护

- 全部路径在声明 root 下 resolve，拒绝 traversal、不安全 symlink、device file、重复 target。
- Canonical/package 文件均校验 Kit/package manifest 摘要。
- Install、Doctor、package 不执行 Skill 内代码；conformance 仅运行仓库拥有的 fixture command。
- Skill 是 privileged instructions；Quickstart 要求 preview、source、version、checksum、review。
- Host config 路径必须显式传入，project init 无权修改。
- Official package status 要求 verified provenance 和 configured release trust root；内部
  checksums 不能证明 publisher authenticity。

### 10.3 敏感数据与隐私

产品不需要 PII。禁止持久化/共享：姓名、邮箱、电话、IP、凭证、环境变量值、Prompt/session
transcript、源代码正文、私有业务数据、home 绝对路径。Actor ID 是非秘密 opaque audit claim。
本地 Plan journal 可能含 managed-file preimages，因此保留在项目控制下、排除出 package，保留
数量来自 Policy 配置而不是 engine 硬编码。

### 10.4 Audit

Event eligibility、cardinality 与 sink 是规范合同：

| Command family | Eligibility（identity fields 可用） | 有序 response events | Durable observation |
|---|---|---|---|
| `plan init/migrate-v3/upgrade` | operation 已解析、root 安全、event schema/allowlist 与 operation/Adapter context 可用 | 一个 `workflow_kit_plan_created` | 仅 response；除非存在显式 authorized sink |
| init/upgrade/migration `apply` | Plan schema/digest 有效且 operation kind 可识别 | 一个 initialized、upgrade-completed 或 migration-completed event | 仅 Plan-bound sink |
| `doctor` | command/optional Adapter context 与 event contract 可用 | 一个 `workflow_doctor_completed` | 仅 response；除非显式授权 |
| `route` | RouteContext identity 与 Graph/Catalog/Adapter bindings 可加载 | skill-resolved，再加零或一个 final-transition event | 仅 response；除非显式授权 |
| `conformance` | component ID 与安全 fixture/output context | 一个 `workflow_conformance_completed` | response + report-bound event-sequence digest；可加 authorized sink |
| package execute/recover | §5.7 durable disposition boundary | 一个 package-completed event；补全的原 event 不算 recovery response 新 event | 原 execute event 在 occurrence；recovery event 在 response 或独立 sink |
| rollback 与 host operations | 不适用 | 零个 Kit event | OperationReceipt/HostProbeReport |

公共 envelope fields 必填。Success 的 `reason_code` 为 null；failed/blocked 使用公开稳定 reason。
`kit-event.schema.json` conditional 强制：

- Plan success 要求 target version、counts 与 blocked flag；fresh init 的 current version 可空；
  failed/blocked 尚不可知的字段为 null。
- Init success 要求 Kit/Policy/Graph/Catalog versions、Adapter ID 与 Receipt ID；失败态可空。
- Doctor Kit/Adapter version 可空；四类 completed-check counts 始终是非负整数。
- Skill `selected` 当且仅当 root result=success、IDs 非空且 reason=null；`rejected` 要求
  failed/blocked、IDs 可空及 route reason。
- Transition 使用 `transition_result`：allowed 对应 success；blocked/rejected 对应
  blocked/failed 与稳定 route reason。
- Upgrade/migration proof fields 在 success 时非空，failed/blocked 时可空。
- Conformance 始终有 component ID 与非负 counts；failure 时 version/fixture 可空，success 时非空
  且 fail count 为零。
- Package execute 要求 `action=execute` 并禁止 original-persistence fields；`report_recover` 要求
  action=`recover|abandon_unclaimed`，并提供 `original_persistence_state` 与
  `original_report_present`；它绝不描述自身 event persistence。

`events[]` 按 command emission order 排列。Digest 是 canonical ordered projections 的 SHA-256；
projection 固定含 `projection_version`、`event_schema_version`、`event_name`、`result`、
`reason_code` 与 validated `metadata`，排除 event ID、timestamp 与其他 volatile fields。

精确 event mapping 为：init/migrate/upgrade dry-run 产生 `workflow_kit_plan_created`；terminal init
apply 产生 `workflow_kit_initialized`；Doctor 产生 `workflow_doctor_completed`；route 在评估
transition 时同时产生 `workflow_skill_resolved` 与 `workflow_transition_evaluated`；terminal
upgrade 产生 `workflow_kit_upgrade_completed`；terminal migration 产生
`workflow_migration_completed`；conformance 产生 `workflow_conformance_completed`；eligible
assemble、seal、seal-all 与 report-recover 产生 `workflow_package_completed`。Rollback 与 host
probe/activation 使用 OperationReceipt/HostProbeReport，不虚构重复 event。只读命令除非提供
authorized sink，否则 event 只在 response。Package occurrence 按 §5.7 durable 发布原 package
event；recovery 自身 event 只在 response 或独立授权 sink。Receipt 使用 Policy retention；
observation sink 达到绑定上限时以 E_WRITE safe-stop，绝不隐式 truncate。

## §11 Open Questions

当前没有阻断 Plan/Test Plan 的未决问题。以下决定在本草案固定，改变时必须升 Spec 并重新
确认技术方案：

- 共享项目 Skills 使用 `.agents/skills`，平台差异留在声明式 Adapter。
- Project init 不静默修改 personal/host config。
- 正式发行物是确定性 directory + ZIP + SHA-256 manifest；official status 还需要 verified
  provenance 和 release signature/trusted-channel digest；发布权限独立。
- V4.0 Runtime 保持 Python 3.9+ 标准库。

以后发现的平台不兼容必须在受影响修订版的 Spec Gate 前决策，不能在未解决状态下推迟到实现。

## §12 References

- Positioning：[`docs/roadmap/agent-workflow-kit.md`](../roadmap/agent-workflow-kit.md)
- 已确认 PRD：[`docs/prd/workflow-kit-v4-zh.md`](../prd/workflow-kit-v4-zh.md)
- 当前 lifecycle：[`docs/workflow/core-lifecycle.md`](../workflow/core-lifecycle.md)
- 可执行 Policy：[`config/workflow-policy.json`](../../config/workflow-policy.json)
- 现有 core Spec：[`docs/specs/core-workflow-stabilization-zh.md`](core-workflow-stabilization-zh.md)
- Codex 官方仓库文档：[AGENTS.md](https://github.com/openai/codex/blob/main/docs/agents_md.md)、
  [Skills](https://github.com/openai/codex/blob/main/docs/skills.md)
- Hermes 官方文档：[Context Files](https://hermes-agent.nousresearch.com/docs/user-guide/features/context-files)、
  [Skills System](https://hermes-agent.nousresearch.com/docs/user-guide/features/skills/)、
  [Configuration CLI](https://hermes-agent.nousresearch.com/docs/user-guide/configuration/)
- OpenClaw 官方文档：[Skills](https://github.com/openclaw/openclaw/blob/main/docs/tools/skills.md)、
  [Agent Workspace](https://github.com/openclaw/openclaw/blob/main/docs/concepts/agent-workspace.md)
- Agent Skills 开放格式：[agentskills.io](https://agentskills.io/)
- 本地 Task ID：`WORKFLOW-KIT-V4`。`kanban.md` 把状态委托给外部系统；实施前需绑定正式外部
  Task，或在 Plan 保留明确豁免。
- 本 worktree base commit：`11643af`。

## Design Sign-off

- [x] Human owner 已于 2026-08-11 确认 PRD。
- [x] 12 个强制章节顺序完整。
- [x] 架构包含组件、数据流、部署和状态图。
- [x] API Surface 契约完整，并追溯所有 PRD 用户故事。
- [x] 错误、失败、性能、安全、隐私、authority 契约已明确。
- [x] 尚未开始实现代码。
- [x] Human owner 已于 2026-08-12 重新确认本精确修订版技术方案。

**独立复审**：`independent-v4-plan-review` — APPROVED，无 P0/P1/P2 finding
**Reviewer**：`repository-owner`（human owner）
**Date**：2026-08-12
