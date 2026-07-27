# 12 — Pre-Execution Guard（执行前拦截，横向）

> **状态**：活跃
> **最后审阅**：2026-07-27
> **关联**：[English version](_index_en.md)
>
> 本文档的英文版：_index_en.md

横向主题。适用于**所有 stages 和所有 agent 框架**。Stage 11（Governance）
定义*谁*有权做*什么*，本节定义*如何*在工具层面执行这一权限——在写操作
到达文件系统、数据库或生产环境之前拦截它。

---

## 1. 概述

### 问题

Agent 框架将规则定义在 prompt、系统指令或 memory 中。这些规则是**被动
文本**：LLM 将其作为指导阅读，而非由运行时强制执行。当 agent 进入高动量
模式（调试、热修、多步骤任务），它可以跳过或自我合理化任何仅以文本形式
存在于 context 中的规则。

这不是模型能力问题——这是**执行架构问题**。依赖 agent 选择遵守的规则
最终会被绕过。失败模式是可预测的、可重复的，且不依赖于模型智能。

### 原则

**将执行从 prompt 层移到工具层。**

不要告诉 agent"不要修改生产数据库"，而是在工具层配置：任何对生产数据库
的写操作都触发拦截——阻止、审批提示或重定向到 staging 环境。

这将规则从"agent 可能忽略的建议性文本"转变为"没有人类操作则 agent 无法
通过的闸门"。

### 与 Stage 11 的边界

| 层 | 负责内容 | 章节 |
|----|---------|------|
| Stage 11 | **策略**：谁有权做什么，升级路径 | Stage 11 |
| **Stage 12** | **执行**：如何在工具层面拦截未授权操作 | 本节 |

Stage 11 说"agent 不得写入生产"。Stage 12 说"如何在物理上让没有人类
批准就无法做到这一点"。

---

## 2. 拦截什么

不是所有工具调用都需要拦截。目标是**不可逆或高影响的操作**——agent 可
能在没有人类授权的情况下执行的操作。

### 2.1 生产资源写入

| 资源 | 示例 | 风险 |
|------|------|------|
| 生产数据库 | 对生产 DB 文件或连接字符串执行 `INSERT`、`UPDATE`、`DELETE` | 数据损坏、数据丢失、状态漂移 |
| 生产配置 | `.env.production`、`docker-compose.prod.yml`、部署脚本 | 服务中断、安全暴露 |
| 生产代码路径 | 直接编辑生产 checkout（非 worktree） | 未审查代码进入生产 |
| 生产基础设施 | `launchd`、`systemd`、Cloudflare 配置、Docker 生产状态 | 服务中断 |

### 2.2 敏感文件写入

| 类别 | 示例 |
|------|------|
| 密钥 | `.env` 文件、凭据文件、API key 存储 |
| CI/CD | `.github/workflows/`、部署脚本 |
| Git 内部 | `.git/config`、`.git/hooks/` |
| 锁文件 | `package-lock.json`、`poetry.lock`（除非明确授权） |

### 2.3 绕路检测

Agent 被直接拦截后，可能尝试通过间接方式达到同样目的：

| 直接（已拦截） | 间接（也必须拦截） |
|---------------|-------------------|
| `write_file` 写生产 DB | 写脚本到 `/tmp/` 再执行修改 DB |
| `patch` 改生产配置 | `terminal(command="sed -i ... production.yml")` |
| `write_file` 写保护路径 | `terminal(command="cat > protected/path")` |

拦截必须覆盖**所有能执行写入的工具**，不仅仅是文件写入工具。至少：文件
写入工具、patch 工具、terminal/shell 执行。

---

## 3. 三层防御

### Layer 1：资源守卫（基于路径的拦截）

拦截任何目标路径或命令字符串匹配受保护资源模式的工具调用。这是**最小
可行执行**，每个项目都应实现。

**工作原理**：

```
Agent 调用 write_file(path="/app/data/production.db", ...)
         │
         ▼
[执行前 hook 检查路径是否匹配受保护模式]
         │
    ┌────┴────┐
    │ 匹配     │ → 阻止或升级为人类审批
    └────┬────┘
         │ 不匹配
         ▼
[工具正常执行]
```

**配置内容**：

