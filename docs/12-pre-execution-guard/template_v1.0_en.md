# Pre-Execution Guard Configuration Template (v1.0)

> **Purpose**: A blank template for defining project-specific guard rules.
> **How to use**: Copy this file → fill in the sections → save as `<project>_guard_config_v1.0_<date>.en.md` in this folder.
> **Related**: [中文模板](template_v1.0_zh.md)

---

# Guard Configuration: <Project Name>

> **Version**: v1.0
> **Date**: YYYY-MM-DD
> **Author**: <your name>
> **Framework**: <Hermes | Claude Code | Codex | OpenClaw | Other>
> **Status**: Draft | Active | Deprecated

---

## 1. Protected Resources

### 1.1 Production databases

| Resource | Path / pattern | Action | Reason |
|----------|---------------|--------|--------|
| <DB name> | <path or connection string> | approve | <why this needs human confirmation> |

### 1.2 Production config

| File | Path | Action | Reason |
|------|------|--------|--------|
| <config name> | <path> | block | <why this should never be touched> |

### 1.3 Production code checkout

| Path | Action | Reason |
|------|--------|--------|
| <production checkout path> | approve | <why> |

### 1.4 Secrets

| File | Path | Action | Reason |
|------|------|--------|--------|
| <secret name> | <path> | block | <why> |

### 1.5 CI/CD

| File | Path | Action | Reason |
|------|------|--------|--------|
| <CI/CD name> | <path> | block | <why> |

---

## 2. Intercepted Tools

| Tool name | What to check | How |
|-----------|--------------|-----|
| `write_file` | target `path` arg | regex match against protected paths |
| `patch` | target `path` arg | regex match against protected paths |
| `terminal` | `command` arg | regex match against protected patterns in command string |
| <other> | <what to check> | <how> |

---

## 3. Bypass Detection Patterns

| Pattern | What it catches | Action |
|---------|----------------|--------|
| `python -c ".*<protected>"` | Inline script modifying protected resource | approve |
| `cat > <protected_path>` | Shell redirect to protected path | block |
| `sed -i.*<protected>` | In-place edit of protected file | block |
| `cp.*<protected>` | Copy to/from protected path | approve |
| <other> | <what> | <action> |

---

## 4. Workflow State Gates (if using Layer 2)

| State key | Required before | Blocked action | Message |
|-----------|----------------|---------------|---------|
| `docs_loaded` | code write | file write to `src/` | "Read project docs first" |
| `prd_approved` | implementation code | file write to `src/` | "PRD must be approved" |
| `tests_passing` | new file edit | opening new file | "Run tests for previous change first" |
| `staging_verified` | production write | write to production path | "Verify on staging first" |

---

## 5. Environment Isolation (if using Layer 3)

| Setting | Value |
|---------|-------|
| Worktree base dir | `<path>` |
| Worktree naming | `task-<NNN>` |
| Production paths outside worktree | <list of paths that must NOT be inside worktree> |
| Cleanup command | `git worktree remove ./sandboxes/task-NNN && git branch -d task-NNN` |

---

## 6. Framework-Specific Config

> Fill in the section for your framework. Delete others.

### Hermes

- Plugin path: `~/.hermes/plugins/<name>/`
- Hook: `pre_tool_call`
- Config file: `<plugin.yaml path>`

### Claude Code

- Settings file: `.claude/settings.json`
- Hook type: `PreToolUse`
- Guard scripts: `<list of script paths>`

### Codex CLI

- Sandbox root: `<path>`
- `--allowed-tools`: `<tools>`

### OpenClaw

- Approval config: `<config file path>`
- Patterns: `<list>`

---

## 7. Test Results

| Test | Expected | Actual | Pass? |
|------|----------|--------|-------|
| Write to protected DB | blocked/approved | | |
| Terminal command targeting protected path | blocked/approved | | |
| Indirect bypass (script → execute) | blocked/approved | | |
| Legitimate write to non-protected path | pass | | |
