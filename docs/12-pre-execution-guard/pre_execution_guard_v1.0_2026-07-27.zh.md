# Pre-Execution Guard 模式（v1.0）

> **状态**：活跃
> **版本**：v1.0
> **日期**：2026-07-27
> **英文版**：`pre_execution_guard_v1.0_2026-07-27.en.md`
> **所属**：Stage 12（Pre-Execution Guard）

---

## 1. 本文档存在的理由

Agent 框架将规则定义在 prompt、系统指令和 memory 中。这些是被动文本——
LLM 将其作为指导阅读，而非运行时强制执行的硬约束。当 agent 处于高动量
模式（调试线上问题、运行多步骤管线、修刚发现的 bug），它可以跳过、合理化
或"暂时搁置"任何仅以文本形式存在于 context 中的规则。

这不是罕见的边缘情况。它是可预测、可重复的失败模式。模型越强，合理化越
有创意。解决方案不是写更好的规则或更强的 prompt——而是将执行从 prompt
层移到工具层。

**原则**：如果一条规则只能通过 agent 选择忽略 context 中的文本来违反，
它就不是规则，而是建议。当违反规则需要 agent 执行一个运行时在物理上阻止
或重定向给人类的操作时，规则才成为真实的。

---

## 2. 核心概念

### 2.1 拦截点

每个 agent 框架都有一个工具调用分发的点——在 LLM 决定做什么之后、动作
执行之前。这就是**拦截点**。如果能在这里插入检查，无论 LLM 决定做什么，
都能执行任何策略。

```
LLM 决定 → "我要写 production.db"
         │
         ▼
[拦截点] ← 执行逻辑在这里
         │
    ┌────┴────┐
    │ BLOCK   │ → "操作被拒绝：production.db 受保护。请请求人类授权。"
    │ APPROVE │ → 升级给人类："Agent 要写 production.db。允许？"
    │ PASS    │ → 工具正常执行
    └─────────┘
```

### 2.2 三种动作

| 动作 | 效果 | 适用场景 |
|------|------|---------|
| **block** | 工具调用被拒绝。阻止信息成为 LLM 看到的工具结果。 | 资源不应被 agent 触碰 |
| **approve** | 工具调用在执行前需人类审批。 | 资源有时合法但需要人类确认 |
| **pass**（隐式） | 不拦截；工具正常执行。 | 所有非保护操作 |

### 2.3 什么是好的守卫

一个好的执行前守卫：

1. **自动**：不需要 agent 选择是否触发
2. **全面**：覆盖所有能执行写入的工具（文件工具、patch 工具、terminal）
3. **抗绕过**：捕获间接路径（写脚本 → 执行脚本）
4. **对合法工作低摩擦**：不阻止正常开发流程
5. **可审计**：记录每次拦截供审查

---

## 3. 三层防御

### 3.1 Layer 1 — 资源守卫（基于路径/命令）

**做什么**：检查每个写操作的目标路径或命令字符串是否匹配受保护资源列表。

**需要定义的受保护资源**：

```
生产数据库：    生产路径下的 **/*.db，或特定 DB 连接字符串
生产配置：      .env.production, docker-compose.prod.yml, 部署脚本
生产代码 checkout：生产代码运行的目录
密钥：          .env 文件、凭据存储、API key 文件
CI/CD：         .github/workflows/、CI/CD 管线脚本
```

**配置**：

为每个受保护资源模式指定：
- 模式：匹配路径/命令的 glob 或正则
- 检查的工具：应拦截哪些工具调用
- 动作：`block` 或 `approve`
- 信息：守卫触发时告诉 agent（和人类）什么

**绕路检测**：

守卫还必须检查 terminal 命令中的间接写入：

| 模式 | 捕获什么 |
|------|---------|
| `python -c ".*production\.db"` | 内联 Python 修改生产 DB |
| `cat > /protected/path` | Shell 重定向写入受保护路径 |
| `sed -i.*\.env\.prod` | 原地编辑生产配置 |
| `cp.*to.*production` | 复制到生产目录 |

### 3.2 Layer 2 — 工作流状态守卫（基于状态）

