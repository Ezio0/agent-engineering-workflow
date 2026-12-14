# Antigravity 平台映射

> 英文版本：[antigravity.md](antigravity.md)

本映射把 Antigravity 接入平台无关的[核心生命周期](../workflow/core-lifecycle-zh.md)，
不重新定义 Tier 闸门或授权边界。

## 1. 加载共享 Skills 与规则

- **Skills**：通过 `scripts/install_skills.sh` 读取 `config/tools.json`，把
  `skills/` 下的在用目录（不含 `archive/`）symlink 到 `~/.agents/skills/`。工作区
  内的 `.agents/skills/` 也会按层级被发现。
- **规则**：Antigravity 会自动读取工作区和项目根目录的 `AGENTS.md`。
- **评审 agent**：把独立评审派给单独的只读子 agent（`research` 或基于
  `agents/workflow-artifact-reviewer.md`、`agents/workflow-technical-reviewer.md`
  定义的只读子 agent）。

## 2. 不可逆命令拦截

Antigravity 在用户全局配置 `~/.gemini/config/hooks.json`（或单个工作区的
`<workspace>/.agents/hooks.json`）中配置 `PreToolUse` hook。参考模板
[`config/hooks/antigravity-hooks.example.json`](../../config/hooks/antigravity-hooks.example.json)，
把 `<AEW_REPO_ROOT>` 替换为本机仓库路径。

协议说明：用户级和工作区级 `hooks.json` 在脚本返回非零退出码时会 fail-open。因此
`scripts/guard_irreversible.py --protocol antigravity` 从 `stdin` 读取
`toolCall.args.CommandLine`，始终以 `0` 退出，命中
[`config/guard/irreversible-commands.json`](../../config/guard/irreversible-commands.json)
时在 `stdout` 输出严格 JSON `{"decision": "deny", "reason": "..."}`。

## 3. 权限边界

- 测试通过、计划批准或文档评审通过，都不等于授权 `git commit`、`git push`、
  `merge`、`deploy`、`release` 或对外通信。
- 绝不通过修改工具旗标、权限模式或切换 agent 来绕过审批闸门。

## 4. 冒烟验证

1. 运行 `./scripts/install_skills.sh --tool antigravity --dry-run` 后手动安装。
2. 将 `config/hooks/antigravity-hooks.example.json` 合入
   `~/.gemini/config/hooks.json`（全局）或 `<workspace>/.agents/hooks.json`
   （仅当前工作区）。
3. 在会话中触发 `prd-authoring`，确认加载的是 symlink 指向的同一份仓库源。
4. 通过 `run_command` 尝试 `git push --dry-run`，确认被 hook 返回
   `decision: "deny"` 拦下。