- 受保护路径模式列表（glob 或正则）
- 匹配时的动作：`block`（硬拒绝）或 `approve`（升级为人类审批）
- 覆盖范围：文件写入工具、patch 工具、引用受保护路径的 terminal 命令

**决策：block vs. approve**：

| 动作 | 适用场景 | 权衡 |
|------|---------|------|
| `block` | 路径不应被 agent 触碰（如 `.env.production`） | 零灵活性；出现合法需求时需改配置 |
| `approve` | 路径有时合法但始终需要人类确认（如生产 DB 迁移） | 对每次合法操作增加摩擦 |

默认建议：生产路径用 **`approve`**，密钥和 CI/CD 配置用 **`block`**。

### Layer 2：工作流状态守卫（基于状态的拦截）

根据 agent 当前的工作流状态拦截工具调用。防止 agent 跳过必要步骤（如：
读 PRD 之前写代码，或测试通过之前修改文件）。

**工作原理**：

```
Agent 调用 write_file(path="src/handler.py", ...)
         │
         ▼
[执行前 hook 检查工作流状态文件]
         │
    ┌────┴────────────────┐
    │ 测试未运行 /         │ → 阻止："先为上一个改动运行测试"
    │ PRD 未加载           │
    └────┬────────────────┘
         │ 状态 OK
         ▼
[工具正常执行]
```

**状态转换追踪**：

| 状态 | 之前必须完成 | 理由 |
|------|------------|------|
| `docs_loaded` | 任何代码写入 | Agent 必须在修改代码前阅读项目文档 |
| `tests_passing` | 打开新文件编辑 | 防止级联未测试改动 |
| `prd_approved` | 写实现代码 | Stage 1 闸门 |
| `spec_approved` | 写实现代码 | Stage 2 闸门 |
| `staging_verified` | 任何生产写入 | 部署工作流闸门 |

**实现**：一个简单的 JSON 状态文件（如 `agent_state.json`），hook 读取
该文件，工作流在每个闸门转换时更新它。文件追踪当前 session 中哪些闸门
已通过。

**复杂度说明**：这一层更强大但更难维护。它要求工作流在每个闸门转换时
更新状态文件。如果状态文件失步，合法工作会被阻止。在项目有严格阶段闸门
（T2+）且 agent 有跳过历史时使用。

### Layer 3：环境隔离（物理分离）

最强执行：确保 agent **物理上无法**到达生产资源，因为它在隔离环境中
运行。

**方法**：

| 方法 | 原理 | 成本 |
|------|------|------|
| **Git worktree** | Agent 在 `git worktree add ./sandboxes/task-NNN` 中工作。生产 checkout 在 worktree 之外。 | 低 |
| **容器沙箱** | Agent 的 terminal 在 Docker 容器内运行；生产路径未挂载。 | 中 |
| **独立用户/角色** | Agent 进程以无生产路径读写权限的 OS 用户运行。 | 中 |
| **远程后端** | Agent 的 terminal 后端是远程机器/VM，无法访问生产。 | 高 |

**建议**：Git worktree 是**最佳默认选择**。低成本，兼容所有框架，提供
干净边界。Agent 的工作目录是 worktree；生产路径在其之外，通过正常文件
操作不可达。

Hermes 通过 `--worktree`（或 `-w`）flag 原生支持。其他框架可以通过将
agent 进程的 `cwd` 设置为 worktree 目录来达到同样效果。

---

## 4. 框架实现参考

每个 agent 框架有不同的工具调用拦截机制。模式相同，API 不同。

### Hermes Agent

机制：**`pre_tool_call` 插件 hook**

Hermes 插件可以注册 `pre_tool_call` 回调，在任何工具执行前接收工具名
和参数。回调返回以下之一：

| 返回值 | 效果 |
|--------|------|
| `{"action": "block", "message": "..."}` | 工具调用被拒绝；message 返回给 LLM |
| `{"action": "approve", "message": "..."}` | 升级为人类审批提示 |
| `None` / 无返回 | 工具正常执行 |

Hook 接收 `tool_name` 和 `args`（完整参数字典），支持基于路径、基于
命令和基于状态的检查。

```
~/.hermes/plugins/production-guard/
├── plugin.yaml          # 清单
└── production_guard.py  # 注册 pre_tool_call hook
```

