# Agent Engineering Workflow

> 一套平台无关、可执行的 Agent 辅助软件交付流程，覆盖从产品定位到评审后提交和复盘。

[English](README.md) · [快速开始](QUICKSTART.zh.md) ·
[核心生命周期](docs/workflow/core-lifecycle.md) ·
[Policy](config/workflow-policy.json)

## 提供什么

- 唯一、机器可读的 T0–T3 规则。
- 使用显式项目 Manifest，不再根据文件修改时间猜测有效文档。
- 使用规范化 Candidate ID 和 Review ID 实现 Review-before-commit。
- 由 Policy 强制 Reviewer 角色以及实现者/评审者分离。
- 验证最终 commit tree 与已批准 Candidate 和未被篡改的 Review 一致的 Commit Receipt。
- 从结构化事故记录开始的 T3 证据和后续审计。
- 可直接运行的 T1、T2 示例。
- Hermes、Codex、Claude Code 和 OpenClaw 的独立平台映射。

## 快速验证

```bash
python3 scripts/check_workflow.py check --project-root examples/minimal-t1
python3 scripts/check_workflow.py check --project-root examples/full-t2
python3 scripts/check_workflow.py check --project-root .
```

运行测试：

```bash
python3 -B -m pytest -p no:cacheprovider -q
```

## 规范工作流

规范生命周期见
[平台无关核心生命周期](docs/workflow/core-lifecycle.md)。Tier 规则和阈值只存放在
[`config/workflow-policy.json`](config/workflow-policy.json)。

```text
Positioning → PRD → Spec → Plan → Test Plan
→ Implementation → Candidate → Review
→ Authorized Commit → Commit Receipt → Retro
```

T0、T1 使用 Policy 声明的精简要求。T3 是从事故记录开始的紧急通道。

## 平台映射

- [Hermes](docs/platforms/hermes.md)
- [Codex](docs/platforms/codex.md)
- [Claude Code](docs/platforms/claude-code.md)
- [OpenClaw](docs/platforms/openclaw.md)

平台映射只说明运行时怎样实现通用概念，不得重新定义 Tier 或审批生命周期。

## 仓库结构

| 路径 | 用途 |
|---|---|
| `config/` | 版本化工作流数据和阈值 |
| `core/` | 平台无关引擎逻辑 |
| `scripts/` | CLI 适配器和兼容工具 |
| `docs/workflow/` | 规范生命周期 |
| `docs/platforms/` | 运行时映射 |
| `docs/prd`、`docs/specs`、`docs/impact` | 当前产品和设计文档 |
| `examples/` | 可执行 T1、T2 fixtures |
| `tests/` | 单元和集成测试 |

编号目录中的旧手册在迁移期作为历史和参考资料保留。若它们与规范生命周期或 Policy
冲突，以规范来源为准。

## 当前版本

工作流模型：**3.1.0**。

## License

MIT，见 [LICENSE](LICENSE)。法律署名和事实性的仓库归属会保留。
