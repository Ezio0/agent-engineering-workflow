# ADR-0004：Plan-Bound Authority 与 Recoverable Mutation

> **状态**：accepted
> **日期**：2026-08-12
> **决策者**：human owner；independent technical reviewer

## 背景

V4 会安装/升级 project files，也可能激活用户明确选择的 host configuration。Command invocation、
actor string、saved Plan 或 Prompt confirmation 都不是 durable authorization。多文件 replace 还会
产生 crash windows，可能已消费 authority 却没有 truthful evidence，或留下部分更新的项目。

## 选项

### 选项 A：每次写入前即时 Prompt

询问当前 terminal user 后替换文件。实现简单，但批准不绑定 exact content，不能安全支持 CI，
crash/replay semantics 也很弱。

### 选项 B：带 consumed flag 的 mutable Grant

创建 approval record，使用后更新。这会产生 race，以及 mutation 与标记 Grant consumed 之间的
歧义 crash window。

### 选项 C：Immutable Plan/Grant、exclusive consumption 与 WAL

把 immutable Grant 绑定 exact deterministic Plan；以 exclusive create 单次 reserve；持久化
operation bundle 与显式 WAL states；journal 每个 target；用 deterministic Receipt 关闭流程。

## 决策

所有 authorized operation 都选择 C，包括 read-only host probe。Project mutation、host reads 与
host activation 分别使用独立 scope 的 Plan/Grant。

## 理由

Exclusive immutable consumption 不修改 approval fact 就能防 replay。`CLAIMED → PREPARED →
APPLYING → FINALIZING → APPLIED` 与每 target `PENDING/DONE` 让全部 crash state 可检测、可
reconcile。Deterministic Receipt 让 finalization 幂等并保持 evidence 真实。

## 后果

正面影响：

- Authority 绑定 exact targets、digests、operation、role 与 time。
- 同一 Grant 的并发或重复使用在未规划操作前失败。
- Recovery 能区分 desired、preimage 与第三方内容。
- Host observation 与 mutation 有独立 human-visible boundary。

负面影响：

- 即使 read-only authorized probe 也会写本地 evidence 与 Receipt。
- Adopted project 会保留 operation bundle、preimages 与 consumption records。
- 实现必须处理 supported filesystems 上的 fsync/exclusive-create behavior。

风险与缓解：

- Reservation 与 journal 之间崩溃：`recover` 从 verified bundle 重建 `CLAIMED`；Doctor 严格
  只读并阻断其他 mutation。
- Lock 晋升后崩溃：先幂等 create/verify deterministic Receipt，再标记 `APPLIED`。
- Recovery 中第三方修改 target：停止 mutation，输出 exact backup、staged、conflicting paths
  供人工恢复。

## 关联

- [V4 已确认 Spec §4.5、§5.5、§6.1、§8、§10](../specs/workflow-kit-v4-zh.md)
- [V4 Impact Analysis §3、§7、§10](../impact/workflow-kit-v4-zh.md)
- [V4 PRD US-2、US-5、US-6](../prd/workflow-kit-v4-zh.md)
- 补充 ADR-0002 的 immutable Candidate boundary。
