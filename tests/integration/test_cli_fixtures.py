import subprocess
import sys
import json


def _check(project_root, fixture):
    return subprocess.run(
        [
            sys.executable,
            str(project_root / "scripts" / "check_workflow.py"),
            "check",
            "--project-root",
            str(project_root / "examples" / fixture),
            "--format",
            "json",
        ],
        text=True,
        capture_output=True,
    )


def test_minimal_t1_fixture_passes(project_root):
    result = _check(project_root, "minimal-t1")
    assert result.returncode == 0, result.stdout + result.stderr


def test_full_t2_fixture_passes(project_root):
    result = _check(project_root, "full-t2")
    assert result.returncode == 0, result.stdout + result.stderr


def test_review_subcommand_accepts_default_project_root(tmp_path, project_root):
    candidate = tmp_path / "candidate.json"
    candidate.write_text(
        json.dumps({"candidate_id": "candidate-001"}), encoding="utf-8"
    )
    result = subprocess.run(
        [
            sys.executable,
            str(project_root / "scripts" / "check_workflow.py"),
            "review",
            "--candidate",
            str(candidate),
            "--reviewer-role",
            "human-owner",
            "--outcome",
            "APPROVED",
        ],
        text=True,
        capture_output=True,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    assert json.loads(result.stdout)["candidate_id"] == "candidate-001"
