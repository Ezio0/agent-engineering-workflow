# 核心工作流稳定化——技术规格

> **状态**：已确认
> **负责人**：项目维护者
> **创建日期**：2026-07-27
> **关卡**：测试设计或编码前必须通过技术设计确认
> **英文原稿**：`docs/specs/core-workflow-stabilization.md`

## §1 概述

本次改造将手册中的核心约束转化为平台无关、由 Manifest 驱动的验证系统。

整体设计由四部分组成：

1. 使用版本化 JSON Policy，统一定义 Tier 要求、分类输入、制品类型和截止时间。
2. 使用项目自己的 Manifest 标识当前任务、Tier 决策和精确制品；验证器不再根据
   目录内容或文件修改时间进行猜测。
3. Review 绑定到不可变的 Git 候选树和 SHA-256 证据摘要；最终 commit 必须与
   候选树一致，并生成 Commit Receipt。
4. 平台映射说明 Hermes 等运行时如何实现通用角色、审批边界和证据存储，而不改变
   核心策略。

```text
工作流 Policy ──┐
                 ├── 验证器 ──> 文本/JSON Gate 报告
项目 Manifest ──┤
                 └── 候选包生成器 ──> Review ──> Commit 验证器
事故记录 ───────────────────────────> T3 截止时间审计

平台映射 ── 只把运行时能力映射到通用角色
```

实现仅使用 Python 标准库，并支持离线运行。

## §2 目标

- 消除 Stage 6–8 的 commit/review 循环依赖。
- 将 Tier 要求和阈值变成可配置数据。
- 显式、确定性地选择制品。
- 通过持久化事故记录发现缺失的 T3 后续材料。
- 为人工和 CI 提供有效的文本及 JSON 输出。
- 为 `.workflow/tier` 和现有 `scripts/gate-check.py` 入口保留兼容路径。
- 让活跃指导内容使用岗位角色，并保持平台中立。
- 为 Hermes 等运行时提供独立、具体的平台映射。
- 修复双语结构验证，并用负向测试验证其有效性。
- 提供可执行的 T1、T2 fixture，并让仓库自检真实可信。

## §3 非目标

- 构建调度器、Agent Runtime、部署引擎或托管服务。
- 替代代码托管平台的评审系统。
- 自动执行 commit、push、merge 或 deploy。
- 在通用工作流中编码个人 Profile 的权限。
- 重写历史 Git commit 或删除历史文档。
- 在运行时要求第三方 JSON Schema 或 YAML 库。
- 在本次改造中转换全部历史文件名。

## §4 架构

### 4.1 模块边界

新的引擎代码放在 `core/`：

| 模块 | 职责 |
|---|---|
| `workflow_policy.py` | 加载、验证并提供版本化 Policy 数据 |
| `workflow_manifest.py` | 加载、验证并解析项目相对路径 |
| `workflow_validation.py` | 执行 Tier、制品、审批、事故和仓库 Gate |
| `workflow_evidence.py` | 构建候选证据并验证 Commit Receipt |
| `bilingual_validation.py` | 配对声明的译文并比较标题结构 |
| `workflow_types.py` | 定义不包含策略数值的结果和领域类型 |

CLI 适配器放在 `scripts/`：

| 入口 | 职责 |
|---|---|
| `check_workflow.py` | 提供 `check`、`classify`、`candidate`、`receipt`、`migrate` 命令 |
| `gate-check.py` | 保留兼容性的包装器，并输出弃用提示 |
| `bilingual_lint.py` | 双语验证的轻量包装器 |

引擎模块通过参数接收全部策略值和环境路径。Tier 阈值、私人路径、用户 Profile
和平台命令不得出现在引擎代码中。

### 4.2 配置边界

默认 Policy 位于 `config/workflow-policy.json`，内容包括：

- `schema_version` 和 `policy_version`
- Tier 顺序，以及某 Tier 属于常规通道还是紧急通道
- 每个 Tier 要求的制品类型和审批角色
- 每个 Tier 要求的测试和 Review 边界
- 分类规则及其可配置阈值、路径匹配器
- 事故后续材料的截止时间
- 双语验证的包含范围、排除范围、后缀和豁免
- 兼容行为和弃用策略

出现未知 Schema 版本、重复 Tier、未知制品类型、非法阈值或必填字段缺失时，
Policy 加载必须失败关闭。

### 4.3 项目 Manifest

规范 Manifest 为 `.workflow/manifest.json`。它随项目提交，用于标识一个当前交付
任务：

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

这个示例只说明结构，不提供策略值。制品键和要求由所选 Policy 校验。

规则如下：

