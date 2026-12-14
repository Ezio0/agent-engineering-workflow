#!/usr/bin/env python3
"""Deterministic irreversible-command guard for coding-tool PreToolUse hooks.

Reads a single shared rule file (`config/guard/irreversible-commands.json`) and
decides whether a shell command should be allowed or blocked.

Supported hook protocols:
  - claude / qoder / codex: reads stdin JSON `tool_input.command`;
    allows with exit 0, blocks by writing the reason to stderr and exiting 2.
  - antigravity: reads stdin JSON `toolCall.args.CommandLine`;
    always exits 0 and emits strict JSON on stdout:
    `{"decision": "allow"}` or `{"decision": "deny", "reason": "..."}`.
  - cli: evaluates `--command "..."` directly (exit 0 allow, exit 2 block).
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


DEFAULT_CONFIG_PATH = (
    Path(__file__).resolve().parents[1]
    / "config"
    / "guard"
    / "irreversible-commands.json"
)


class GuardConfigError(ValueError):
    """Raised when the guard rule configuration is missing or invalid."""


@dataclass(frozen=True)
class GuardRule:
    rule_id: str
    category: str
    pattern: re.Pattern[str]
    reason: str


@dataclass(frozen=True)
class GuardDecision:
    allowed: bool
    rule_id: Optional[str] = None
    category: Optional[str] = None
    reason: str = ""


def load_guard_rules(path: Path) -> List[GuardRule]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise GuardConfigError(f"cannot load guard config {path}: {exc}") from exc

    if not isinstance(data, dict) or data.get("schema_version") != "1.0":
        raise GuardConfigError("guard config must be a schema_version 1.0 object")
    raw_rules = data.get("rules")
    if not isinstance(raw_rules, list) or not raw_rules:
        raise GuardConfigError("guard config must define a non-empty rules list")

    rules: List[GuardRule] = []
    seen_ids = set()
    for entry in raw_rules:
        if not isinstance(entry, dict):
            raise GuardConfigError("each guard rule must be an object")
        rule_id = entry.get("id")
        category = entry.get("category")
        pattern_text = entry.get("pattern")
        reason = entry.get("reason")
        if not all(isinstance(v, str) and v.strip() for v in (rule_id, category, pattern_text, reason)):
            raise GuardConfigError("guard rule fields id, category, pattern and reason must be non-empty strings")
        if rule_id in seen_ids:
            raise GuardConfigError(f"duplicate guard rule id: {rule_id}")
        seen_ids.add(rule_id)
        try:
            compiled = re.compile(pattern_text)
        except re.error as exc:
            raise GuardConfigError(f"invalid regex in rule {rule_id}: {exc}") from exc
        rules.append(
            GuardRule(
                rule_id=rule_id,
                category=category,
                pattern=compiled,
                reason=reason,
            )
        )
    return rules


def evaluate_command(command: str, rules: List[GuardRule]) -> GuardDecision:
    if not isinstance(command, str) or not command.strip():
        return GuardDecision(allowed=True)
    for rule in rules:
        if rule.pattern.search(command):
            return GuardDecision(
                allowed=False,
                rule_id=rule.rule_id,
                category=rule.category,
                reason=f"[{rule.rule_id}] {rule.reason}",
            )
    return GuardDecision(allowed=True)


def extract_command_from_payload(
    payload: Dict[str, Any], protocol: str
) -> Tuple[str, str]:
    if not isinstance(payload, dict):
        raise ValueError("hook payload must be a JSON object")

    resolved = protocol
    if protocol == "auto":
        if "toolCall" in payload or "hookEventName" in payload:
            resolved = "antigravity"
        else:
            resolved = "claude"

    if resolved == "antigravity":
        tool_call = payload.get("toolCall")
        if not isinstance(tool_call, dict):
            return resolved, ""
        args = tool_call.get("args")
        if not isinstance(args, dict):
            return resolved, ""
        cmd = args.get("CommandLine") or args.get("command") or ""
        return resolved, cmd if isinstance(cmd, str) else ""

    tool_input = payload.get("tool_input")
    if isinstance(tool_input, dict):
        cmd = tool_input.get("command") or ""
        return resolved, cmd if isinstance(cmd, str) else ""
    cmd = payload.get("command") or ""
    return resolved, cmd if isinstance(cmd, str) else ""


def _emit_result(protocol: str, decision: GuardDecision) -> int:
    if protocol == "antigravity":
        if decision.allowed:
            print(json.dumps({"decision": "allow"}))
        else:
            print(json.dumps({"decision": "deny", "reason": decision.reason}))
        return 0

    if decision.allowed:
        return 0
    print(f"Blocked by irreversible-command guard: {decision.reason}", file=sys.stderr)
    return 2


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Guard shell commands against irreversible operations."
    )
    parser.add_argument(
        "--config",
        type=Path,
        default=DEFAULT_CONFIG_PATH,
        help="Path to irreversible-commands.json",
    )
    parser.add_argument(
        "--protocol",
        choices=("auto", "claude", "antigravity", "qoder", "codex", "cli"),
        default="auto",
        help="Hook input/output protocol.",
    )
    parser.add_argument(
        "--command",
        default=None,
        help="Direct shell command string (bypasses stdin JSON parsing).",
    )
    args = parser.parse_args(argv)

    effective_protocol = "cli" if args.command is not None and args.protocol == "auto" else args.protocol

    try:
        rules = load_guard_rules(args.config)
    except GuardConfigError as exc:
        return _emit_result(
            effective_protocol,
            GuardDecision(allowed=False, rule_id="guard-config-error", reason=str(exc)),
        )

    if args.command is not None:
        decision = evaluate_command(args.command, rules)
        return _emit_result(effective_protocol, decision)

    raw_stdin = sys.stdin.read()
    if not raw_stdin.strip():
        return _emit_result(effective_protocol, GuardDecision(allowed=True))

    try:
        payload = json.loads(raw_stdin)
        resolved_protocol, command = extract_command_from_payload(payload, args.protocol)
    except (json.JSONDecodeError, ValueError) as exc:
        return _emit_result(
            effective_protocol,
            GuardDecision(
                allowed=False,
                rule_id="guard-payload-error",
                reason=f"invalid hook payload: {exc}",
            ),
        )

    decision = evaluate_command(command, rules)
    return _emit_result(resolved_protocol, decision)


if __name__ == "__main__":
    raise SystemExit(main())
