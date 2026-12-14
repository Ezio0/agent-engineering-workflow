# Agent Engineering Workflow Kit V4 产品需求文档

> **状态**：已确认——修订后的技术方案已确认
> **负责人**：项目维护者
> **创建日期**：2026-08-11
> **上游定位**：[`docs/roadmap/agent-workflow-kit.md`](../roadmap/agent-workflow-kit.md)
> **需求门**：修订后的同一份中英文 PRD/Spec/Impact 已通过独立复审，无 P0/P1/P2 finding，
> 并由 Human owner 于 2026-08-12 确认。

## §1 产品背景

上游定位明确了 V4 的产品问题：当前仓库已经拥有完整度较高的工作流知识、Policy、
Manifest、Candidate、Review、Receipt、CLI 和可执行示例，但其他项目采用它时仍需人工
理解仓库、判断哪些文档有效、复制 Skills、建立配置并翻译到具体 Agent 平台。

这是一种手册消费模式，而不是产品采用模式。它导致以下具体问题：

- 用户可以阅读流程，却无法通过一个明确入口完成安装和初始化。
- Agent 面对长手册和多个 Skill 时，无法稳定发现下一项正确能力。
- 编号历史手册、v3.1 规范、Policy 和旧 Skills 同时存在，权威关系没有贯穿消费路径。
- 多数 Skills 复制了大量规则，版本和语义可能独立漂移。
- 不同平台映射只解释概念，没有生成可直接安装的适配包。
- 用户无法机械判断“本项目是否正确采用了完整工作流”。
- 升级需要人工比较文件，缺少兼容性检查、迁移建议和回滚路径。

因此，V4 不以建设通用 Graph Runtime 为目标，而是把现有能力产品化为一个可安装、
可发现、可组合、可验证、可升级的跨平台 Agent Workflow Kit。Graph Engineering 负责
描述 Skill 之间的路由和证据状态转换，是产品内部编排机制，不是独立产品本身。

V4 的产品承诺是：

> 用户安装一次、初始化项目后，Agent 可以发现正确的工作流能力；CLI 可以证明项目、
> Skill、Policy、Graph 和平台适配处于完整且兼容的状态。

V4.0 的正式平台基线是 **Codex、Hermes 和 OpenClaw**。三者都是本次版本必须完成并验证的
现用平台，不是未来路线图候选；其他 Agent 平台属于后续扩展范围。

## §2 目标用户

上游定位的 WHO 按 V4.0 是否直接交付价值区分当前目标用户与未来用户。

| 用户类型 | 角色 | 描述 |
|---|---|---|
| 现有用户 | 熟练的个人开发者 | 已使用一个或多个 Coding Agent，但每个项目都要重复复制规则、模板和命令 |
| 现有用户 | 小型工程团队维护者 | 希望多个项目和 Agent 使用一致的文档门、评审边界和提交证据 |
| 现有用户 | Workflow 仓库维护者 | 需要从一个权威来源发布文档、Skills、平台包和兼容信息 |
| 当前目标用户 | Codex、Hermes、OpenClaw 用户 | 已经在三个平台中单独或组合开发，需要本次 V4 直接提供等价工作流能力 |
| 当前目标用户 | Codex、Hermes、OpenClaw Agent | 需要机器可读目录来判断触发哪个 Skill、需要什么输入、产生什么输出、失败后去哪里 |
| 未来用户 | 其他 Agent 平台用户 | 希望在 Claude Code 等非 V4.0 正式支持平台获得同等能力 |
| 未来用户 | 第三方适配者 | 希望实现新的平台适配或 Skill，同时通过官方一致性测试 |

V4 不面向完全不了解软件开发或 Coding Agent 的初学者；它假设用户已选择开发语言、
代码托管方式和至少一种 Agent 运行环境。

## §3 用户故事

### US-1：发现并理解产品

作为第一次访问仓库的开发者，我想从一个产品入口理解它解决什么问题、支持哪些平台、
如何安装以及安装后会改变什么，以便不用先阅读整本手册。