- 路径必须是项目相对路径，并且解析结果位于项目根目录内。
- 指向项目根目录以外的符号链接必须拒绝。
- 每个必需制品都必须显式命名。
- 同一制品类型可以列出多个语言版本。
- 未声明文件不能静默替换已声明文件。
- Manifest 的工作流版本必须与 Policy 版本兼容。
- Policy 要求的每个角色都必须映射到明确执行者身份。
- Target Files 使用项目相对路径，并限定实时 Tier 检查和 Candidate 生成范围。

### 4.4 Tier 解析

分类器按照以下优先级检查调用方指定的变更范围：

1. 显式传入的 `--base <revision>`。
2. Manifest 中声明的 `change_base`。
3. 与配置的默认分支之间的 merge base。
4. 本地工作场景下的 `HEAD`、暂存、未暂存和未跟踪项目文件。

它不会再把 `HEAD~1` 隐式当成当前工作。

分类器返回建议 Tier 和判断证据。只有满足以下任一条件时，声明 Tier 才决定实际
验证通道：

- 声明 Tier 与建议 Tier 相同或更加严格；
- 降级包含理由，并由 Policy 授权的角色批准。

T3 是紧急通道，不是高于 T2 的普通等级。使用 T3 必须存在符合资格要求的事故记录。

### 4.5 Gate 执行

验证器按以下顺序执行：

1. 加载并验证 Policy。
2. 加载并验证 Manifest。
3. 解析 Tier 决策。
4. 解析已声明制品。
5. 校验制品结构、审批、上游引用和 Tier 特定义务。
6. 审计事故后续材料的截止时间。
7. 在相应阶段已经声明时，校验 Candidate、Review 和 Receipt 状态。
8. 从同一个结果模型输出文本或 JSON。

每个结果都有稳定的检查 ID。人工可读文案可以调整，而不会破坏 CI 消费方。

### 4.6 Candidate Package

候选包生成针对 Git index 操作，不执行 commit：

1. 确认 `HEAD` 与预期 base commit 相同。
2. 确认暂存路径与声明的 Target Files 边界完全一致。
3. 使用 `git write-tree` 写出暂存树。
4. 生成从 base commit 到暂存树的 binary full-index patch。
5. 使用 SHA-256 对 patch 和已声明测试证据文件计算摘要。
6. 绑定 index 中的 Manifest 哈希、Task、Tier、角色执行者和目标文件。
7. 对候选 payload 进行规范化序列化并计算 `candidate_id`。

摘要 payload 包括：

- Task ID、Policy 版本、声明 Tier 和实现者身份
- Manifest 路径、SHA-256、工作流版本、角色分配和目标文件
- base commit
- Git 对象格式和候选树对象 ID
- Target Files
- patch SHA-256
- 测试命令记录及证据文件 SHA-256

创建时间和本地绝对路径不进入摘要。稳定的执行者身份进入摘要，因此身份变化会生成
新的 Candidate。

默认本地证据目录是：
`.git/workflow-evidence/<task-id>/<candidate-id>/`。这样不会改变候选树。调用方可以
配置其他证据存储位置，CI 则上传同一目录作为构建制品。

### 4.7 Review Decision

Review Decision 是独立 JSON 记录，包括：

- Task ID
- Candidate ID
- Reviewer 角色
- Reviewer 执行者身份和 Review ID
- 结果：`APPROVED`、`CHANGES_REQUESTED` 或 `BLOCKED`
- 已检查项目和证据指针
- 决策时间

当 Policy 要求独立 Review 时，Reviewer 必须与实施方分离，且 Reviewer actor ID
必须与已绑定 Manifest 中的角色分配完全一致。任何 Manifest、index、base commit、
测试证据或候选 payload 的变化都会生成新的 Candidate ID，并使原审批失效。

通用模型只要求角色分离，不规定某个人或运行时 Profile。平台映射负责说明如何将
平台审批事件导出为此记录。

### 4.8 Commit 与 Commit Receipt

工具永不执行 `git commit`。授权提交者完成 commit 后，`receipt` 命令验证：

- 存在针对该 Candidate ID 的 APPROVED Review Decision
- Candidate ID 和 Review ID 与其规范化 payload 一致
- Reviewer 角色、指定 actor 和执行者分离符合 Policy 与 Manifest
- 提供的 committer actor 与 Manifest 的 `authorized-committer` 一致
- commit 的 parent 是预期 base commit
- commit tree 与 candidate tree 相同
- Git 对象格式和对象 ID 有效
- Review 后没有 Target 内容发生变化

随后生成独立的 Commit Receipt，内容包括：

