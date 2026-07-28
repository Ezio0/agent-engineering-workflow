import json
import subprocess

import pytest

from core.workflow_evidence import (
    EvidenceError,
    create_review_decision,
    create_candidate,
    verify_commit_receipt,
)


def _git(root, *args):
    return subprocess.run(
        ["git", *args],
        cwd=root,
        check=True,
        text=True,
        capture_output=True,
    ).stdout.strip()


@pytest.fixture
def git_project(tmp_path):
    _git(tmp_path, "init")
    _git(tmp_path, "config", "user.name", "Test Engineer")
    _git(tmp_path, "config", "user.email", "engineer@example.invalid")
    (tmp_path / "app.txt").write_text("base\n", encoding="utf-8")
    _git(tmp_path, "add", "app.txt")
    _git(tmp_path, "commit", "-m", "chore: initial")
    return tmp_path


def test_candidate_is_deterministic_for_same_index(git_project):
    (git_project / "app.txt").write_text("base\nchange\n", encoding="utf-8")
    _git(git_project, "add", "app.txt")
    first = create_candidate(
        git_project, "TASK-001", ["app.txt"], {}, "3.0.0"
    )
    second = create_candidate(
        git_project, "TASK-001", ["app.txt"], {}, "3.0.0"
    )
    assert first["candidate_id"] == second["candidate_id"]


def test_receipt_verifies_matching_commit(git_project):
    (git_project / "app.txt").write_text("base\napproved\n", encoding="utf-8")
    _git(git_project, "add", "app.txt")
    candidate = create_candidate(
        git_project, "TASK-002", ["app.txt"], {}, "3.0.0"
    )
    commit = _git(git_project, "commit", "-m", "feat: approved candidate")
    assert commit
    sha = _git(git_project, "rev-parse", "HEAD")
    review = {"candidate_id": candidate["candidate_id"], "outcome": "APPROVED"}
    receipt = verify_commit_receipt(git_project, candidate, review, sha)
    assert receipt["verified"] is True
    assert receipt["commit_sha"] == sha


def test_receipt_rejects_stale_review(git_project):
    (git_project / "app.txt").write_text("base\none\n", encoding="utf-8")
    _git(git_project, "add", "app.txt")
    candidate = create_candidate(
        git_project, "TASK-003", ["app.txt"], {}, "3.0.0"
    )
    review = {"candidate_id": "different", "outcome": "APPROVED"}
    with pytest.raises(EvidenceError, match="candidate"):
        verify_commit_receipt(git_project, candidate, review, "HEAD")


def test_candidate_rejects_undeclared_staged_path(git_project):
    (git_project / "app.txt").write_text("base\nchange\n", encoding="utf-8")
    (git_project / "extra.txt").write_text("extra\n", encoding="utf-8")
    _git(git_project, "add", "app.txt", "extra.txt")
    with pytest.raises(EvidenceError, match="target"):
        create_candidate(git_project, "TASK-004", ["app.txt"], {}, "3.0.0")


def test_review_decision_is_scoped_to_candidate(git_project):
    (git_project / "app.txt").write_text("base\nreview\n", encoding="utf-8")
    _git(git_project, "add", "app.txt")
    candidate = create_candidate(
        git_project, "TASK-005", ["app.txt"], {}, "3.0.0"
    )
    review = create_review_decision(
        candidate, "technical-reviewer", "APPROVED"
    )
    assert review["candidate_id"] == candidate["candidate_id"]
    assert review["outcome"] == "APPROVED"