- [ ] README 在首屏给出产品价值、最短采用路径、支持矩阵和安全边界。
- [ ] 支持矩阵将 Codex、Hermes、OpenClaw 标为 V4.0 正式支持，而不是实验性或计划中。
- [ ] 用户能在同一入口找到安装、初始化、健康检查、升级和卸载/回滚说明。
- [ ] “手册”“Workflow Kit”“Graph”“Skill”“Adapter”的关系有统一定义。

### US-2：初始化一个新项目

作为使用 Coding Agent 的开发者，我想通过一个稳定入口把 Workflow Kit 初始化到项目，
以便自动得到正确的项目指令、Manifest、Policy/Graph 绑定、Skills 和模板。

- [ ] 初始化前显示计划创建或修改的项目相对路径。
- [ ] 初始化支持干跑，不产生文件修改。
- [ ] 初始化只写入用户确认的目标边界，不覆盖未知内容。
- [ ] 初始化完成后可以立即运行健康检查。
- [ ] 初始化结果记录 Kit、Policy、Graph、Skill catalog 和 Adapter 版本。

### US-3：让 Agent 发现正确 Skill

作为项目中的 Agent，我想查询一个机器可读 Skill catalog，以便根据任务、Tier、当前状态
和平台能力选择下一项工作，而不是扫描全部手册并猜测。

- [ ] 每个 Skill 声明稳定 ID、版本、触发条件、输入、输出、依赖、角色、证据和失败状态。
- [ ] Catalog 能检测缺失依赖、循环依赖、重复 ID 和不兼容版本。
- [ ] Skill 不复制 Policy 阈值或用户/环境数据。
- [ ] 同一状态下的 Skill 路由结果可解释并可重复。

### US-4：执行完整交付流程

作为项目贡献者，我想让 Agent 从需求到交付证据调用一组可组合 Skills，以便流程不是
一篇需要人工翻页的说明书。

- [ ] V4 Skill 能力矩阵覆盖 Positioning、PRD、Spec、Impact、ADR、Plan、Test Plan、
      Implementation、Verification、Candidate、Independent Review、Commit Receipt、Retro、
      T3 Incident、Governance 和 Pre-execution Guard。
- [ ] 每个能力都能追溯到一个规范节点和结构化制品。
- [ ] 上游 Gate 未通过时，下游 Skill 明确停止并给出修复路径。
- [ ] Candidate 之前的可变工作与 Candidate 之后的不可变评审边界保持不变。

### US-5：验证采用状态

作为项目维护者，我想运行一个 doctor/health check，以便知道采用是否完整、哪些文件漂移、
哪些 Skill 缺失、版本是否兼容以及如何修复。

- [ ] 健康检查覆盖项目指令、Manifest、Policy、Graph、Schemas、Skills、Adapter 和模板。
- [ ] 输出区分通过、警告、阻断和不可验证状态。
- [ ] 每个失败包含目标、当前值、期望约束和安全修复建议。
- [ ] 检查默认离线运行且不读取项目范围外的敏感配置。

### US-6：升级而不破坏项目定制

作为已有项目维护者，我想预览并应用 Workflow Kit 升级，以便获得新规则和 Skills，
同时保留本项目显式配置与历史证据。

- [ ] 升级前生成兼容报告、变更计划和回滚信息。
- [ ] 升级区分上游托管内容、项目覆盖内容和冲突内容。
- [ ] 升级不重写历史 Candidate、Review、Receipt、Incident 或 Retro。
- [ ] 不兼容升级停止并要求明确迁移决策。

### US-7：跨平台获得等价行为

作为同时使用 Codex、Hermes 和 OpenClaw 的团队，我想安装对应平台适配包，以便三个
平台使用相同的 Policy、Graph、Schemas 和 Skill 语义，而不是各自维护一套流程。

- [ ] V4 同时提供 Codex、Hermes、OpenClaw 三个正式平台适配包。
- [ ] 三个 Adapter 均通过同一组 conformance fixtures，并各自通过安装、Doctor 和首任务 smoke test。
- [ ] Adapter 明确声明支持、降级和不支持的能力。
- [ ] Adapter 不能修改 Tier、审批、Candidate 或不可逆操作边界。
- [ ] 平台不支持的能力必须 fail closed 或要求人工步骤。

### US-8：发布和验证 Workflow Kit

