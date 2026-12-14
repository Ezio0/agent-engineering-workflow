# 平台无关核心生命周期

> 状态：规范
> Policy：`config/workflow-policy.json`（版本 4.0.0）
> 生命周期版本：4.0.0
> 英文版本：[core-lifecycle.md](core-lifecycle.md)

4.0.0 把工作流改为精简的规范库。Candidate 与 Commit Receipt 改为可选的证据工具；
通过 delivery graph 自动推进文档闸门的机制已归档。Tier 闸门、独立评审，以及不可逆
动作必须明确授权，这几条仍是强制要求。

## 1. 角色

核心工作流只使用角色，不使用人名或运行时 Profile ID：

- **Human owner**：批准产品范围、例外的 Tier 决定，以及每一个不可逆动作。
- **Product reviewer**：批准用户价值和验收条件。
- **Technical reviewer**：独立评审技术证据。
- **Authorized committer**：在明确授权后执行 commit。
- **Coordinator agent**：分派任务、汇总证据。
- **Worker agent**：在边界内实现任务，不扩大自身权限。

只有所选 Policy 允许时，同一个人或系统才能兼任多个角色。Policy 要求分离时，
实现与独立评审必须由不同主体完成。

## 2. 规范 Tier 约定

可执行要求只存放在 `config/workflow-policy.json`。

| Tier | 用途 | 最低流程 |
|---|---|---|
| T0 | 直接、有边界的维护 | 登记 → 修改 → 测试 → 评审边界 → 提交边界 |
| T1 | 小功能或单模块改动 | Lean scope + 验收条件 + 关键旅程 → 实现/测试 → 评审 → 提交 |
| T2 | 跨模块、接口、schema 或大改动 | Positioning → PRD → Spec → Plan → Test Plan → 实现/测试 → 评审 → 提交 → Retro |
| T3 | 符合条件的线上紧急情况 | 事故记录 → 聚焦修复/测试 → 独立批准 → 提交 → 有截止期的 Retro/ADR/后续修复 |

自动分级只是建议。降级必须在项目 Manifest 中写明原因、批准角色和批准时间。校验会
重新计算当前工作区的分级；若 Manifest 记录的建议低于实时结果，校验失败。

Policy 要求的每个角色都必须在 Manifest 中对应到具体的执行者标识。占位符不能通过
校验。

## 3. 交付流程

```text
DRAFT
  → GATES_APPROVED
  → IMPLEMENTING
  → VERIFIED
  → REVIEW_APPROVED
  → COMMITTED        （仅在明确授权后）
  → RETRO_COMPLETE   （T2 与 T3）
```

`CHANGES_REQUESTED` 回到 `IMPLEMENTING`，并使之前的批准失效。`BLOCKED` 保留证据，
需要明确的解除决定。

文档闸门（Positioning、PRD、Spec、Plan、Test Plan）由人工签字或独立评审者的 PASS
通过。把人工闸门换成自动评审，必须先得到 Human owner 的明确批准。

## 4. 实现与验证

实现遵循已批准的范围、Plan 和 Test Plan：

1. 只修改声明的 Target Files。
2. 先写或更新测试，再实现对应行为。
3. 运行 Tier 和项目要求的检查，并保留结果。
4. 在任何不可逆动作之前停下。

## 5. 评审

Technical reviewer 评审目标边界、验收证据、测试、偏差和未决问题。Policy 要求独立
评审时，评审者必须不同于实现者；作者自评不能作为替代。结论为以下之一：

- `APPROVED`
- `CHANGES_REQUESTED`
- `BLOCKED`

批准只覆盖被评审的改动，从不授权 push、merge、部署、发布、对外发送或其他无关改动。

## 6. 不可逆动作

commit、push、merge、部署、发布和对外通信，每一项都需要 Human owner 的明确授权。
测试通过或评审批准都不等于授权。工作流引擎从不执行这些动作。

每个支持的编码工具都应以确定性方式执行共享的不可逆命令清单（例如通过工具调用前的
hook），使这条边界不只依赖文字指令。

## 7. 可选的 Candidate 与 Commit Receipt

需要防篡改提交证据的项目，可以使用 `scripts/check_workflow.py` 中的 Candidate 工具：

- `candidate` 把暂存的 Git tree、base commit、Target Files、测试证据、Tier 和
  Manifest 哈希绑定为规范的 Candidate ID；
- `review` 为该 Candidate ID 记录 Review Decision；
- `receipt` 验证最终 commit 的 tree 和 parent 与已批准的 Candidate 一致。

项目采用这些工具时，批准只覆盖一个 Candidate ID，之后的任何改动都需要新的
Candidate。Manifest 中的执行者标识是证据声明，不是密码学身份认证。

## 8. T3 事故跟进

T3 从 `.workflow/incidents/<incident-id>.json` 开始，而不是从 Retro 文件开始。一旦
Manifest 建议 T3，任务就不能降级为 T0、T1 或 T2。记录包含影响、适用条件、角色、截止
时间，以及指向独立测试证据和 Review JSON 记录的明确链接。测试必须通过，独立 Review
必须获批，三份记录都必须在 Manifest 中声明。事故列表为空，或事故已逾期却没有关联的
Retro，校验失败。

## 9. 平台边界

平台映射可以定义：

- 工具如何加载共享的 skills、评审 agent 和规则
- 角色如何对应到运行时能力
- 如何记录批准
- 如何接入不可逆命令拦截

平台映射不能重新定义 Tier 要求、生命周期流转或授权边界。见 `docs/platforms/`。

## 10. 已归档的机制

通过 delivery graph 自动推进文档闸门的机制（Authority Envelope、确定性 reducer、
`orchestrate-delivery-graph`）已在 4.0.0 归档。相关代码、配置和测试保留在
`core/legacy/`、`config/archive/`、`skills/archive/` 和 `tests/legacy/` 中供参考。
