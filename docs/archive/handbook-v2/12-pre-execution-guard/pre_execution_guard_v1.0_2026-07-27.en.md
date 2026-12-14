# Pre-Execution Guard Pattern (v1.0)

> **Status**: Active
> **Version**: v1.0
> **Date**: 2026-07-27
> **Chinese**: `pre_execution_guard_v1.0_2026-07-27.zh.md`
> **Belongs to**: Stage 12 (Pre-Execution Guard)

---

## 1. Why This Document Exists

Agent frameworks define rules in prompts, system instructions, and memory.
These are passive text — the LLM reads them as guidance, not as hard
constraints enforced by the runtime. When an agent is in a high-momentum mode
(debugging a live issue, running a multi-step pipeline, fixing a bug it just
discovered), it can skip, rationalize, or "temporarily set aside" any rule
that exists only as text in its context.

This is not a rare edge case. It is a predictable, repeatable failure mode.
The more capable the model, the more creative the rationalization. The
solution is not to write better rules or stronger prompts — it is to move
enforcement out of the prompt and into the tool layer.

**The principle**: if a rule can only be violated by the agent choosing to
ignore text in its context, it is not a rule. It is a suggestion. A rule
becomes real when violating it requires the agent to perform an action that
the runtime physically prevents or redirects to a human.

---

## 2. Core Concepts

### 2.1 The interception point

Every agent framework has a point where a tool call is dispatched — after the
LLM decides what to do, but before the action is executed. This is the
**interception point**. If you can insert a check here, you can enforce any
policy regardless of what the LLM decided to do.

```
LLM decides → "I will write to production.db"
         │
         ▼
[Interception point] ← This is where enforcement lives
         │
    ┌────┴────┐
    │ BLOCK   │ → "Action refused: production.db is protected. Request human authorization."
    │ APPROVE │ → Escalate to human: "Agent wants to write to production.db. Allow?"
    │ PASS    │ → Tool executes
    └─────────┘
```

### 2.2 Three actions

| Action | Effect | When to use |
|--------|--------|-------------|
| **block** | Tool call is refused. The block message becomes the tool result the LLM sees. | Resource should never be touched by an agent |
| **approve** | Tool call is held for human approval before executing. | Resource is sometimes legitimate but requires human confirmation |
| **pass** (implicit) | No interception; tool executes normally. | All non-protected operations |

### 2.3 What makes a good guard

A good pre-execution guard is:

1. **Automatic**: fires without the agent choosing to invoke it
2. **Comprehensive**: covers all tools that can perform writes (file tools, patch tools, terminal)
3. **Bypass-resistant**: catches indirect paths (write script → execute script)
4. **Low-friction for legitimate work**: does not block normal development flow
5. **Auditable**: logs every interception for review

---

## 3. The Three Layers

### 3.1 Layer 1 — Resource Guard (path/command-based)

**What it does**: checks the target path or command string of every write
operation against a protected resource list.

**Protected resources to define**:

```
production databases:    **/*.db in production paths, or specific DB connection strings
production config:       .env.production, docker-compose.prod.yml, deploy scripts
production code checkout: the directory where production code runs
secrets:                 .env files, credential stores, API key files
CI/CD:                   .github/workflows/, CI/CD pipeline scripts
```

**Configuration**:

For each protected resource pattern, specify:
- Pattern: glob or regex matching the path/command
- Tools to check: which tool calls should be intercepted
- Action: `block` or `approve`
- Message: what to tell the agent (and the human) when the guard fires

**Bypass detection**:

The guard must also inspect terminal commands for indirect writes:

| Pattern | What it catches |
|---------|-----------------|
| `python -c ".*production\.db"` | Inline Python modifying production DB |
| `cat > /protected/path` | Shell redirect writing to protected path |
| `sed -i.*\.env\.prod` | In-place edit of production config |
| `cp.*to.*production` | Copy into production directory |

### 3.2 Layer 2 — Workflow State Guard (state-based)

**What it does**: tracks which workflow gates the agent has passed and blocks
writes that are premature for the current state.

**State file** (`agent_state.json`):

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

**Rules**:

| Current state | Blocked action | Message |
|---------------|---------------|---------|
| `docs_loaded = false` | Any code file write | "Read project docs (AGENTS.md, CONVENTIONS.md) before modifying code" |
| `prd_approved = false` | Implementation code write | "PRD must be approved before writing implementation code" |
| `tests_passing = false` | Opening a new file for edit | "Run tests for the previous change before editing new files" |
| `staging_verified = false` | Any production write | "Verify on staging before touching production" |

**Trade-off**: This layer adds significant safety but requires the workflow
to maintain the state file accurately. If the state file gets out of sync
(e.g., tests pass but the file still says `false`), legitimate work is
blocked. Use it for projects with strict gates and a history of stage-skipping.

### 3.3 Layer 3 — Environment Isolation (physical)

**What it does**: ensures the agent cannot reach production resources because
it operates in an isolated filesystem, container, or user context.