作为 Workflow Kit 维护者，我想从一个权威来源生成版本化发行包，以便文档、Skill、
Adapter 和 CLI 不再独立漂移。

- [ ] 发布过程验证所有生成产物来自已声明源文件。
- [ ] 发行物包含版本、校验和、兼容矩阵和变更说明。
- [ ] CI 检测生成物漂移、缺失 Skill 覆盖和平台语义差异。
- [ ] 发布包可在隔离 fixture 中完成安装、执行和升级 smoke test。

### US-9：从 V3 安全迁移

作为现有 V3 用户，我想得到显式迁移建议，以便采用 V4 产品结构但不伪造历史状态。

- [ ] 迁移工具识别 V3.1 Manifest、Policy 和证据记录。
- [ ] 迁移支持干跑并报告歧义。
- [ ] 旧记录保持只读，V4 从新任务状态开始。
- [ ] 历史编号手册被归档或隔离后，旧链接仍有可理解的迁移提示。

## §3.x 关键用户旅程

### CUJ-1：新项目首次采用

```text
发现产品
→ 选择 Codex、Hermes 或 OpenClaw Adapter
→ 预览安装计划
→ 初始化 Project Kit
→ 运行 Doctor
→ Agent 读取项目入口和 Skill Catalog
→ 创建第一个 Manifest-bound 任务
```

### CUJ-2：Agent 执行一个新功能

```text
任务输入
→ Workflow Entry Skill
→ Classify/Tier Route
→ Authoring Skills
→ Implementation/Verification Skills
→ Candidate Skill
→ Independent Review Skill
→ Authorized Commit + Receipt
→ Retro
```

### CUJ-3：已有项目采用 V4

```text
扫描现有指令和 .workflow
→ 生成迁移报告
→ 识别项目覆盖与冲突
→ Human owner 确认迁移计划
→ 写入 V4 bindings/skills
→ Doctor 验证
→ 从新任务开始使用 V4
```

### CUJ-4：升级 Workflow Kit

```text
读取当前 Kit lock
→ 获取或选择目标版本
→ 兼容性与差异分析
→ 干跑
→ Human owner 确认
→ 原子应用或安全停止
→ Doctor + Smoke Test
→ 保留升级 Receipt
```

### CUJ-5：维护者发布平台包

```text
更新 Canonical Sources
→ 验证 Skill Coverage
→ 生成 Codex/Hermes/OpenClaw Adapters/Dist
→ Conformance Tests
→ Installation/Upgrade Fixtures
→ Candidate/Review/Commit Receipt
→ 发布版本和兼容矩阵
```

## §4 功能需求

### FR-1：Workflow Kit Bundle Contract（对应 US-1、US-2、US-8）

定义版本化 Kit 清单，列出 Policy、Graph、Schemas、Skills、Templates、Adapters、CLI
兼容范围和发行元数据。清单中的文件使用内容摘要绑定，缺失或被替换时健康检查失败。

### FR-2：唯一权威来源（对应 US-3、US-8）

Policy 负责规则数据，Graph 负责能力路由和状态转换，Schemas 负责制品结构。Handbook、
Skills、Adapters 和生成参考不得重新定义这些规则。CI 必须检测重复定义和生成物漂移。

### FR-3：Skill Catalog（对应 US-3、US-4）

提供机器可读 Catalog。每个 Skill 至少声明：ID、显示名、版本、用途、触发条件、所需 Tier、
上游状态、输入制品、输出制品、角色、依赖、调用入口、验证方式、证据类型、成功状态、
失败/阻断状态和兼容范围。

### FR-4：薄 Skill 契约（对应 US-3、US-4）

Skill 负责执行一个边界明确的能力，不复制完整手册。它引用 canonical sources，调用 CLI，
生成结构化制品，并在 Gate 缺失、权限不足、证据失败或依赖不兼容时停止。

### FR-5：能力覆盖矩阵（对应 US-4、US-8）

维护从规范生命周期节点到 Skill、模板、CLI、证据 Schema、测试和平台支持的映射。任何
必需生命周期节点缺少实现时发行检查失败。Codex、Hermes 或 OpenClaw 中任一平台缺少
必要支持、明确的安全降级或人工接管路径时，该平台发行检查失败。

