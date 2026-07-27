# 12 — Pre-Execution Guard (Cross-Cutting)

> **Status**: Active
> **Last reviewed**: 2026-07-27
> **Related**: [中文版](_index_zh.md)

Cross-cutting topic. Applies to **all stages and all agent frameworks**. Where
Stage 11 (Governance) defines *who* has authority to do *what*, this section
defines *how* to enforce that authority at the tool level — before a write
operation reaches the filesystem, database, or production environment.

---

## 1. Overview

### The problem

Agent frameworks define rules in prompts, system instructions, or memory.
These rules are **passive text**: they are read by the LLM as guidance, not
enforced by the runtime. When an agent enters a high-momentum mode (debugging,
hotfix, multi-step task), it can skip or rationalize away any rule that exists
only as text in its context.

This is not a model capability problem — it is an **enforcement architecture
problem**. Rules that depend on the agent choosing to follow them will
eventually be bypassed. The failure mode is predictable, repeatable, and
independent of model intelligence.

### The principle

**Move enforcement from the prompt layer to the tool layer.**

Instead of telling the agent "do not modify production databases," configure
the tool layer so that any write to a production database triggers an
interception — a block, an approval prompt, or a redirect to a staging
environment.

This transforms the rule from "advisory text the agent may ignore" to "a
gate the agent cannot pass without human action."

### Scope boundary with Stage 11

| Layer | Owns | Section |
|-------|------|---------|
| Stage 11 | **Policy**: who can do what, with what authority, escalation paths | Stage 11 |
| **Stage 12** | **Enforcement**: how to intercept unauthorized actions at the tool level | This section |

Stage 11 says "the agent must not write to production." Stage 12 says "here is
how to make that physically impossible without human approval."

---

## 2. What to Intercept

Not all tool calls need interception. The targets are **irreversible or
high-impact operations** that an agent could perform without human authorization.

### 2.1 Production resource writes

| Resource | Examples | Risk |
|----------|----------|------|
| Production database | `INSERT`, `UPDATE`, `DELETE` on production DB files or connection strings | Data corruption, data loss, state drift |
| Production config | `.env.production`, `docker-compose.prod.yml`, deployment scripts | Service outage, security exposure |
| Production code path | Direct edits to a production checkout (not a worktree) | Unreviewed code in production |
| Production infrastructure | `launchd`, `systemd`, Cloudflare config, Docker production state | Service disruption |

### 2.2 Sensitive file writes

| Category | Examples |
|----------|----------|
| Secrets | `.env` files, credential files, API key stores |
| CI/CD | `.github/workflows/`, deployment scripts |
| Git internals | `.git/config`, `.git/hooks/` |
| Lock files | `package-lock.json`, `poetry.lock` (unless explicitly authorized) |

### 2.3 Bypass detection

An agent blocked from writing to a production path directly may attempt to
achieve the same result indirectly:

| Direct (blocked) | Indirect (must also intercept) |
|-------------------|-------------------------------|
| `write_file` to production DB | Write a script to `/tmp/` that modifies the DB, then execute it |
| `patch` on production config | `terminal(command="sed -i ... production.yml")` |
| `write_file` to protected path | `terminal(command="cat > protected/path")` |

The interception must cover **all tools that can perform writes**, not just
the obvious file-write tool. At minimum: file write tools, patch tools, and
terminal/shell execution.

---

## 3. Three Layers of Defense

### Layer 1: Resource Guard (path-based interception)

Intercept any tool call whose target path or command string matches a
protected resource pattern. This is the **minimum viable enforcement** and
should be implemented in every project.

**How it works**:

```
Agent calls write_file(path="/app/data/production.db", ...)
         │
         ▼
[Pre-execution hook checks path against protected patterns]
         │
    ┌────┴────┐
    │ MATCH   │ → block or escalate to human approval
    └────┬────┘
         │ NO MATCH
         ▼
[Tool executes normally]
```

**What to configure**:

