# Codex 平台映射

> 英文版本：[codex.md](codex.md)

本映射把 Codex 接入平台无关的[核心生命周期](../workflow/core-lifecycle-zh.md)，
不重新定义 Tier 闸门或授权边界。

## 1. 加载共享 Skills 与规则

- **Skills**：运行 `scripts/install_skills.sh --tool codex`，把在用 `skills/*`
  （不含 `archive/`）symlink 到 `~/.codex/skills/`。
- **规则**：Codex 自动读取工作区和仓库根目录的 `AGENTS.md`。
- **独立评审**：负责实现的 Codex 会话不能充当该改动的独立 Technical reviewer。
  需另开只读会话，按 `agents/workflow-artifact-reviewer.md` 或
  `agents/workflow-technical-reviewer.md` 执行评审。

## 2. 不可逆命令拦截

Codex 支持两层互补拦截，规则均对应共享清单
[`config/guard/irreversible-commands.json`](../../config/guard/irreversible-commands.json)：

1. **`PreToolUse` hook**（`~/.codex/hooks.json`）：合入
   [`config/hooks/codex-hooks.example.json`](../../config/hooks/codex-hooks.example.json)
   （将 `<AEW_REPO_ROOT>` 替换为本机仓库路径），并在会话中通过 `/hooks` 信任该配置。
   命中规则时，`scripts/guard_irreversible.py --protocol codex` 向 `stderr` 输出
   原因并以退出码 `2` 阻断。
2. **Execpolicy 前缀规则**（`~/.codex/rules/irreversible.rules`）：复制
   [`config/hooks/codex-execpolicy.example.rules`](../../config/hooks/codex-execpolicy.example.rules)
   以在原生层面禁止高风险命令前缀。可用下列命令检验：

```bash
codex execpolicy check --pretty --rules ~/.codex/rules/irreversible.rules -- git push origin main
```

## 3. 权限边界

- 测试通过、检查全绿或评审批准，都不等于授权 `git commit`、`git push`、`merge`、
  `deploy`、`release` 或对外通信。
- 绝不通过修改审批策略或沙箱旗标绕过需要人工审批的闸门。
- 选择启用 Candidate / Commit Receipt 校验的项目，仍可调用
  `scripts/check_workflow.py candidate`、`review` 和 `receipt`；在 4.0.0 Policy 中
  它们为可选项。

## 4. 冒烟验证

1. 运行 `./scripts/install_skills.sh --tool codex --dry-run` 后手动安装。
2. 配置 `~/.codex/hooks.json`（并通过 `/hooks` 信任）和/或
   `~/.codex/rules/irreversible.rules`。
3. 在 Codex 会话中触发 `prd-authoring`，确认加载的是 symlink 指向的仓库源。
4. 尝试 `git push --dry-run`，确认被 Codex 拦截。