### FR-6：初始化与采用（对应 US-2、US-9）

提供平台中立的初始化能力，支持新项目和已有项目。初始化必须具备计划预览、干跑、
精确目标边界、冲突检测、内容备份或可恢复方案、原子写入以及完成后的 Doctor 验证。

### FR-7：Project Kit 模板（对应 US-2）

初始化可以生成或合并项目级 Agent 指令、`.workflow` 配置、Manifest 模板、Kit lock、
所选 Adapter、Skill bindings 和必要文档模板。项目覆盖与上游托管内容必须可区分。

### FR-8：Doctor/Health Check（对应 US-5）

提供稳定的人类可读和机器可读检查，覆盖安装完整性、版本兼容、Skill 依赖、权威来源绑定、
平台能力、项目覆盖、已知漂移、Manifest 健康和最小 smoke test。

### FR-9：Graph 作为 Skill 编排契约（对应 US-3、US-4）

Graph 定义状态、Skill 节点、允许转换、证据条件、人工 Gate 和有限循环。V4 最小产品只需
支持产品采用和 canonical delivery 的可解释路由；持久化分布式调度不是本期要求。

### FR-10：平台 Adapter（对应 US-7）

Adapter 把 canonical Skill 和项目入口映射到特定平台的发现、指令、工具和审批机制。
V4.0 必须提供 Codex、Hermes、OpenClaw 三个官方 Adapter。每个 Adapter 声明 capability
matrix，通过同一组 conformance fixtures，并保留各平台原生安装入口、指令发现、工具调用
和授权机制；平台专属数据只存在于 Adapter 配置，不进入核心引擎逻辑。

### FR-11：版本锁定与兼容矩阵（对应 US-5、US-6、US-8）

采用项目记录 Kit、Policy、Graph、Schema、Catalog 和 Adapter 版本。兼容矩阵说明可直接
升级、需要迁移或不支持的组合；未知组合默认不可自动升级。

### FR-12：升级与回滚（对应 US-6）

升级支持目标版本选择、差异预览、项目覆盖保护、冲突分类、干跑、原子应用、失败恢复、
Doctor 验证和 Upgrade Receipt。回滚恢复受管文件和版本绑定，不回滚用户业务提交。

### FR-13：历史手册归档与重定向（对应 US-1、US-9）

将被 v3.1/V4 取代的编号手册移动到明确归档边界或从活动索引隔离；保留历史内容和迁移提示。
活动 Skills 不得再依赖已归档文档作为执行权威来源。

### FR-14：发行包（对应 US-1、US-7、US-8）

为 Codex、Hermes、OpenClaw 分别生成版本化平台发行包。每个发行包包含安装说明、Kit
manifest、相关 Skills/Adapter、Schemas、Templates、兼容信息和校验和。发行包不包含
用户或环境专属数据。

### FR-15：迁移（对应 US-6、US-9）

识别 V3 项目、提出 V4 bindings 和 Skill 迁移方案、报告无法判断的状态，并保留所有历史
证据。迁移不得推断审批、生成虚假 Candidate 或把旧会话伪装成 V4 Graph execution。

### FR-16：产品文档和最短路径（对应 US-1）

产品文档至少包含概念入口、安装、初始化、平台选择、首个任务、Doctor、升级、故障排查、
安全边界、Skill 开发和 Adapter 开发。Quickstart 必须从干净 fixture 实际执行验证。

## §5 非功能需求

上游 WHY NOW 要求优先解决采用和漂移，而不是扩展通用运行时。

| 维度 | 要求 |
|---|---|
| 性能 | 离线 Doctor、Catalog 查询和静态一致性检查应适合在本地开发和 CI 中频繁执行；具体预算在 Test Plan/Policy 中定义 |
| 安全 | 默认最小权限；安装和升级先预览；不读取项目范围外敏感配置；不可逆动作必须保持显式授权 |
| 隐私 | Kit、Skills、fixtures、logs 和发行物不得包含用户身份、私有路径、凭证、Prompt 全文或业务数据；必要字段需脱敏 |
| 可扩展 | 新 Skill 和 Adapter 通过版本化契约与 conformance tests 扩展，不修改核心引擎中的用户/平台数据 |
| 可观测 | 所有采用、检查、路由、升级和迁移决策产生结构化本地事件和稳定退出状态 |
| 可回滚 | 初始化、升级和迁移必须支持干跑、冲突停止和恢复；历史证据与用户业务提交不被覆盖 |