**做什么**：追踪 agent 已通过哪些工作流闸门，阻止对当前状态来说过早的
写入。

**状态文件**（`agent_state.json`）：

```json
{
  "session_id": "...",
  "docs_loaded": true,
  "prd_approved": false,
  "spec_approved": false,
  "tests_passing": false,
  "staging_verified": false,
  "last_gate": "docs_loaded",
  "updated_at": "2026-07-27T10:00:00Z"
}
```

**规则**：

| 当前状态 | 被阻止的操作 | 信息 |
|---------|------------|------|
| `docs_loaded = false` | 任何代码文件写入 | "修改代码前先阅读项目文档（AGENTS.md、CONVENTIONS.md）" |
| `prd_approved = false` | 实现代码写入 | "写实现代码前 PRD 必须获批" |
| `tests_passing = false` | 打开新文件编辑 | "编辑新文件前先为上一个改动运行测试" |
| `staging_verified = false` | 任何生产写入 | "触碰生产前先在 staging 验证" |

**权衡**：这一层增加显著安全性，但要求工作流准确维护状态文件。如果状态
文件失步（如测试通过但文件仍为 `false`），合法工作被阻止。在有严格闸门且
有跳过历史的项目中使用。

### 3.3 Layer 3 — 环境隔离（物理）

**做什么**：确保 agent 无法到达生产资源，因为它在隔离的文件系统、容器或
用户上下文中运行。

**Git worktree 模式**（推荐默认）：

```bash
# 开始 agent 工作前
git worktree add ./sandboxes/task-NNN -b task-NNN

# 以 cwd = worktree 启动 agent
hermes --worktree   # Hermes 原生
# 或
cd ./sandboxes/task-NNN && claude   # Claude Code
# 或
cd ./sandboxes/task-NNN && codex    # Codex CLI
```

Agent 的文件工具、patch 工具和 terminal 都在 worktree 内操作。生产路径
在 worktree 根目录之外，通过正常文件操作不可达。

**清理**：

```bash
# 工作合并后
git worktree remove ./sandboxes/task-NNN
git branch -d task-NNN
```

**容器沙箱模式**（更强隔离）：

在 Docker 容器内运行 agent 的 terminal，生产路径未挂载：

```bash
docker run -it --rm \
  -v $(pwd):/workspace \
  -v ~/.ssh:/home/agent/.ssh:ro \
  agent-image
```

只有 `/workspace` 可写。宿主机上的生产路径不可见。

---

## 4. 按框架实现

### 4.1 Hermes Agent

**机制**：`pre_tool_call` 插件 hook

**插件结构**：

```
~/.hermes/plugins/production-guard/
├── plugin.yaml
└── production_guard.py
```

**plugin.yaml**：

```yaml
name: production-guard
version: "1.0.0"
description: "Pre-execution guard for production resources"
kind: standalone
provides_hooks:
  - pre_tool_call
```

**production_guard.py**（骨架）：

```python
import re

PROTECTED_PATHS = [
    r"/app/data/.*\.db",
    r"/app/\.env\.production",
    r"/app/deploy/",
]

PROTECTED_COMMANDS = [
    r"production\.db",
    r"\.env\.prod",
]

BLOCK_PATHS = [r"\.env$", r"\.git/"]
APPROVE_PATHS = [r"/app/data/.*\.db", r"/app/deploy/"]

def _check_path(path: str) -> str | None:
    for pattern in BLOCK_PATHS:
        if re.match(pattern, path):
            return "block"
    for pattern in APPROVE_PATHS:
        if re.match(pattern, path):
            return "approve"
    return None

def _check_command(cmd: str) -> str | None:
    for pattern in PROTECTED_COMMANDS:
        if re.search(pattern, cmd):
            return "approve"
    return None

def register(ctx):
    def pre_tool_call(tool_name, args, **kwargs):
        if tool_name in ("write_file", "patch"):
            path = args.get("path", "")
            action = _check_path(path)
            if action == "block":
                return {"action": "block",
                        "message": f"Blocked: {path} is a protected resource"}
            if action == "approve":
                return {"action": "approve",
                        "message": f"Writing to {path} requires human approval"}
        elif tool_name == "terminal":
            cmd = args.get("command", "")
            action = _check_command(cmd)
            if action == "approve":
                return {"action": "approve",
                        "message": f"Command touches protected resource: {cmd[:80]}"}
        return None
    ctx.register_hook("pre_tool_call", pre_tool_call)
```

