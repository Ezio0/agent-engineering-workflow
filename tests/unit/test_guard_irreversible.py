import json
import subprocess
import sys
from pathlib import Path

import pytest

from scripts.guard_irreversible import (
    GuardConfigError,
    evaluate_command,
    extract_command_from_payload,
    load_guard_rules,
)


@pytest.fixture
def guard_config(project_root: Path) -> Path:
    return project_root / "config" / "guard" / "irreversible-commands.json"


@pytest.fixture
def guard_script(project_root: Path) -> Path:
    return project_root / "scripts" / "guard_irreversible.py"


@pytest.mark.parametrize(
    "command,expected_rule",
    [
        ("git push", "git-push"),
        ("git push origin main", "git-push"),
        ("git push --force origin main", "git-push"),
        ("git push --dry-run", "git-push"),
        ("git push; echo done", "git-push"),
        ("(git push)", "git-push"),
        ("git push&&true", "git-push"),
        ("/usr/bin/git push origin main", "git-push"),
        ("git -C repo push origin main", "git-push"),
        ("git --git-dir /tmp/repo push origin main", "git-push"),
        ("git status && git push origin main", "git-push"),
        ("git reset --hard HEAD~1", "git-reset-hard"),
        ("git reset --hard; true", "git-reset-hard"),
        ("git branch -D old-branch", "git-branch-force-delete"),
        ("git branch -d -f old-branch", "git-branch-force-delete"),
        ("git branch -df old-branch", "git-branch-force-delete"),
        ("git branch --delete --force old-branch", "git-branch-force-delete"),
        ("git clean -fd", "git-clean-force"),
        ("git clean --force", "git-clean-force"),
        ("bash scripts/deploy.sh", "deploy-script"),
        ("bash scripts/deploy.sh; echo done", "deploy-script"),
        ('bash "scripts/deploy.sh"', "deploy-script"),
        ("./scripts/deploy.sh --prod", "deploy-script"),
        ("launchctl kickstart -k gui/501/com.example.app", "launchctl-control"),
        ("/bin/launchctl kickstart -k gui/501/com.example.app", "launchctl-control"),
        ("launchctl unload ~/Library/LaunchAgents/app.plist", "launchctl-control"),
        ("pkill -f worker-daemon", "pkill-service"),
        ("pkill -ef worker-daemon", "pkill-service"),
        ("pkill --full worker-daemon", "pkill-service"),
        ("killall worker", "pkill-service"),
        ("rm -rf ~/", "rm-rf-root-or-home"),
        ("rm -rf /", "rm-rf-root-or-home"),
        ("rm -rf /*", "rm-rf-root-or-home"),
        ("rm -r -f /", "rm-rf-root-or-home"),
        ("rm -f -r ~/", "rm-rf-root-or-home"),
        ("rm --recursive --force /", "rm-rf-root-or-home"),
        ('rm -rf "$HOME"', "rm-rf-root-or-home"),
        ("rm -rf ${HOME}", "rm-rf-root-or-home"),
    ],
)
def test_blocks_irreversible_commands(guard_config, command, expected_rule):
    rules = load_guard_rules(guard_config)
    decision = evaluate_command(command, rules)
    assert decision.allowed is False
    assert decision.rule_id == expected_rule


@pytest.mark.parametrize(
    "command",
    [
        "git status",
        "git diff --stat",
        "git log -5 --oneline",
        "git branch -a",
        "python3 -B -m pytest -p no:cacheprovider -q",
        "python3 scripts/check_workflow.py check --project-root .",
        "rm -rf ./tmp-build",
        "launchctl list",
    ],
)
def test_allows_safe_commands(guard_config, command):
    rules = load_guard_rules(guard_config)
    decision = evaluate_command(command, rules)
    assert decision.allowed is True
    assert decision.rule_id is None


@pytest.mark.parametrize("protocol", ["claude", "qoder", "codex"])
def test_cli_hook_blocks_with_exit_2(guard_script, guard_config, protocol):
    payload = {"tool_name": "Bash", "tool_input": {"command": "git push --dry-run"}}
    proc = subprocess.run(
        [
            sys.executable,
            str(guard_script),
            "--config",
            str(guard_config),
            "--protocol",
            protocol,
        ],
        input=json.dumps(payload),
        text=True,
        capture_output=True,
        check=False,
    )
    assert proc.returncode == 2
    assert "git-push" in proc.stderr