- Candidate ID
- Commit SHA
- Commit tree ID 和 parent
- 验证结果
- 授权提交者角色
- Manifest 哈希和授权提交者 actor ID
- Policy 版本和时间

Receipt 存放在证据目录中，而不放进它所描述的 commit，从而避免自引用 commit。
平台映射可以进一步把它附加到 PR、Check Run、Issue 或不可变制品存储。

Actor ID 是可审计的证据声明，不构成对 CLI 调用者的密码学认证。需要身份真实性证明的
平台必须在外部认证审批和提交边界。

### 4.9 T3 事故注册表

每个 T3 事件都从 `.workflow/incidents/<incident-id>.json` 开始，并且必须在紧急
改动前创建。必填字段包括：

- Incident ID 和开始时间
- 严重级别和影响摘要
- 使用 T3 的资格说明
- Owner 角色和 Reviewer 角色
- 根据 Policy 计算的后续截止时间
- 关联的 Candidate、Commit、Retro、ADR 和 Fix-forward 制品
- 生命周期状态

审计首先枚举事故记录，因此“事故已经超期但没有任何 Retro 文件”的情况也会失败，
不会从扫描中消失。

### 4.10 双语结构

修复后的验证器把语言对表示为 `(logical_key, en_path, zh_path)`；它不会先剥离语言
后缀，又错误地要求已剥离的路径继续包含语言后缀。

语言对发现支持：

- 在项目 Manifest 中显式声明的语言对
- 迁移期内的 `_en/_zh` 和 `.en/.zh` 旧式兄弟文件

验证器比较有序的标题级别和规范化结构位置，而不只是标题数量总和。Policy 控制
扫描范围和命名豁免。单元测试会包含故意缺少语言对、标题换序和标题缺失的场景。

### 4.11 平台映射

通用 Policy 和引擎模块只使用这些规范角色：

- Human owner
- Product reviewer
- Technical reviewer
- Authorized committer
- Coordinator agent
- Worker agent

运行时资料放在 `docs/platforms/`：

- `hermes.md`
- `codex.md`
- `claude-code.md`
- `openclaw.md`
- `mapping-template.md`

每个平台映射说明能力边界、审批采集、候选包交接、证据存储和不支持的操作。平台映射
可以使用运行时概念，但不能引入不同的 Tier 定义或工作流状态机。

### 4.12 CI

`.github/workflows/workflow-ci.yml` 执行：

- 单元测试
- 集成测试
- T1 fixture 验证
- T2 fixture 验证
- 负向 fixture 验证
- 双语正向和负向测试
- Policy/Manifest Schema 校验
- 仓库自检

CI 使用与采用者相同的公开 CLI 和默认 Policy。覆盖能力等价后，现有只执行双语
Lint 的 workflow 将退出。

## §5 数据模型

### 5.1 Policy

已发布 Policy 版本内的数据不可变。行为变化要求新的 `policy_version`；Schema
结构变化还要求新的 `schema_version`。

引擎通过类型化访问器暴露 Policy。调用方不能直接读取未经校验的原始阈值。

### 5.2 验证结果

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

文本输出从这一模型渲染。

### 5.3 生命周期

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

`CHANGES_REQUESTED` 返回 `IMPLEMENTING`，并使之前的 Candidate 审批失效。
`BLOCKED` 保留证据，并要求显式解除阻塞。

### 5.4 兼容数据

`migrate` 读取 `.workflow/tier` 和旧式 Gate 目录，但不会在多个候选文档之间替用户
做选择。只有每个必需制品都能唯一解析时，它才写出建议 Manifest；否则列出候选项，
由人工明确选择。

## §6 API 接口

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

API 根据需要通过依赖参数接收路径、时钟和命令执行器，以便测试保持确定性。

### 6.2 CLI

```text
check_workflow.py check     --project-root PATH [--manifest PATH] [--policy PATH] [--format text|json]
check_workflow.py classify  --project-root PATH [--base REV] [--format text|json]
check_workflow.py candidate --project-root PATH --implementer-id ID --target PATH --evidence COMMAND=PATH
check_workflow.py review    --project-root PATH [--manifest PATH] --candidate FILE --reviewer-role ROLE --reviewer-id ID --outcome OUTCOME
check_workflow.py receipt   --project-root PATH [--manifest PATH] --candidate FILE --review FILE --committer-id ID --commit REV
check_workflow.py migrate   --project-root PATH [--dry-run]
```

退出码：

- `0`：操作完成，所有阻塞检查通过
- `1`：输入有效，但一个或多个阻塞检查失败
- `2`：参数、Schema、Policy 或 Manifest 无效
- `3`：Git 或证据操作失败