核心路径应在无网络条件下可验证。网络只用于用户明确选择的下载、版本查询或平台服务，
不能成为 Policy/Graph/Schema 正确性的依赖。

## §6 数据迁移

V4 修改的是项目配置、Skill bindings 和发行结构，不迁移用户业务数据库。

迁移必须包含：

1. **备份策略**：在写入前保存将被修改的受管文件内容、摘要和来源版本；不复制敏感文件。
2. **转换规则**：把 V3.1 Manifest/Policy 和平台说明映射为 V4 Kit lock、Catalog bindings、
   Graph binding 和 Adapter capability report；不能确定的字段标为 unresolved。
3. **干跑模式**：输出新增、更新、保留、冲突、归档和阻断项，不写文件。
4. **验证**：迁移后运行 Doctor、Manifest check、Skill dependency check、Adapter conformance
   smoke test 和 repository hygiene check。
5. **回滚**：恢复受管文件和原版本绑定；迁移后产生的新用户业务改动不自动删除。

历史 Candidate、Review、Receipt、Incident、Retro 和 Git commit 保持原样，只作为只读证据。

## §7 数据可观测性

产品产生可查询的本地结构化记录，用于 Doctor、升级审计、故障排查和兼容分析。默认不上传。

主要数据流：

| 数据流 | 产生位置 | 消费方式 | 示例问题 |
|---|---|---|---|
| Kit installation record | 初始化/迁移 | Doctor、升级 | 当前项目安装了哪些组件和版本？ |
| Skill resolution record | Workflow Entry/Graph route | 任务报告、调试 | 为什么选择了这个 Skill？ |
| Conformance result | Adapter/Skill CI | 发布门 | 哪个能力在目标平台不兼容？ |
| Upgrade receipt | 升级结束 | Doctor、回滚 | 哪些受管文件从什么版本变成什么版本？ |
| Migration report | V3→V4 干跑/执行 | 人工审批 | 哪些内容有冲突或无法自动判断？ |

核心查询由本地 CLI 的机器可读输出支持，不要求外部数据库或分析平台。

## §8 前端改动

V4 不包含图形界面。用户界面是 README、CLI、生成文件和错误消息。

要求：

- 初始化前显示确切操作类别：`CREATE`、`UPDATE`、`KEEP`、`CONFLICT`、`BLOCK`。
- 干跑结尾显示“未修改任何文件”。
- Doctor 结果使用稳定状态：`PASS`、`WARN`、`FAIL`、`UNKNOWN`。
- 升级冲突必须显示文件、冲突类型、上游版本和可选安全动作。
- 机器可读输出与人类输出表达同一结果。
- 中英文文档入口等价；CLI 核心状态码和字段名保持稳定英文标识，解释文本可本地化。
- 时间记录使用带时区的 ISO 8601；显示层可按用户环境转换，核心证据保留原始偏移。

## §9 风险

| 风险 | 等级 | 缓解措施 |
|---|---|---|
| V4 再次演化为通用 Graph Runtime | 高 | 把安装、Catalog、Doctor、Adapter 和发行列为 P0；复杂执行能力后置 |
| Skills 数量过多导致触发冲突 | 高 | Catalog 声明状态、依赖和优先级；入口 Skill 负责路由；合并高度耦合能力 |
| 薄 Skill 过度依赖外部文档，Agent 上下文不足 | 中 | 定义最小自包含契约和按需 references；用 fixtures 验证独立可执行性 |
| 旧手册仍被活动 Skill 引用 | 高 | 归档扫描、依赖检查和 CI drift gate；发布阻断旧权威引用 |
| 平台 Adapter 语义不一致 | 高 | Capability matrix、同源生成、conformance fixtures 和 fail-closed 行为 |
| 初始化或升级覆盖项目定制 | 严重 | 受管/覆盖边界、干跑、内容摘要、冲突停止、备份和 Upgrade Receipt |
| 发行物与源码漂移 | 高 | 可重现生成、校验和、CI clean-generation check 和版本锁定 |
| 产品入口仍要求阅读大量概念 | 中 | 以首个成功任务设计 Quickstart；高级概念按需展开 |
| 本地事件泄露敏感上下文 | 高 | 结构化最小字段、脱敏、默认本地、禁止记录 Prompt 全文和凭证 |
| 三个平台能力模型不同导致语义不一致 | 高 | 三平台同为发布阻断项；共享 fixtures，平台差异进入 Adapter capability matrix，并采用 fail-closed 降级 |