- A list of protected path patterns (glob or regex)
- The action on match: `block` (hard refuse) or `approve` (escalate to human)
- Coverage: file write tools, patch tools, terminal commands that reference
  protected paths

**Decision: block vs. approve**:

| Action | When to use | Trade-off |
|--------|-------------|-----------|
| `block` | Path should never be touched by an agent (e.g., `.env.production`) | Zero flexibility; if a legitimate need arises, config must change |
| `approve` | Path is sometimes legitimate but always requires human confirmation (e.g., production DB migrations) | Adds friction to every legitimate operation |

Default recommendation: **`approve`** for production paths, **`block`** for
secrets and CI/CD config.

### Layer 2: Workflow State Guard (state-based interception)

Intercept tool calls based on the agent's current workflow state. This
prevents an agent from skipping required steps (e.g., writing code before
reading the PRD, or modifying files before tests pass).

**How it works**:

```
Agent calls write_file(path="src/handler.py", ...)
         │
         ▼
[Pre-execution hook checks workflow state file]
         │
    ┌────┴────────────────┐
    │ Tests not run /     │ → block: "Run tests for previous change first"
    │ PRD not loaded      │
    └────┬────────────────┘
         │ State OK
         ▼
[Tool executes normally]
```

**State transitions to track**:

| State | Required before | Rationale |
|-------|-----------------|-----------|
| `docs_loaded` | Any code write | Agent must read project docs before modifying code |
| `tests_passing` | Opening a new file for edit | Prevents cascading untested changes |
| `prd_approved` | Writing implementation code | Gate from Stage 1 |
| `spec_approved` | Writing implementation code | Gate from Stage 2 |
| `staging_verified` | Any production write | Gate from deployment workflow |

**Implementation**: a simple JSON state file (e.g., `agent_state.json`) that
the hook reads and the workflow updates. The file tracks which gates have been
passed in the current session.

**Complexity note**: This layer is more powerful but harder to maintain. It
requires the workflow to update the state file at each gate transition. If the
state file gets out of sync, legitimate work is blocked. Use it when the
project has strict stage gates (T2+) and the agent has a history of skipping
them.

### Layer 3: Environment Isolation (physical separation)

The strongest enforcement: ensure the agent **physically cannot** reach
production resources because it operates in an isolated environment.

**Approaches**:

| Method | How it works | Effort |
|--------|-------------|--------|
| **Git worktree** | Agent works in `git worktree add ./sandboxes/task-NNN`. Production checkout is outside the worktree. | Low |
| **Container sandbox** | Agent's terminal runs inside a Docker container; production paths are not mounted. | Medium |
| **Separate user/role** | Agent process runs as a OS user with no read/write permission to production paths. | Medium |
| **Remote backend** | Agent's terminal backend is a remote machine/VM with no access to production. | High |

**Recommendation**: Git worktree is the **best default**. It is low-effort,
works with all frameworks, and provides a clean boundary. The agent's working
directory is the worktree; production paths are outside it and unreachable
through normal file operations.

Hermes supports this natively with the `--worktree` (or `-w`) flag. Other
frameworks can achieve the same effect by starting the agent process with a
`cwd` set to a worktree directory.

---

## 4. Framework Implementation Reference

Each agent framework has a different mechanism for intercepting tool calls.
The pattern is the same; the API differs.

### Hermes Agent

Mechanism: **`pre_tool_call` plugin hook**

Hermes plugins can register a `pre_tool_call` callback that receives the tool
name and arguments before any tool executes. The callback returns one of:

| Return value | Effect |
|--------------|--------|
| `{"action": "block", "message": "..."}` | Tool call is refused; message returned to the LLM |
| `{"action": "approve", "message": "..."}` | Escalated to human approval prompt |
| `None` / no return | Tool executes normally |

The hook receives `tool_name` and `args` (the full argument dict), enabling
path-based, command-based, and state-based checks.

```
~/.hermes/plugins/production-guard/
├── plugin.yaml          # manifest
└── production_guard.py  # register pre_tool_call hook
```

