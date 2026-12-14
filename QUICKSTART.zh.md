# 快速开始

> 把共享 Skills 和不可逆命令拦截接入你的编码工具，并按需运行工作流检查。

[English](QUICKSTART.md)

## 前置条件

- Python 3.9 或更高版本
- Git

## 1. 安装共享 Skills 与评审 Agent

复制工具登记表示例，按本机路径调整（`config/tools.json` 已被 `.gitignore` 忽略，
不要提交）：

```bash
cp config/tools.example.json config/tools.json
./scripts/install_skills.sh --dry-run
./scripts/install_skills.sh
```

脚本会从本仓库单一来源把 7 个在用 Skills（以及支持目录加载工具的 2 个只读评审
agent）symlink 到 Codex、Claude Code、Antigravity 和 Qoder。Qoder IDE 也可以直接
通过 `.qoder-plugin/plugin.json` 导入本仓库根目录。

## 2. 接入不可逆命令拦截

先在本地测试共享拦截规则：

```bash
python3 scripts/guard_irreversible.py --command "git status"      # 退出码 0（放行）
python3 scripts/guard_irreversible.py --command "git push origin" # 退出码 2（拦截）
```

然后把 `config/hooks/` 下对应模板合入各工具的 hook 配置（将 `<AEW_REPO_ROOT>`
替换为本机仓库路径）：

- **Codex**：`config/hooks/codex-hooks.example.json`（`~/.codex/hooks.json`）与
  `config/hooks/codex-execpolicy.example.rules`
- **Claude Code**：`config/hooks/claude-code-settings.example.json`
  （`~/.claude/settings.json`）
- **Antigravity**：`config/hooks/antigravity-hooks.example.json`
  （全局 `~/.gemini/config/hooks.json`，或工作区 `<workspace>/.agents/hooks.json`）
- **Qoder**：`config/hooks/qoder-settings.example.json`
  （`~/.qoder/settings.json`）

在每个工具里尝试执行 `git push --dry-run`，确认均被拦截即完成冒烟验证。

## 3. 运行自带示例

```bash
python3 scripts/check_workflow.py check --project-root examples/minimal-t1
python3 scripts/check_workflow.py check --project-root examples/full-t2
```

两条命令都应以 `PASS` 结束。

## 4. 对项目分级与校验（可选 Manifest）

启用了 `.workflow/manifest.json` 的项目可以运行：

```bash
python3 scripts/check_workflow.py classify --project-root <project>
python3 scripts/check_workflow.py check --project-root <project>
```

阈值和路径匹配规则来自 `config/workflow-policy.json`。

## 5. 可选的 Candidate 与 Commit Receipt

4.0.0 起 Candidate 和 Commit Receipt 为可选项。需要防篡改提交记录的项目仍可按需使用：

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

# 取得明确提交授权并提交完全一致的暂存树后：

python3 scripts/check_workflow.py receipt \
  --project-root <project> \
  --candidate candidate.json \
  --review review.json \
  --committer-id <manifest-assigned-committer-id> \
  --commit HEAD > receipt.json
```

## 平台映射

- [Codex](docs/platforms/codex-zh.md)
- [Claude Code](docs/platforms/claude-code-zh.md)
- [Antigravity](docs/platforms/antigravity-zh.md)
- [Qoder](docs/platforms/qoder-zh.md)