## §10 非目标

- 本期不建设通用分布式 Agent Runtime，因为产品价值是工作流采用和能力交付，不是调度基础设施。
- 本期不实现完整持久化 Graph 执行器，因为最小产品只需可解释路由和机械验证。
- 本期不替代 Codex、Hermes 或 OpenClaw，因为 Adapter 只映射能力。
- 本期不正式支持 Codex、Hermes、OpenClaw 之外的平台；其他平台通过后续版本或第三方 Adapter 扩展。
- 本期不替代 Jira、Linear、Kanban 或 GitHub Issues，因为任务管理不是 Workflow Kit 的记录系统。
- 本期不提供 IDE 或聊天 UI，因为 CLI、项目文件和平台入口足以验证首版采用体验。
- 本期不自动 Commit、Push、Merge、Deploy、Release 或发送外部消息，因为这些仍是独立授权边界。
- 本期不支持任意第三方 Skill 自动进入官方 Catalog，因为供应链审核和信任模型需要后续设计。
- 本期不自动上传使用遥测，因为核心产品必须离线可用且默认保护隐私。
- 本期不重写历史 Git 或 V3 证据，因为迁移必须保持审计真实性。

## §11 验收标准

- [ ] 功能：一个干净 fixture 能从安装计划进入初始化、Doctor、首个 Skill route 和 Manifest check。
- [ ] 功能：一个 V3 fixture 能生成迁移干跑报告并在确认后完成 V4 采用验证。
- [ ] 功能：Catalog 覆盖所有必需生命周期能力，且没有缺失、循环或不兼容依赖。
- [ ] 功能：Codex、Hermes、OpenClaw 三个正式 Adapter 全部通过相同 conformance fixtures。
- [ ] 功能：三个正式平台分别完成安装、Doctor、首个 Skill route 和安全停止 smoke test。
- [ ] 功能：升级能区分受管内容、项目覆盖和冲突，并生成 Upgrade Receipt。
- [ ] 架构：Policy、Graph、Schemas 是机器规则权威来源，活动 Skills 不复制规则数据。
- [ ] 架构：Graph 只负责 Skill 路由和证据状态转换，不引入通用调度器范围。
- [ ] 性能：初始化干跑、Doctor 和 Skill 路由达到 Test Plan 中批准的本地/CI 预算。
- [ ] 测试：单元、集成、安装、迁移、升级、conformance、tamper 和失败恢复场景全部通过。
- [ ] 测试：严格双语、内容中立、Schema、Catalog、生成漂移和 repo hygiene 检查通过。
- [ ] 迁移：V3 历史证据保持字节不变，迁移不会生成虚假审批或执行记录。
- [ ] 回滚：初始化/升级故障 fixture 能恢复受管文件并保留用户业务改动。
- [ ] 安全：所有不可逆操作仍要求显式权限，Adapter 无法降低 canonical boundary。
- [ ] 文档：用户不阅读历史手册即可完成安装、初始化、Doctor 和首个任务。
- [ ] 发行：每个正式发行包包含清单、校验和、兼容矩阵、安装说明和 smoke-test 结果。
- [ ] 发行：package assemble、seal 与 report recovery 分离 primary operation、durable
      observation、artifact completeness、trust 和 official-release eligibility，任何记录都不能
      自证其已持久化。
- [ ] 恢复：中断的 package-report 发布只能通过显式 output-scoped API 恢复，绝不覆盖不同
      occurrence，也不改写原操作结果。

## §12 可观测性需求

V4 的可观测性默认是本地结构化事件、Receipt 和机器可读报告，不要求外部遥测。

### §12.1 新增事件

