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
- Policy 要求的每个角色对应的明确执行者身份
- 当前任务精确的项目相对 Target Files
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

`check` 会重新计算当前工作树的 Tier。如果 Manifest 中记录的建议 Tier 低于当前
工作树结果，校验会失败。

## T2

使用 `examples/full-t2/` 作为可执行骨架：

```text
Positioning → PRD → Spec → Plan → Test Plan
```

Gate 通过后，按照
[`docs/workflow/core-lifecycle.md`](docs/workflow/core-lifecycle.md)
生成 Candidate、完成 Review、授权 Commit 并验证 Receipt。

证据命令要求显式记录执行者身份：

```bash
python3 scripts/check_workflow.py candidate \
  --project-root <project> \
  --implementer-id <actor-id> \
  --target <staged-file> \
  --evidence "<test-command>=<evidence-file>" > candidate.json

python3 scripts/check_workflow.py review \
  --project-root <project> \
  --candidate candidate.json \
  --reviewer-role technical-reviewer \
  --reviewer-id <manifest-assigned-reviewer-id> \
  --outcome APPROVED > review.json

# Authorized committer 在这里提交与 Candidate 完全一致的暂存内容。

python3 scripts/check_workflow.py receipt \
  --project-root <project> \
  --candidate candidate.json \
  --review review.json \
  --committer-id <manifest-assigned-committer-id> \
  --commit HEAD > receipt.json
```

Candidate 会把当前 Manifest 哈希和角色分配绑定到候选树。Review 与 Receipt 会重新
加载同一 Manifest；actor ID 属于可审计声明，如需身份真实性证明，仍须由平台完成认证。

每个 Git worktree 只承载一个任务，避免活动 Manifest 和暂存 Candidate 与其他任务
冲突。

## 平台使用

通用规则不依赖运行时。具体映射见：

- [Hermes](docs/platforms/hermes.md)
- [Codex](docs/platforms/codex.md)
- [Claude Code](docs/platforms/claude-code.md)
- [OpenClaw](docs/platforms/openclaw.md)
