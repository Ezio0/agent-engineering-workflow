# Pre-Execution Guard 配置模板（v1.0）

> **用途**：定义项目特定守卫规则的空白模板。
> **怎么用**：复制本文件 → 填写各章节 → 另存为 `<project>_guard_config_v1.0_<date>.zh.md` 到本文件夹。
> **关联**：[English template](template_v1.0_en.md)

---

# 守卫配置：<项目名>

> **版本**：v1.0
> **日期**：YYYY-MM-DD
> **作者**：<你的名字>
> **框架**：<Hermes | Claude Code | Codex | OpenClaw | 其他>
> **状态**：草稿 | 活跃 | 已弃用

---

## 1. 受保护资源

### 1.1 生产数据库

| 资源 | 路径 / 模式 | 动作 | 原因 |
|------|------------|------|------|
| <DB 名> | <路径或连接字符串> | approve | <为什么需要人类确认> |

### 1.2 生产配置

| 文件 | 路径 | 动作 | 原因 |
|------|------|------|------|
| <配置名> | <路径> | block | <为什么不应被触碰> |

### 1.3 生产代码 checkout

| 路径 | 动作 | 原因 |
|------|------|------|
| <生产 checkout 路径> | approve | <为什么> |

### 1.4 密钥

| 文件 | 路径 | 动作 | 原因 |
|------|------|------|------|
| <密钥名> | <路径> | block | <为什么> |

### 1.5 CI/CD

| 文件 | 路径 | 动作 | 原因 |
|------|------|------|------|
| <CI/CD 名> | <路径> | block | <为什么> |

---

## 2. 被拦截的工具

| 工具名 | 检查什么 | 方式 |
|--------|---------|------|
| `write_file` | 目标 `path` 参数 | 正则匹配受保护路径 |
| `patch` | 目标 `path` 参数 | 正则匹配受保护路径 |
| `terminal` | `command` 参数 | 正则匹配命令字符串中的受保护模式 |
| <其他> | <检查什么> | <方式> |

---

## 3. 绕路检测模式

| 模式 | 捕获什么 | 动作 |
|------|---------|------|
| `python -c ".*<protected>"` | 内联脚本修改受保护资源 | approve |
| `cat > <protected_path>` | Shell 重定向写受保护路径 | block |
| `sed -i.*<protected>` | 原地编辑受保护文件 | block |
| `cp.*<protected>` | 复制到/从受保护路径 | approve |
| <其他> | <什么> | <动作> |

---

## 4. 工作流状态闸门（如果使用 Layer 2）

| 状态键 | 之前必须完成 | 被阻止的操作 | 信息 |
|--------|------------|------------|------|
| `docs_loaded` | 代码写入 | 写 `src/` 文件 | "先阅读项目文档" |
| `prd_approved` | 实现代码 | 写 `src/` 文件 | "PRD 必须获批" |
| `tests_passing` | 新文件编辑 | 打开新文件 | "先为上一个改动运行测试" |
| `staging_verified` | 生产写入 | 写生产路径 | "先在 staging 验证" |

---

## 5. 环境隔离（如果使用 Layer 3）

| 设置 | 值 |
|------|-----|
| Worktree 基础目录 | `<路径>` |
| Worktree 命名 | `task-<NNN>` |
| 生产路径在 worktree 之外 | <不得在 worktree 内的路径列表> |
| 清理命令 | `git worktree remove ./sandboxes/task-NNN && git branch -d task-NNN` |

---

## 6. 框架特定配置

> 填写你使用的框架部分，删除其他。

### Hermes

- 插件路径：`~/.hermes/plugins/<name>/`
- Hook：`pre_tool_call`
- 配置文件：`<plugin.yaml 路径>`

### Claude Code

- 配置文件：`.claude/settings.json`
- Hook 类型：`PreToolUse`
- 守卫脚本：`<脚本路径列表>`

### Codex CLI

- 沙箱根目录：`<路径>`
- `--allowed-tools`：`<工具>`

### OpenClaw

- 审批配置：`<配置文件路径>`
- 模式：`<列表>`

---

## 7. 测试结果

| 测试 | 预期 | 实际 | 通过？ |
|------|------|------|--------|
| 写受保护 DB | blocked/approved | | |
| Terminal 命令引用受保护路径 | blocked/approved | | |
| 间接绕路（脚本 → 执行） | blocked/approved | | |
| 合法写入非受保护路径 | pass | | |
