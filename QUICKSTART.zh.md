# 快速开始

> 五分钟内运行一个真实的 T1 或 T2 工作流检查。

[English](QUICKSTART.md)

## 前置条件

- Python 3.9 或更新版本
- Git

## 运行仓库示例

```bash
python3 scripts/check_workflow.py check --project-root examples/minimal-t1
python3 scripts/check_workflow.py check --project-root examples/full-t2
```

两个命令都应以 `PASS` 结束。

## 启动新项目

可以复制 T1 示例，也可以建立以下文件：

```text
.workflow/manifest.json
docs/lean-scope.md
```

Manifest 显式声明：

- Workflow 和 Schema 版本
- Task ID
- 建议 Tier 和声明 Tier
- 审批角色与时间
- 精确制品路径

T1 精简范围必须包含：范围、验收标准、关键用户旅程、测试边界、Review 边界和
Commit 边界。

验证命令：

```bash
python3 scripts/check_workflow.py check --project-root <project>
```

## 判断当前工作 Tier

```bash
python3 scripts/check_workflow.py classify --project-root <project>
```

阈值和路径匹配器来自 `config/workflow-policy.json`，不写死在引擎中，也不在本文
重复定义。把最终决策写入 Manifest；降级需要理由和 Human owner 批准。

## T2

使用 `examples/full-t2/` 作为可执行骨架：

```text
Positioning → PRD → Spec → Plan → Test Plan
```

Gate 通过后，按照
[`docs/workflow/core-lifecycle.md`](docs/workflow/core-lifecycle.md)
生成 Candidate、完成 Review、授权 Commit 并验证 Receipt。

## 平台使用

通用规则不依赖运行时。具体映射见：

- [Hermes](docs/platforms/hermes.md)
- [Codex](docs/platforms/codex.md)
- [Claude Code](docs/platforms/claude-code.md)
- [OpenClaw](docs/platforms/openclaw.md)
