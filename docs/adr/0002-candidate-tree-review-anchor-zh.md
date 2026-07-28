# ADR-0002：以 Candidate Tree 作为 Commit 前 Review 锚点

> 状态：accepted
> 日期：2026-07-27
> 决策负责人：项目维护者
> 英文原稿：`docs/adr/0002-candidate-tree-review-anchor.md`

## 背景

当前活跃工作流同时规定：Task Report 在 commit 后产生；Review 需要真实 Commit
SHA；Commit 又要求先有 APPROVED Review Decision。这三条无法共同组成一个无环
流程。

Review 锚点必须在 commit 前存在、保持不可变，并能让最终 commit 证明它包含的正是
已经批准的内容。

## 考虑过的方案

### 方案 A：先 Commit，再 Review

可以保留当前基于 SHA 的证据，但违反 Review-before-commit 边界。事后 revert
被拒绝的 commit 并不等于阻止它发生。

### 方案 B：Review 普通 Patch 文件

SHA-256 Patch 摘要简单且可移植，但 Patch 应用依赖 base 状态，也不能直接证明
最终 Commit tree。

### 方案 C：Review 暂存 Git Tree 和摘要证据

Candidate 记录 base commit、暂存 tree object ID、full-index binary patch 摘要、
Target Files 和测试证据摘要。最终 commit 可以通过比较 parent 和 tree 进行证明。

### 方案 D：创建临时 Commit，并在 Review 后 rewrite/reset

虽然可以获得 SHA，但会引入历史修改、混乱的审计语义和破坏性恢复路径。

## 决策

采用方案 C：Review 不可变的暂存 Candidate tree，然后验证授权 commit，并生成
独立 Commit Receipt。

## 理由

- Git tree 相等能够证明 Commit 内容与批准内容一致。
- Base commit 防止 Candidate 静默移动到其他 parent。
- SHA-256 证据摘要不依赖仓库使用的 Git 对象格式。
- 工作流不再需要先 Commit 才能批准。
- 独立 Receipt 避免要求某个 Commit 包含记录其最终 SHA 的文件这一不可能条件。

## 后果

正向影响：

- Stage 6–8 变成无环、可验证的状态机。
- Review 后任何内容变化都会使审批失效。
- Authorized committer 继续位于引擎之外。
- 证据可以映射到本地、Hermes、代码托管平台或 CI 存储。

负向影响：

- Candidate 生成要求 Git 和准备好的 index。
- 独立证据需要明确的保留和导出策略。
- Merge commit 和 rebase 后必须重新生成 Candidate，不能复用旧审批。

风险与缓解：

- Index 可能包含无关文件。Candidate 生成时校验已声明 Target Files 边界。
- `.git` 丢失会导致本地证据丢失。CI 上传证据，平台映射定义持久存储。
- Reviewer 可能批准旧内容。Review Decision 记录 Candidate ID，Receipt 校验拒绝
  所有不一致。
- Git 对象格式可能不同。Candidate 记录对象格式，并把 Git 对象 ID 与 SHA-256
  证据摘要分别处理。

## 关联

- Spec §4.6–4.8：`docs/specs/core-workflow-stabilization.md`
- PRD US-2、FR-2：`docs/prd/core-workflow-stabilization.md`
- 相关 ADR：`docs/adr/0001-manifest-driven-workflow-validation.md`

## 确认

状态：已于 2026-07-27 通过 Design Gate。
