# 核心工作流稳定化——影响分析

> **状态**：已确认
> **创建日期**：2026-07-27
> **关联 PRD**：`docs/prd/core-workflow-stabilization.md`
> **关联 Spec**：`docs/specs/core-workflow-stabilization.md`
> **英文原稿**：`docs/impact/core-workflow-stabilization.md`

## 1. 执行摘要

这是一次全仓库稳定化改造，并提供明确的兼容支持。影响范围包括验证架构、工作流
状态定义、示例、测试、CI 和活跃指导内容；不影响外部服务、生产数据、部署系统、
仓库所有权或 Git 历史。

最大的行为变化是：通过验证将要求显式的 `.workflow/manifest.json`。旧式发现机制
只通过迁移命令和兼容包装器保留。

## 2. 受影响组件

### 新增组件

- `config/workflow-policy.json`
- `core/workflow_policy.py`
- `core/workflow_manifest.py`
- `core/workflow_validation.py`
- `core/workflow_evidence.py`
- `core/bilingual_validation.py`
- `core/workflow_types.py`
- `scripts/check_workflow.py`
- `.github/workflows/workflow-ci.yml`
- `.workflow/manifest.json`
- `.workflow/incidents/`
- `docs/platforms/`
- `tests/unit/`、`tests/integration/` 和负向 fixtures

### 修改组件

- `scripts/gate-check.py`：从 Policy 所有者改为兼容包装器。
- `scripts/bilingual_lint.py`：改为修复后语言对验证器的包装器。
- `scripts/retro-check.py`：读取持久化 release/incident 记录，不再把已有 Retro
  文件当成注册表。
- Stage 6、7、8 文档和模板：改为 Candidate/Review/Receipt 生命周期。
- Stage 9、11 文档：改为事故记录优先的 T3 后续机制。
- Stage 0–4 和 Quickstart：引用统一 Tier 规则并使用 Manifest。
- Skills：删除重复 Tier 规则和个人化、运行时特定的 Policy。
- Examples：用可执行制品替换只有 README 的 T2 示例。
- README 和 Changelog：统一当前版本，并准确描述 CI、自检状态。
- `.workflow/tier`：迁移期保留，但 Manifest 建立后不再是权威来源。

## 3. 文档影响

编辑前先把活跃文档分为：

- **规范核心**：包含通用状态、角色、Gate 和不变量。
- **平台映射**：包含 Hermes、Codex、Claude Code 或 OpenClaw 对同一核心的实现。
- **历史文档**：保留；与新模型冲突时标记已被取代，并排除在活跃验证之外。

真实或虚构人名将替换为岗位和情境描述，例如工程师、产品经理、工程负责人、
Human owner 或 Technical reviewer。活跃内容中的个人 Profile ID 和私人主目录路径
将被删除。LICENSE 署名和事实性的仓库归属保持不变。

内容中性扫描覆盖以下活跃区域：

- 根目录文档
- `docs/`
- `skills/`
- `examples/`
- `scripts/`
- `tests/`
- 工作流配置

经过审阅的豁免项以带理由的数据形式存储，不在代码中散落特殊判断。

## 4. 运行时与用户影响

### 现有采用者

兼容期内继续支持现有命令：

```text
python3 scripts/gate-check.py ...
```

命令会显示迁移提示。对于每个必需 Gate 只有一个旧式制品的项目，可以生成建议
Manifest；存在歧义时必须明确选择目标制品。

### 新采用者

新项目从以下内容开始：

- `.workflow/manifest.json`
- 已声明的 Policy 版本
- 精确制品路径
- 基于角色的 Tier 决策

新项目使用 `scripts/check_workflow.py`。

### Reviewer 和 Committer

Reviewer 在 commit 前批准 Candidate ID。Authorized committer 仍通过日常工具执行
commit；工作流工具只验证，不代替执行。

### 平台用户

Hermes 等运行时用户会得到独立映射文档。任何运行时都不是使用核心验证器的前置
依赖。

## 5. 数据与迁移影响

### 新增受版本控制的数据

