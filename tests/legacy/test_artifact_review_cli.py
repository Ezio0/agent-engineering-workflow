import json
import subprocess
import sys


def _write_bundle(tmp_path, *, verdict="PASS", scope_changed=False, node="prd"):
    envelope = {
        "schema_version": "1.0",
        "task_id": "CLI-001",
        "goal": "Deliver a bounded change",
        "non_goals": ["No deployment"],
        "allowed_targets": ["core/example.py"],
        "allowed_change_kinds": ["clarification", "traceability", "testability"],
        "human_required_change_kinds": ["goal", "non-goal", "target-boundary"],
        "authorized_actions": ["documentation", "implementation"],
    }
    state = {
        "schema_version": "1.0",
        "task_id": "CLI-001",
        "node": node,
        "artifact": "retro" if node == "retro" else "prd",
        "author_id": "author-agent",
        "reviewer_id": "reviewer-agent",
        "targets": ["core/example.py"],
        "revision": 0,
        "artifact_digest": "sha256:one",
        "previous_artifact_digest": None,
        "open_finding_ids": [],
    }
    review = {
        "schema_version": "1.0",
        "verdict": verdict,
        "artifact": state["artifact"],
        "scope_changed": scope_changed,
        "change_kinds": ["goal"] if scope_changed else [],
        "findings": (
            [
                {
                    "id": "CLI-REVIEW-001",
                    "severity": "blocking",
                    "evidence": "A material choice is required",
                    "required_change": "Obtain the human choice",
                    "verification": "Record the updated Authority Envelope",
                    "status": "open",
                }
            ]
            if verdict in {"REVISE", "BLOCKED"}
            else []
        ),
    }
    paths = []
    for name, value in (("envelope", envelope), ("state", state), ("verdict", review)):
        path = tmp_path / (name + ".json")
        path.write_text(json.dumps(value), encoding="utf-8")
        paths.append(path)
    return paths


def _run(project_root, paths):
    return subprocess.run(
        [
            sys.executable,
            str(
                project_root
                / "skills"
                / "archive"
                / "orchestrate-delivery-graph"
                / "scripts"
                / "validate_artifact_bundle.py"
            ),
            "--envelope",
            str(paths[0]),
            "--state",
            str(paths[1]),
            "--verdict",
            str(paths[2]),
            "--format",
            "json",
        ],
        cwd=project_root,
        text=True,
        capture_output=True,
        check=False,
    )


def test_cli_pass_returns_advance_json(tmp_path, project_root):
    result = _run(project_root, _write_bundle(tmp_path))
    assert result.returncode == 0, result.stderr
    payload = json.loads(result.stdout)
    assert payload["decision"] == "ADVANCE"
    assert payload["next_node"] == "spec"


def test_cli_escalation_returns_nonpassing_json(tmp_path, project_root):
    result = _run(
        project_root, _write_bundle(tmp_path, verdict="REVISE", scope_changed=True)
    )
    assert result.returncode == 1
    payload = json.loads(result.stdout)
    assert payload["decision"] == "ESCALATE"
    assert payload["code"] == "E_SCOPE"


def test_cli_revise_returns_nonpassing_json(tmp_path, project_root):
    result = _run(project_root, _write_bundle(tmp_path, verdict="REVISE"))
    assert result.returncode == 1
    payload = json.loads(result.stdout)
    assert payload["decision"] == "REVISE"
    assert payload["code"] == "OK_REVISE"


def test_cli_blocked_returns_nonpassing_json(tmp_path, project_root):
    result = _run(project_root, _write_bundle(tmp_path, verdict="BLOCKED"))
    assert result.returncode == 1
    payload = json.loads(result.stdout)
    assert payload["decision"] == "BLOCKED"
    assert payload["code"] == "E_BLOCKED"


def test_cli_terminal_review_returns_complete_json(tmp_path, project_root):
    result = _run(project_root, _write_bundle(tmp_path, node="retro"))
    assert result.returncode == 0
    payload = json.loads(result.stdout)
    assert payload["decision"] == "COMPLETE"
    assert payload["code"] == "OK_COMPLETE"


def test_cli_malformed_input_returns_usage_error(tmp_path, project_root):
    paths = _write_bundle(tmp_path)
    paths[2].write_text("not-json", encoding="utf-8")
    result = _run(project_root, paths)
    assert result.returncode == 2
    payload = json.loads(result.stdout)
    assert payload["code"] == "E_INPUT"