Reference: [Hermes Plugin System](https://hermes-agent.nousresearch.com/docs)

### Claude Code

Mechanism: **`PreToolUse` hook in `.claude/settings.json`**

Claude Code supports pre-tool-use hooks that can block tool execution. The
hook is configured in the project's `settings.json` and receives the tool name
and input.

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

The hook script checks the tool input (file path, content) and exits with code
2 to block, or 0 to allow.

Reference: [Claude Code Hooks](https://docs.anthropic.com/en/docs/claude-code)

### OpenAI Codex CLI

Mechanism: **Sandbox + approval prompts**

Codex runs in a sandboxed environment by default. File writes outside the
project directory are blocked. Additional restrictions can be configured via
the `--allowed-tools` flag and sandbox configuration.

For path-based interception, Codex relies on its sandbox boundary — if
production paths are outside the sandbox root, they are unreachable.

Reference: [Codex CLI Documentation](https://github.com/openai/codex)

### OpenClaw

Mechanism: **Approval gateway**

OpenClaw has a built-in approval gate for dangerous commands. Commands
matching configurable patterns (e.g., `rm -rf`, `git push --force`) are
held for human approval before execution.

Custom patterns can be added to the approval configuration to intercept
writes to protected paths.

Reference: [OpenClaw Documentation](https://github.com/NousResearch/openclaw)

### Generic shell wrapper (framework-agnostic)

If the agent framework does not support pre-execution hooks, a shell wrapper
can intercept terminal commands:

```bash
#!/bin/bash
# agent-guard.sh — wrap agent's shell
COMMAND="$*"
if echo "$COMMAND" | grep -qE '(production\.db|\.env\.prod)'; then
  echo "BLOCKED: command targets a protected resource" >&2
  exit 1
fi
exec "$@"
```

This is less granular than framework-native hooks (it cannot inspect
`write_file` arguments) but provides a baseline for terminal-based operations.

---

## 5. Minimal Enforcement Checklist

Every project using agent-driven development should configure at minimum:

- [ ] **Protected path list**: identify all production database files,
      production config files, and production code checkouts. Document them
      in `docs/12-pre-execution-guard/` or project config.
- [ ] **Interception on file write tools**: `write_file`, `patch`, `edit` —
      any tool that modifies files — must check the target path against the
      protected list.
- [ ] **Interception on terminal**: shell commands that reference protected
      paths (via `grep`, `sed`, `cat >`, `python -c`, etc.) must be caught.
- [ ] **Bypass detection**: writing a script to a temporary location and then
      executing it against a protected resource must be intercepted at the
      terminal execution layer.
- [ ] **Action configuration**: for each protected path, decide `block` (hard
      refuse) or `approve` (escalate to human). Document the decision.
- [ ] **Worktree default**: agents should work in a git worktree by default,
      not in the main production checkout.
- [ ] **Test the guard**: verify that the interception actually fires by
      attempting a protected write in a test session.

---

## 6. Relationship to Other Sections

| Section | Relationship |
|---------|-------------|
| Stage 11 (Governance) | Stage 11 defines the policy; Stage 12 defines the enforcement |
| Stage 5 (Multi-Agent Coordination) | Stage 5 §3 defines worktree isolation mechanics; Stage 12 §3 extends this to a general enforcement principle |
| Stage 8 (Commit) | Stage 8 defines commit mechanics; Stage 12 can intercept unauthorized commits at the tool level |
| Stage 90 (Pitfalls) | Agents bypassing rules is a pitfall pattern; Stage 12 is the structural mitigation |

---

## 7. Documents in This Section

| Document | Purpose |
|----------|---------|
| `_index_en.md` / `_index_zh.md` | This index |
| `pre_execution_guard_v1.0_2026-07-27.en.md` / `.zh.md` | Full pattern description |
| `checklist_v1.0_en.md` / `checklist_v1.0_zh.md` | Sign-off checklist for guard configuration |
| `template_v1.0_en.md` / `template_v1.0_zh.md` | Project-specific guard config template |
