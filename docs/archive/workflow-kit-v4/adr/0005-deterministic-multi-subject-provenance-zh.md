# ADR-0005：Deterministic Multi-Subject Release Provenance

> **状态**：accepted
> **日期**：2026-08-12
> **决策者**：human owner；independent technical reviewer

## 背景

V4 必须从同一个 reviewed source tree 为三个 Adapters 生成 official packages。Conformance 必须
测试即将 seal 的 exact payload；provenance 必须覆盖全部平台 subjects；任何 record 都不能 hash
自身或 downstream archive。Official status 还需要超越内部 checksum 的 publisher trust。

## 选项

### 选项 A：先 build ZIP，再把 archive digest 嵌入 provenance

看似直接，但嵌入 provenance 会改变 ZIP，从而改变 digest，产生 circular dependency。

### 选项 B：三个 Adapter 共用一个 payload provenance claim

Release command 更简单，但无法证明分别测试了哪个 Codex、Hermes、OpenClaw payload/report pair。

### 选项 C：Seal archive 前创建 ordered multi-subject provenance

先 assemble deterministic payloads，再对每个 payload digest 运行 conformance；创建每 Adapter 一个
sorted subject 的 provenance statement；detached sign；最后 seal archives 并输出 detached archive
checksums。

## 决策

选择 C。`PackageSetRequest` 是 single/three-adapter provenance 与 sealing 的显式 cardinality
contract。

## 理由

该有序 graph 无环、可复现，并精确说明测试了什么。它支持 atomic three-platform release Gate，
而不会假装不同 Adapter payload 共用 digest。Detached signature 提供 configured publisher trust，
又不会让 signature bytes 自引用。

## 后果

正面影响：

- 每个 package 对应一个 Adapter、一个 payload digest 及其 reports。
- `package seal --all` 在生成 partial official output 前拒绝缺失、重复、stale 或 mismatched subject。
- 重复 builds 可证明 payload/archive bytes 完全确定。
- Local-untrusted 与 official artifacts 有明确、可验证的 trust class。

负面影响：

- Packaging 是 staged workflow，不是一个 opaque command。
- Release 需要分别保留 payload manifests、reports、provenance、signatures 与 detached checksums。
- External signer/verifier latency 需要显式 timeout handling。

风险与缓解：

- 半套 signature 参数可能产生歧义 trust：signature/trust root 必须一起出现或一起省略。
- 某一平台可能静默落后：`--all` 要求恰有 Codex、Hermes、OpenClaw subjects，任一失败阻断全部。
- Archive tools 可能不同：通过 Kit Manifest 固定 paths、timestamps、modes、line endings、member
  order 与 compression settings。

## 关联

- [V4 已确认 Spec §5.5–§5.6、§6.4](../specs/workflow-kit-v4-zh.md)
- [V4 Impact Analysis §3.3、§7、§8](../impact/workflow-kit-v4-zh.md)
- [V4 PRD US-7、US-8](../prd/workflow-kit-v4-zh.md)
- 保留 ADR-0002 的 reviewed-tree provenance input。
