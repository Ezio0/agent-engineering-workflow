# Claude Code 平台映射

> 英文版本：[claude-code.md](claude-code.md)

本映射把 Claude Code 接入平台无关的[核心生命周期](../workflow/core-lifecycle-zh.md)，
不重新定义 Tier 闸门或授权边界。

## 1. 加载共享 Skills、Agent 与规则

- **Skills**：运行 `scripts/install_skills.sh --tool claude-code`，把在用
  `skills/*`（不含 `archive/`）symlink 到 `~/.claude/skills/`。
- **评审 agent**：同一脚本会把 `agents/workflow-artifact-reviewer.md` 和
  `agents/workflow-technical-reviewer.md` symlink 到 `~/.claude/agents/`，让独立
  评审在单独的只读子 agent 中执行。
- **规则**：Claude Code 读取 `CLAUDE.md`（以及被引用的 `AGENTS.md`）。保持各项目
  已有的部署和授权条款不变。

## 2. 不可逆命令拦截

将 [`config/hooks/claude-code-settings.example.json`](../../config/hooks/claude-code-settings.example.json)
合入 `~/.claude/settings.json`（把 `<AEW_REPO_ROOT>` 替换为本机仓库路径）。每次
`Bash` 工具调用前，Claude Code 会把 JSON 通过 `stdin` 传给
`scripts/guard_irreversible.py --protocol claude`。命中
[`config/guard/irreversible-commands.json`](../../config/guard/irreversible-commands.json)
时，脚本向 `stderr` 输出原因并以退出码 `2` 强阻断该调用。

## 3. 权限边界

- 绝不使用 `--permission-mode acceptEdits`、`--dangerously-skip-permissions`
  或等效旗标来绕过需要人工审批的闸门。
- 派活时预先声明的工具白名单（`--allowedTools`）仅授予声明的任务范围，不授予范围
  之外的不可逆动作权限。
- 测试通过或评审批准都不等于授权 `git commit`、`git push`、`merge`、`deploy`、
  `release` 或对外通信。

## 4. 冒烟验证

1. 运行 `./scripts/install_skills.sh --tool claude-code --dry-run` 后手动安装。
2. 将 `config/hooks/claude-code-settings.example.json` 合入 `~/.claude/settings.json`。
3. 触发 `prd-authoring`，确认加载的是 symlink 指向的仓库源。
4. 通过 `Bash` 尝试 `git push --dry-run`，确认被 hook 以退出码 `2` 拦下。