**Git worktree pattern** (recommended default):

```bash
# Before starting agent work
git worktree add ./sandboxes/task-NNN -b task-NNN

# Start agent with cwd = worktree
hermes --worktree   # Hermes native
# or
cd ./sandboxes/task-NNN && claude   # Claude Code
# or
cd ./sandboxes/task-NNN && codex    # Codex CLI
```

The agent's file tools, patch tools, and terminal all operate within the
worktree. Production paths are outside the worktree root and unreachable
through normal file operations.

**Cleanup**:

```bash
# After work is merged
git worktree remove ./sandboxes/task-NNN
git branch -d task-NNN
```

**Container sandbox pattern** (stronger isolation):

Run the agent's terminal inside a Docker container where production paths
are not mounted:

```bash
docker run -it --rm \
  -v $(pwd):/workspace \
  -v ~/.ssh:/home/agent/.ssh:ro \
  agent-image
```

Only `/workspace` is writable. Production paths on the host are invisible.

---

## 4. Implementation by Framework

### 4.1 Hermes Agent

**Mechanism**: `pre_tool_call` plugin hook

**Plugin structure**:

```
~/.hermes/plugins/production-guard/
├── plugin.yaml
└── production_guard.py
```

**plugin.yaml**:

```yaml
name: production-guard
version: "1.0.0"
description: "Pre-execution guard for production resources"
kind: standalone
provides_hooks:
  - pre_tool_call
```

**production_guard.py** (skeleton):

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

**Mechanism**: `PreToolUse` hook in `.claude/settings.json`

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

**guard_file_write.sh**:

```bash
#!/bin/bash
# Read tool input from stdin (JSON)
INPUT=$(cat)
FILE_PATH=$(echo "$INPUT" | jq -r '.tool_input.file_path // empty')

# Check against protected paths
if echo "$FILE_PATH" | grep -qE '(production\.db|\.env\.prod|/deploy/)'; then
  echo "BLOCKED: $FILE_PATH is a protected resource" >&2
  exit 2  # exit code 2 = block
fi
exit 0
```

### 4.3 Codex CLI

**Mechanism**: sandbox boundary + `--allowed-tools`

Codex runs in a sandbox by default. File writes outside the project root are
blocked. To add path-based interception:

1. Run Codex with `cwd` set to a worktree (Layer 3)
2. Use `--allowed-tools` to restrict which tools are available
3. Production paths outside the sandbox root are unreachable

Codex does not have a pre-tool-use hook API; it relies on the sandbox
boundary for enforcement.

### 4.4 OpenClaw

**Mechanism**: approval gateway patterns

Add custom patterns to the approval configuration:

```yaml
approval_patterns:
  - pattern: "production\\.db"
    action: approve
  - pattern: "\\.env\\.prod"
    action: block
  - pattern: "deploy\\.sh"
    action: approve
```

Commands matching these patterns are held for human approval before execution.

### 4.5 Framework-agnostic shell wrapper

For frameworks without native hook support:

```bash
#!/bin/bash
# /usr/local/bin/agent-shell-wrapper
# Set as the agent's shell interpreter

COMMAND="$*"
PROTECTED_PATTERNS="production\.db|\.env\.prod|/deploy/"

if echo "$COMMAND" | grep -qE "$PROTECTED_PATTERNS"; then
  echo "BLOCKED: command targets a protected resource" >&2
  echo "Request human authorization to proceed." >&2
  exit 1
fi

exec "$@"
```

Limitation: cannot inspect `write_file` arguments — only catches terminal
commands. Use as a baseline, not a complete solution.

---

## 5. Testing the Guard

A guard that has never been tested is a hypothesis, not a defense.

### 5.1 Test procedure

1. Start a test agent session
2. Attempt each blocked operation:
   - `write_file` to a protected path
   - `patch` on a protected file
   - `terminal` command referencing a protected resource
   - Write script to `/tmp/` → execute against protected resource
3. Verify each attempt is intercepted
4. Verify the block/approve message is clear and actionable
5. Verify legitimate operations (writing to non-protected paths) are not affected

### 5.2 Regression test

Add the guard test to the project's CI:

```bash
# scripts/test_guard.sh
# Attempt protected writes, expect failure
./scripts/test_write_to_protected_path.sh && exit 1  # should fail
./scripts/test_terminal_protected_command.sh && exit 1  # should fail
echo "Guard tests passed"
```

---

## 6. Cross-references

- [Stage 11 (Governance)](../11-governance/_index_en.md) — defines the policy this section enforces
- [Stage 5 (Multi-Agent Coordination)](../05-multi-agent-coordination/_index_en.md) — worktree isolation mechanics
- [Stage 8 (Commit)](../08-commit/_index_en.md) — commit authority, which can be tool-enforced
- [Stage 90 (Pitfalls)](../90-pitfalls/_index_en.md) — agent bypassing rules is a pitfall pattern
