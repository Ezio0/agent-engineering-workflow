# ADR-0001：Manifest 驱动的工作流验证

> 状态：accepted
> 日期：2026-07-27
> 决策负责人：项目维护者
> 英文原稿：`docs/adr/0001-manifest-driven-workflow-validation.md`

## 背景

当前验证器把 Tier 定义和阈值写在 Python 中，通过目录约定寻找文档，并在存在多个
候选时选择修改时间最新的文件。文档和 Skills 还分别重复了相关规则。

这会造成验证结果不确定、内容漂移，以及数据值与引擎逻辑混合。一个存在多个版本或
译文的项目，可能针对错误文档通过验证。

## 考虑过的方案

### 方案 A：保留约定式发现，只收紧文件名规则

迁移成本最低，但文件名仍无法表达当前任务、已批准的 Tier 降级、事故状态或明确的
语言对，也无法解决 Policy 分散问题。

### 方案 B：使用项目 Manifest，但继续把 Tier 规则放在 Python 中

制品选择可以确定，但阈值和义务仍是嵌在代码中的业务数据，文档与引擎仍容易漂移。

### 方案 C：使用显式 Manifest 和版本化 Policy

Manifest 标识项目状态和制品；Policy 定义 Tier 要求及分类输入；引擎代码只负责
计算已经校验的数据。

## 决策

采用方案 C：以 `.workflow/manifest.json` 和版本化 JSON Workflow Policy 作为
验证的权威输入。

## 理由

- 显式选择具有确定性且可审计。
- Python 标准库原生支持 JSON，并可进行规范化输出。
- Policy 数值可以演进，而无需修改通用算法。
- 稳定 Schema 支持 CI 输出和迁移工具。
- 该模型可以表达事故、审批和平台映射，不需要从 prose 或修改时间推断状态。

## 后果

正向影响：

- 文档、Skills、fixtures 和 CI 可以针对同一个 Policy 检查。
- 项目明确声明制品和 Tier 决策。
- 缺失状态失败关闭，并给出可执行诊断。
- 个人和环境特定数据留在引擎逻辑之外。

负向影响：

- 现有项目需要迁移 Manifest。
- 必须维护 Policy/Schema 兼容性。
- 维护者必须把 Policy 变化当作产品行为变化进行 Review。

风险与缓解：

- 过期 Manifest 可能指向旧制品。验证器检查文件存在性、上游一致性、Policy
  兼容性和任务身份。
- 手工编辑 JSON 可能出错。CLI 提供校验和迁移诊断。
- 迁移期可能存在两个来源。一旦 Manifest 存在，它就是权威；旧式发现不得覆盖。

## 关联

- Spec §4.2–4.5：`docs/specs/core-workflow-stabilization.md`
- PRD FR-3、FR-4：`docs/prd/core-workflow-stabilization.md`
- 相关 ADR：`docs/adr/0002-candidate-tree-review-anchor.md`

## 确认

状态：已于 2026-07-27 通过 Design Gate。