@pytest.mark.parametrize("protocol", ["claude", "qoder", "codex"])
def test_cli_hook_allows_with_exit_0(guard_script, guard_config, protocol):
    payload = {"tool_name": "Bash", "tool_input": {"command": "git status"}}
    proc = subprocess.run(
        [
            sys.executable,
            str(guard_script),
            "--config",
            str(guard_config),
            "--protocol",
            protocol,
        ],
        input=json.dumps(payload),
        text=True,
        capture_output=True,
        check=False,
    )
    assert proc.returncode == 0
    assert proc.stderr == ""


def test_antigravity_protocol_emits_deny_json_with_exit_0(guard_script, guard_config):
    payload = {
        "hookEventName": "PreToolUse",
        "toolCall": {
            "id": "call_1",
            "name": "run_command",
            "args": {"CommandLine": "git push --dry-run"},
        },
    }
    proc = subprocess.run(
        [
            sys.executable,
            str(guard_script),
            "--config",
            str(guard_config),
            "--protocol",
            "antigravity",
        ],
        input=json.dumps(payload),
        text=True,
        capture_output=True,
        check=False,
    )
    assert proc.returncode == 0
    result = json.loads(proc.stdout)
    assert result["decision"] == "deny"
    assert "git-push" in result["reason"]


def test_antigravity_protocol_emits_allow_json_with_exit_0(guard_script, guard_config):
    payload = {
        "hookEventName": "PreToolUse",
        "toolCall": {
            "id": "call_2",
            "name": "run_command",
            "args": {"CommandLine": "git diff"},
        },
    }
    proc = subprocess.run(
        [
            sys.executable,
            str(guard_script),
            "--config",
            str(guard_config),
            "--protocol",
            "antigravity",
        ],
        input=json.dumps(payload),
        text=True,
        capture_output=True,
        check=False,
    )
    assert proc.returncode == 0
    assert json.loads(proc.stdout) == {"decision": "allow"}


def test_auto_protocol_detects_payload_shape():
    proto, cmd = extract_command_from_payload(
        {"toolCall": {"args": {"CommandLine": "git status"}}}, "auto"
    )
    assert proto == "antigravity"
    assert cmd == "git status"

    proto2, cmd2 = extract_command_from_payload(
        {"tool_input": {"command": "pytest"}}, "auto"
    )
    assert proto2 == "claude"
    assert cmd2 == "pytest"


def test_fail_closed_on_missing_config(guard_script, tmp_path):
    missing = tmp_path / "does-not-exist.json"
    proc_claude = subprocess.run(
        [
            sys.executable,
            str(guard_script),
            "--config",
            str(missing),
            "--protocol",
            "claude",
            "--command",
            "git status",
        ],
        text=True,
        capture_output=True,
        check=False,
    )
    assert proc_claude.returncode == 2

    proc_agy = subprocess.run(
        [
            sys.executable,
            str(guard_script),
            "--config",
            str(missing),
            "--protocol",
            "antigravity",
            "--command",
            "git status",
        ],
        text=True,
        capture_output=True,
        check=False,
    )
    assert proc_agy.returncode == 0
    assert json.loads(proc_agy.stdout)["decision"] == "deny"


def test_invalid_config_raises(tmp_path):
    bad = tmp_path / "bad.json"
    bad.write_text(json.dumps({"schema_version": "1.0", "rules": []}), encoding="utf-8")
    with pytest.raises(GuardConfigError):
        load_guard_rules(bad)


def test_fail_closed_on_malformed_json_stdin(guard_script, guard_config):
    proc_claude = subprocess.run(
        [
            sys.executable,
            str(guard_script),
            "--config",
            str(guard_config),
            "--protocol",
            "claude",
        ],
        input="{not-valid-json",
        text=True,
        capture_output=True,
        check=False,
    )
    assert proc_claude.returncode == 2
    assert "invalid hook payload" in proc_claude.stderr

    proc_agy = subprocess.run(
        [
            sys.executable,
            str(guard_script),
            "--config",
            str(guard_config),
            "--protocol",
            "antigravity",
        ],
        input="{not-valid-json",
        text=True,
        capture_output=True,
        check=False,
    )
    assert proc_agy.returncode == 0
    assert json.loads(proc_agy.stdout)["decision"] == "deny"


def test_git_prefix_regex_does_not_catastrophically_backtrack(guard_config):
    import time

    rules = load_guard_rules(guard_config)
    long_flags = "git " + " ".join(["-a"] * 60) + " status"
    start = time.monotonic()
    decision = evaluate_command(long_flags, rules)
    elapsed = time.monotonic() - start
    assert decision.allowed is True
    assert elapsed < 0.2