- 项目 Manifest
- T3 事故记录
- Policy 配置
- 可选的声明式文档语言对元数据

### 独立证据

Candidate Package、Review Decision 和 Commit Receipt 默认放在
`.git/workflow-evidence/`，使 Receipt 能描述某个 commit 而不改变该 commit。
CI 将同一证据导出为构建制品。

### 无破坏性迁移

- 现有文档保留原位置。
- `.workflow/tier` 可以读取，但创建 Manifest 后不再是权威数据。
- 不重写 Git 历史。
- 不删除已有 Retro。
- 迁移默认 dry-run，只有显式要求输出时才写文件。

## 6. 兼容性与破坏性变化

### 有意引入的破坏性行为

- 兼容期结束后，没有 Manifest 的当前项目失败关闭。
- 制品发现存在歧义时，不再选择修改时间最新的文件。
- 未批准的 Tier 降级失败。
- T3 事故超期且缺少 Retro 时失败。
- 指向旧 Candidate 的 Review Decision 不能授权已经变化的 index。
- 双语标题换序或不一致可以被发现，并在 CI 中阻塞。

### 兼容行为

- 现有 CLI 参数映射到新 API。
- 现有旧式目录名仍可读取。
- 现有 `.workflow/tier` 可以作为迁移输入。
- 历史文档仍可浏览。
- 继续提供文本输出；新的稳定 JSON 输出是增量能力。

## 7. 测试影响

测试会重新组织，但不丢失现有覆盖：

- 将 `tests/test_gate_check.py` 迁移到聚焦的单元和集成测试中。
- 新增 Policy Schema、Manifest 路径安全、确定性制品选择、当前工作分类、降级
  审批、T3 缺少 Retro、Candidate 失效、Commit tree 不一致、JSON 报告和兼容行为
  测试。
- 双语测试包含故意缺失语言对和标题顺序错误的用例。
- 使用公开 CLI 执行 T1、T2 fixtures。
- 在 CI 中执行仓库自检。

需要 Git 的测试创建隔离临时仓库，并设置局部测试身份，不使用用户全局 Git 配置。

## 8. 运维影响

- 因增加单元、集成和 fixture 检查，CI 时间会小幅增加。
- 核心检查保持离线，并且只依赖标准库。
- CI 获得稳定检查 ID 和适合注解的 JSON 报告。
- 不引入数据库、网络服务、Secret、端口或部署配置。
- 证据制品在各平台需要保留策略；核心只定义格式。

## 9. 安全与隐私影响

正向变化：

- 拒绝项目根目录外的路径和符号链接
- 删除 Shell 插值
- 报告隐藏绝对项目根路径
- 活跃内容不再发布私人 Profile/路径规则
- 审批以角色表示

残余风险：

- 测试证据自身可能包含 Secret；文档必须要求用户先清理证据
- 独立本地证据不会自动共享；平台侧必须配置保留位置
- 被攻陷的 Git 仓库仍可伪造本地记录，因此平台签名属于映射层的强化能力

## 10. 发布与回滚

分阶段发布：

1. 增加 Policy、引擎、Schema、测试和兼容包装器。
2. 增加可执行 fixtures 和 CI。
3. 迁移本仓库并让自检通过。
4. 更新 Stage 6–8 和 T3 活跃指导内容。
5. 拆分平台映射，并清理活跃内容中的个人信息。
6. 统一版本声明，弃用旧式发现机制。

回滚时保留旧包装器接口。如果必须停用新引擎，可以通过新 commit 恢复上一版 Policy
和包装器行为；已经生成的 Manifest 和证据不会造成破坏。

## 11. ADR 判断

需要 ADR，因为以下两项决策会改变长期架构，不能只依靠实现细节表达：

- ADR-0001：以显式 Manifest 和版本化 Policy 作为唯一事实源。
- ADR-0002：以暂存 Candidate tree 作为 commit 前 Review 锚点，并使用独立
  Commit Receipt。

在 Design Gate 通过前，两项 ADR 保持 proposed 状态。

## 12. 确认

状态：已于 2026-07-27 随技术规格一起确认。
