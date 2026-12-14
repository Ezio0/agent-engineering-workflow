# ADR-0003：Canonical Kit Compilation 与声明式 Adapter Boundary

> **状态**：accepted
> **日期**：2026-08-12
> **决策者**：human owner；independent technical reviewer

## 背景

V4 必须为 Codex、Hermes、OpenClaw 交付同一套 workflow 产品，同时不能产生三份持续漂移的
实现。仓库目前已有机读 lifecycle Policy，但 handbook、Skills 与平台说明仍有重叠。在增加
Graph routing、packaging 与 project adoption 前，必须确定长期 authority boundary。

## 选项

### 选项 A：继续以 handbook 为主要事实源

通过选择和复制文档/Skills 生成 package。方式熟悉，但行为仍隐式且无法机械验证。

### 选项 B：每个平台维护独立 native source tree

为三个平台分别维护 Skills、templates 与 rules。平台适配直接，但会复制 Tier、Gate、evidence
与 authority semantics，无法证明等价性。

### 选项 C：通过 thin Adapters 编译声明式 canonical sources

以 Policy、Graph、Catalog、schemas、canonical thin Skills 与 templates 为 authority，由 Kit
Manifest 绑定。平台 descriptor 只声明 discovery、precedence、activation、invocation、
compatibility 与 degradation。

## 决策

选择 C。Canonical machine-readable sources 是 authority；Skills、platform Adapters、project
installation、documentation 与 packages 都是经过验证的 projections。

## 理由

该模型让三个当前平台共享完全相同的 lifecycle semantics，支持 deterministic generation 与
coverage validation，并把平台差异放在数据而不是 engine branches 中。它也让产品可安装，
同时避免生成物或历史手册成为并列事实源。

## 后果

正面影响：

- 一次变更可以同时验证三个平台。
- Catalog/Graph coverage 可机械测试。
- 第三方 Adapter 可以实现稳定声明式契约。
- Generated drift 与 active historical reference 会 fail closed。

负面影响：

- Canonical schemas 与 compatibility rules 需要严格 versioning。
- 平台原生能力可能必须明确标记 `mapped`、`human_required` 或 `unsupported`。
- 现有长 Skills 与 handbook links 需要迁移和 archive 工作。

风险与缓解：

- Descriptor 可能错误描述 runtime：要求 native probe、effective-origin check、conformance
  fixture 与 minimum-version Gate。
- Canonical sources 仍可能漂移：在 `workflow-kit.json` 中按 version/digest 绑定每个组件，并
  拒绝 generated input。

## 关联

- [V4 已确认 Spec §4–§6](../specs/workflow-kit-v4-zh.md)
- [V4 Impact Analysis §2–§5](../impact/workflow-kit-v4-zh.md)
- [V4 PRD US-3、US-4、US-7、US-8](../prd/workflow-kit-v4-zh.md)
- 保留 ADR-0001，不替代它。