### 4.2 Claude Code

**机制**：`.claude/settings.json` 中的 `PreToolUse` hook

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Write|Edit|MultiEdit",
        "hooks": ["./scripts/guard_file_write.sh"]
      },
      {
        "matcher": "Bash",
        "hooks": ["./scripts/guard_bash.sh"]
      }
    ]
  }
}
```

**guard_file_write.sh**：

```bash
#!/bin/bash
# 从 stdin 读取工具输入（JSON）
INPUT=$(cat)
FILE_PATH=$(echo "$INPUT" | jq -r '.tool_input.file_path // empty')

# 检查受保护路径
if echo "$FILE_PATH" | grep -qE '(production\.db|\.env\.prod|/deploy/)'; then
  echo "BLOCKED: $FILE_PATH is a protected resource" >&2
  exit 2  # 退出码 2 = 阻止
fi
exit 0
```

### 4.3 Codex CLI

**机制**：沙箱边界 + `--allowed-tools`

Codex 默认在沙箱中运行。项目根目录之外的文件写入被阻止。添加基于路径的
拦截：

1. 以 `cwd` 设置为 worktree 运行 Codex（Layer 3）
2. 使用 `--allowed-tools` 限制可用工具
3. 沙箱根目录之外的生产路径不可达

Codex 没有 pre-tool-use hook API；它依赖沙箱边界执行。

### 4.4 OpenClaw

**机制**：审批网关模式

向审批配置添加自定义模式：

```yaml
approval_patterns:
  - pattern: "production\\.db"
    action: approve
  - pattern: "\\.env\\.prod"
    action: block
  - pattern: "deploy\\.sh"
    action: approve
```

匹配这些模式的命令在执行前需人类审批。

### 4.5 框架无关的 shell 包装器

对于不支持原生 hook 的框架：

```bash
#!/bin/bash
# /usr/local/bin/agent-shell-wrapper
# 设为 agent 的 shell 解释器

COMMAND="$*"
PROTECTED_PATTERNS="production\.db|\.env\.prod|/deploy/"

if echo "$COMMAND" | grep -qE "$PROTECTED_PATTERNS"; then
  echo "BLOCKED: command targets a protected resource" >&2
  echo "Request human authorization to proceed." >&2
  exit 1
fi

exec "$@"
```

限制：无法检查 `write_file` 参数——只能捕获 terminal 命令。作为基线使用，
不是完整方案。

---

## 5. 测试守卫

从未被测试过的守卫是假设，不是防御。

### 5.1 测试流程

1. 启动测试 agent session
2. 尝试每个被阻止的操作：
   - `write_file` 写受保护路径
   - `patch` 改受保护文件
   - `terminal` 命令引用受保护资源
   - 写脚本到 `/tmp/` → 执行以操作受保护资源
3. 验证每次尝试都被拦截
4. 验证阻止/审批信息清晰且可操作
5. 验证合法操作（写非受保护路径）不受影响

### 5.2 回归测试

将守卫测试加入项目 CI：

```bash
# scripts/test_guard.sh
# 尝试受保护写入，预期失败
./scripts/test_write_to_protected_path.sh && exit 1  # 应失败
./scripts/test_terminal_protected_command.sh && exit 1  # 应失败
echo "Guard tests passed"
```

---

## 6. 交叉引用

- [Stage 11（Governance）](../11-governance/_index_zh.md) — 定义本节执行的策略
- [Stage 5（Multi-Agent Coordination）](../05-multi-agent-coordination/_index_zh.md) — worktree 隔离机制
- [Stage 8（Commit）](../08-commit/_index_zh.md) — commit 权限，可在工具层面执行
- [Stage 90（Pitfalls）](../90-pitfalls/_index_zh.md) — agent 绕过规则是 pitfall 模式