兼容期内，`gate-check.py` 把现有参数映射到 `check`。

## §7 错误模型

错误结构为：

```text
check_id + severity + subject + message + remediation
```

错误类别：

- `CONFIG_*`：Policy 无效或不兼容
- `MANIFEST_*`：Manifest 缺失、无效、歧义或不安全
- `TIER_*`：分类无效或降级未获批准
- `ARTIFACT_*`：制品缺失、格式错误、未签字或上游断开
- `CANDIDATE_*`：index 改变、摘要错误、目标文件越界或 base 过期
- `REVIEW_*`：Decision 缺失、不独立、过期或未批准
- `RECEIPT_*`：parent/tree 不匹配或 commit 未知
- `INCIDENT_*`：T3 资格无效或后续材料超期
- `BILINGUAL_*`：语言对缺失或结构不一致

失败不会修改 index、worktree、Manifest 或证据目录。唯一例外是显式要求写入且已经
原子完成的 Candidate/Receipt 操作。

## §8 失败模式

| 失败 | 系统行为 | 恢复方法 |
|---|---|---|
| Policy 缺失或格式错误 | Exit 2，不执行验证 | 恢复或选择有效 Policy |
| Manifest 缺失 | 失败关闭，并提示迁移命令 | 生成并确认 Manifest |
| 多个旧式制品 | 列出全部候选，不做选择 | 显式声明路径 |
| Candidate 后 worktree 改变 | Candidate 过期 | 重新暂存、生成并 Review |
| Base commit 移动 | Receipt 验证失败 | Rebase 后重新生成并 Review |
| Review 指向旧摘要 | Commit 被阻止 | Review 当前 Candidate |
| Commit tree 不一致 | Receipt 失败 | 不接受该 commit，创建修正 commit |
| 证据写入中断 | 删除临时文件，不保留半成品 | 重试 |
| 事故缺少 Retro | 截止前通过，截止后失败 | 完成并关联 Retro |
| Runtime 无法导出审批 | 平台映射标记不支持 | 人工生成独立 Decision |

## §9 性能预算

- 普通本地文件系统上的 Policy 和 Manifest 加载低于 100 ms。
- 文档验证复杂度与已声明制品字节数线性相关。
- Candidate 生成复杂度与 patch、证据大小线性相关。
- 对本仓库规模，普通本地 `check` 在不执行测试时低于 2 秒。
- 核心验证禁止网络调用。
- 大于 Policy 所配置限制的证据文件采用流式计算摘要。

用于强制执行的性能数值放在 Policy 或测试配置中，不放在引擎常量中。

## §10 安全与隐私

- 所有路径都相对项目根目录解析并验证。
- 拒绝路径穿越和指向根目录以外的符号链接。
- Git 使用参数数组和 `shell=False` 调用。
- 不把 Manifest 内容插入 Shell 命令。
- 报告中隐藏绝对项目根路径。
- 不持久化环境变量、Token、私人路径、Profile ID 或任意命令输出；显式提供为证据
  的内容除外。
- 证据使用 SHA-256；Git 对象 ID 单独记录，不作为 Candidate 证据摘要。
- 使用限制性本地权限原子创建证据文件。
- Candidate 和 Receipt 命令不执行 commit、push、merge、deploy 或删除操作。

## §11 开放问题

Design Gate 前不存在阻塞性开放问题。

需要确认两项长期决策：

- ADR-0001：使用版本化 Policy 和显式项目 Manifest。
- ADR-0002：Review 暂存 Git tree，并使用独立证据和 Receipt。

初始 Policy 数值和兼容期结束版本属于发布配置决策。调整这些数据不需要改变引擎
逻辑，但会在实施计划和测试中明确。

## §12 关联

- PRD：`docs/prd/core-workflow-stabilization.md`
- Impact Analysis：`docs/impact/core-workflow-stabilization.md`
- Impact Analysis 中文版：`docs/impact/core-workflow-stabilization-zh.md`
- ADR-0001：`docs/adr/0001-manifest-driven-workflow-validation.md`
- ADR-0002：`docs/adr/0002-candidate-tree-review-anchor.md`
- 现有验证器：`scripts/gate-check.py`
- 现有双语验证器：`scripts/bilingual_lint.py`
- 现有 Stage 6：`docs/06-implementation/_index_zh.md`
- 现有 Stage 7：`docs/07-review/_index_zh.md`
- 现有 Stage 8：`docs/08-commit/_index_zh.md`

## 技术设计确认

状态：Human owner 已于 2026-07-27 确认。
