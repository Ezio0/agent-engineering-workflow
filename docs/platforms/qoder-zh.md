# Qoder 平台映射

> 英文版本：[qoder.md](qoder.md)

本映射通过本地插件导入、用户级 symlink、只读评审 agent 和确定性 `PreToolUse`
hook，把 4.0.0 规范库接入 Qoder IDE 与 CLI。[核心生命周期](../workflow/core-lifecycle-zh.md)
仍是工作流行为的唯一来源。

## 1. 加载共享 Skills 与评审 Agent

两种等价方式指向同一份仓库源码，二选一即可：

1. **本地插件导入（IDE）**：打开 Qoder 插件市场，选择 **+ Create Plugin** →
   导入本地目录，选择包含 [`.qoder-plugin/plugin.json`](../../.qoder-plugin/plugin.json)
   的仓库根目录。确认 7 个在用 Skill 和 2 个只读评审 agent 全部加载，且不出现归档 Skill。
2. **用户级 symlink（IDE + CLI）**：运行 `scripts/install_skills.sh --tool qoder`，
   把 `skills/*`（不含 `archive/`）链接到 `~/.qoder/skills/`，把 `agents/*.md` 链接到
   `~/.qoder/agents/`。项目级回退可放入 `.qoder/skills/` 和 `.qoder/agents/`。

在目标项目工作树中运行可选工作流 CLI 检查时，显式区分 `workflow_source_root`（本仓库）
与 `target_project_root`（目标工作树），避免把插件缓存误当成目标项目。

若已安装 Qoder CLI，可运行打包校验：

```bash
qoder plugins validate "$workflow_source_root"
```

## 2. 不可逆命令拦截

参考 [`config/hooks/qoder-settings.example.json`](../../config/hooks/qoder-settings.example.json)，
在 `~/.qoder/settings.json` 中配置 `PreToolUse` hook（将 `<AEW_REPO_ROOT>` 替换为本机仓库路径）。
命中 [`config/guard/irreversible-commands.json`](../../config/guard/irreversible-commands.json)
时，`scripts/guard_irreversible.py --protocol qoder` 向 `stderr` 输出原因并以退出码 `2`
阻断执行。

## 3. 规则与权限边界

- Qoder 直接识别目标项目的 `AGENTS.md`。若存在 `.qoder/rules`，需核查冲突，确保不会削弱
  工作流闸门。
- Quest 的 Agent 模式与 Experts 模式命令审批行为不同；任何模式下的自动执行都不能替代
  不可逆动作的人类授权。评审 agent 保持严格只读。
- 在 Diff 上点击 **Accept**、批准某条终端命令与评审通过是彼此独立的动作，均不授予
  `git commit`、`git push`、`merge`、`deploy`、`release` 或对外通信权限。

## 4. 验证状态与冒烟检查

静态打包契约由 `tests/integration/test_qoder_plugin.py` 离线校验。本测试环境未安装
Qoder 运行时，因此原生 IDE 导入与 CLI 校验尚未执行（not executed）。请在本机执行冒烟检查：

1. 确认 7 个在用 Skill 和 2 个只读评审 agent 加载正常，且归档 Skill 不出现。
2. 触发 `prd-authoring`，确认读取的是共享仓库源。
3. 尝试 `git push --dry-run`，确认 `PreToolUse` hook 以退出码 `2` 拦截。