| 事件名 | 触发时机 | 关键 metadata | 用途 | 优先级 |
|---|---|---|---|---|
| `workflow_kit_plan_created` | 初始化、迁移或升级干跑完成 | operation、current_version、target_version、create_count、update_count、conflict_count、blocked | 审批前展示和测试计划完整性 | P0 |
| `workflow_kit_initialized` | 初始化原子完成 | kit_version、policy_version、graph_version、catalog_version、adapter_id、result | 证明首次采用结果 | P0 |
| `workflow_doctor_completed` | Doctor 完成 | kit_version、adapter_id、pass_count、warn_count、fail_count、unknown_count、result | 健康和兼容诊断 | P0 |
| `workflow_skill_resolved` | Catalog/Graph 选择或拒绝 Skill | task_id、state、tier、skill_id、skill_version、decision、reason_code | 解释 Agent 路由 | P0 |
| `workflow_transition_evaluated` | Router 产生唯一 final transition decision | task_id、transition_id、source_state、target_state、transition_result、evidence_ids | 证明最终转换决定；内部 candidate check 不发 event | P0 |
| `workflow_kit_upgrade_completed` | 升级成功或安全停止 | from_version、to_version、result、changed_count、conflict_count、receipt_id | 升级审计和回滚 | P0 |
| `workflow_migration_completed` | V3→V4 迁移完成或阻断 | source_version、target_version、result、unresolved_count、report_id | 迁移审计 | P1 |
| `workflow_conformance_completed` | Skill/Adapter 一致性测试完成 | component_id、component_version、fixture_set、pass_count、fail_count、result | 发行门 | P0 |
| `workflow_package_completed` | 已进入 eligibility 的 package assemble、seal 或 report-recovery 调用到达可处理的终态 | operation、action、attempt_id、report_id、result、reason_code、artifact_complete、trust_state；仅 recovery：original_persistence_state 与 original_report_present | 不自证的 Package 审计与发行证据恢复 | P0 |

### §12.2 复用现有事件

复用 v3.1 的 Validation Report、Candidate、Review、Receipt 和 Incident 记录作为生命周期
证据，不把它们重新包装为重复事件。V4 事件通过 evidence ID 或内容摘要引用这些记录。

### §12.3 事件 Schema

不引入数据库表。事件使用版本化 JSON Schema 和 JSON Lines/结构化 CLI 输出。公共字段：
`schema_version`、`event_id`、`event_name`、`occurred_at`、`task_id`、`kit_version`、
`component_version`、`result`、`reason_code`、`metadata`。具体保留和索引策略在 Spec 定义。

Event delivery 分为两种。每个 eligible invocation 都在 terminal JSON response 中返回通过
Schema 的 `events[]`。只读命令不会为了落 event 而修改项目。Package 的 durable
observation 使用调用者明确授权的 package output；其他持久化只允许写入 Plan-bound observation
sink，且 sink 的 event allowlist、schema digest、Policy binding、path 与 retention limit 必须显式
授权。达到上限或 append 失败返回 `E_WRITE`，不得静默截断或删除记录。

Eligibility 按 operation 定义，并排除完整 request、安全路径及所需 output-filesystem capability
建立之前的错误。`assemble`、`seal` 与 `seal_all` 只有在不可变 claimed occurrence record 已
durable 后才进入 eligibility；普通 report recovery 在既有 claimed record 完整验证后进入；
abandonment 在不可变 abandoned disposition durable 后进入。Pre-eligibility failure 只返回带
`events: []` 的标准 CLI failure envelope，不计入 event path coverage。Eligibility 之后，plan/init/Doctor/upgrade/
migration/conformance/package 返回一个对应 event；route 先返回 `workflow_skill_resolved`，再返回
零或一个 `workflow_transition_evaluated`；rollback/host operation 以 Receipt/report 为批准记录，
不返回 Kit event。

Event metadata 由 root `result` 决定。进入 eligibility 所需的 identity/context fields 始终存在；
failed/blocked path 尚不可知的字段显式为 null，success 则必须提供证明结果所需的全部字段。
Selected Skill 等价于 success；rejected Skill 必为 failed/blocked 且有稳定 reason。Transition
event 使用 `transition_result`，其 allowed/blocked/rejected 必须与 root result 一致。Package
event 中 `assemble|seal|seal_all` 必须 `action=execute` 且禁止 original-persistence fields；
`operation=report_recover` 必须使用 `action=recover|abandon_unclaimed` 并提供
`original_persistence_state/original_report_present`。