参考：[Hermes Plugin System](https://hermes-agent.nousresearch.com/docs)

### Claude Code

机制：**`.claude/settings.json` 中的 `PreToolUse` hook**

Claude Code 支持 pre-tool-use hook，可以阻止工具执行。Hook 在项目的
`settings.json` 中配置，接收工具名和输入。

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Write|Edit",
        "hooks": ["./scripts/guard.sh"]
      }
    ]
  }
}
```

Hook 脚本检查工具输入（文件路径、内容），以退出码 2 阻止，或 0 放行。

参考：[Claude Code Hooks](https://docs.anthropic.com/en/docs/claude-code)

### OpenAI Codex CLI

机制：**沙箱 + 审批提示**

Codex 默认在沙箱环境中运行。项目目录之外的文件写入被阻止。可以通过
`--allowed-tools` flag 和沙箱配置添加额外限制。

对于基于路径的拦截，Codex 依赖沙箱边界——如果生产路径在沙箱根目录
之外，则不可达。

参考：[Codex CLI Documentation](https://github.com/openai/codex)

### OpenClaw

机制：**审批网关**

OpenClaw 内置危险命令审批闸门。匹配可配置模式（如 `rm -rf`、
`git push --force`）的命令在执行前需人类审批。

可以向审批配置中添加自定义模式，以拦截对受保护路径的写入。

参考：[OpenClaw Documentation](https://github.com/NousResearch/openclaw)

### 通用 shell 包装器（框架无关）

如果 agent 框架不支持执行前 hook，可以使用 shell 包装器拦截 terminal
命令：

```bash
#!/bin/bash
# agent-guard.sh — 包装 agent 的 shell
COMMAND="$*"
if echo "$COMMAND" | grep -qE '(production\.db|\.env\.prod)'; then
  echo "BLOCKED: command targets a protected resource" >&2
  exit 1
fi
exec "$@"
```

这不如框架原生 hook 精细（无法检查 `write_file` 参数），但为基于
terminal 的操作提供了基线保护。

---

## 5. 最小执行 checklist

每个使用 agent 驱动开发的项目至少应配置：

- [ ] **受保护路径列表**：识别所有生产数据库文件、生产配置文件和生产代码
      checkout。记录在 `docs/12-pre-execution-guard/` 或项目配置中。
- [ ] **文件写入工具拦截**：`write_file`、`patch`、`edit`——任何修改文件
      的工具——必须检查目标路径是否在受保护列表中。
- [ ] **Terminal 拦截**：引用受保护路径的 shell 命令（通过 `grep`、
      `sed`、`cat >`、`python -c` 等）必须被捕获。
- [ ] **绕路检测**：写脚本到临时位置再执行以操作受保护资源，必须在
      terminal 执行层被拦截。
- [ ] **动作配置**：为每个受保护路径决定 `block`（硬拒绝）还是 `approve`
      （升级人类审批）。记录决策。
- [ ] **Worktree 默认**：Agent 默认应在 git worktree 中工作，而非主生产
      checkout。
- [ ] **测试守卫**：通过在测试 session 中尝试受保护写入，验证拦截确实
      触发。

---

## 6. 与其他章节的关系

| 章节 | 关系 |
|------|------|
| Stage 11（Governance） | Stage 11 定义策略；Stage 12 定义执行 |
| Stage 5（Multi-Agent Coordination） | Stage 5 §3 定义 worktree 隔离机制；Stage 12 §3 将其扩展为通用执行原则 |
| Stage 8（Commit） | Stage 8 定义 commit 机制；Stage 12 可在工具层面拦截未授权 commit |
| Stage 90（Pitfalls） | Agent 绕过规则是一个 pitfall 模式；Stage 12 是结构性缓解 |

---

## 7. 本节文档

| 文档 | 用途 |
|------|------|
| `_index_en.md` / `_index_zh.md` | 本索引 |
| `pre_execution_guard_v1.0_2026-07-27.en.md` / `.zh.md` | 完整模式描述 |
| `checklist_v1.0_en.md` / `checklist_v1.0_zh.md` | 守卫配置签字 checklist |
| `template_v1.0_en.md` / `template_v1.0_zh.md` | 项目特定守卫配置模板 |