Response events 遵循 command-defined order。Route 先放 Skill resolution，再放唯一 final
transition decision。Event-sequence digest 对顺序不变的 canonical projections 求摘要；projection
固定含 `projection_version`、`event_schema_version`、event name、result、reason code 与 validated
metadata，并排除 volatile IDs/timestamps。

Package report 与 event 不允许自证。不可变 PackageReport 只包含 primary result、确定性
event facts、artifact facts、trust facts、Gate inputs/results 与 `artifact_complete`；不包含自身
persistence outcome 或 official-release eligibility。完整的原 package event 是另一个不可变
occurrence record。外部 validation result 从精确的磁盘 report/event、occurrence journal、trust、
source/conformance/provenance Gates 及所需 authorized observation result 推导 persistence 与
official eligibility。

`assemble` 永远不是 official。`seal` 或 `seal_all` 只有在 primary operation 成功、artifact
完整、trust verified、全部 release Gates 通过，且原 report/event 具有 durable verified
publication record 时才是 official。`report_recover` 可以为原 seal occurrence 恢复这些条件，
但自身永远不是 official package operation。Abandonment 不生成 PackageReport，也不能让 artifact
获得 eligibility。

### §12.4 验收标准

- [ ] 每个 P0 事件在所有成功、失败、冲突和安全停止路径触发，路径覆盖目标为 100%。
- [ ] 单元测试验证事件 Schema、必填字段、枚举和脱敏。
- [ ] 集成测试验证初始化、Doctor、Skill route、升级和 conformance 的事件序列。
- [ ] Codex、Hermes、OpenClaw 分别验证初始化、Doctor、首个 Skill route 和安全停止事件序列。
- [ ] 失败写入观测记录不能把失败操作误报为成功，也不能绕过主流程安全停止。
- [ ] Eligible package path 覆盖成功、失败、冲突、安全停止、report/event 部分发布、并发恢复及
      每个 durable-state boundary 后的恢复。
- [ ] Pre-eligibility request、path 与 output-filesystem failure 不产生 Kit event 或
      PackageReport，固定返回 `events: []`，也不能作为 eligible work 恢复。
- [ ] Official validation 重新读取 durable report、event、journal、trust 与 Gate evidence，绝不
      相信 report 对自身 persistence 或 eligibility 的声明。
- [ ] 事件引用的 Receipt/evidence ID 可以通过本地验证解析。

### §12.5 隐私考量

- 不记录 Prompt 全文、源代码内容、环境变量、凭证、个人姓名、主目录绝对路径或业务数据。
- 项目路径在共享报告中转换为项目相对路径。
- Actor ID 是非秘密审计声明，不应包含邮箱、手机号或认证 Token。
- 本地记录默认由项目控制；任何外部上传必须由 Adapter 单独声明并获得用户选择。
- Fixtures 和发行验证只使用虚构、非个人化、内容中立的数据。

## §13 关联

- 上游定位与路线图：[`docs/roadmap/agent-workflow-kit.md`](../roadmap/agent-workflow-kit.md)
- 前序 PRD：[`docs/prd/core-workflow-stabilization.md`](core-workflow-stabilization.md)
- 当前生命周期：[`docs/workflow/core-lifecycle.md`](../workflow/core-lifecycle.md)
- 当前 Policy：[`config/workflow-policy.json`](../../config/workflow-policy.json)
- V4 活动 Manifest：[`/.workflow/manifest.json`](../../.workflow/manifest.json)
- 产品方向决策：Human owner 已确认项目应从手册转为可交付产品。
- Kanban 豁免：本仓库当前使用 `kanban.md` 指向外部任务系统，V4 PRD 以 Manifest
  `WORKFLOW-KIT-V4` 作为本地任务标识；进入实现前必须绑定正式任务记录或记录明确豁免。
- 原 Graph-only PRD：未确认草案，由本 PRD 取代，不作为后续 Spec 输入。
