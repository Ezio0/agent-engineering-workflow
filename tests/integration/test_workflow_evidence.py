import json
import subprocess
import sys

import pytest

from core.workflow_evidence import (
    EvidenceError,
    create_review_decision,
    create_candidate,
    verify_commit_receipt,
)
from core.workflow_manifest import load_manifest
from core.workflow_policy import load_policy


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
    workflow = tmp_path / ".workflow"
    workflow.mkdir()
    (workflow / "scope.md").write_text("# Scope\n", encoding="utf-8")
    manifest = {
        "schema_version": "1.0",
        "workflow_version": "4.0.0",
        "task_id": "TASK-EVIDENCE",
        "tier_decision": {"declared": "T1", "suggested": "T1"},
        "roles": {
            "human-owner": "owner-1",
            "technical-reviewer": "reviewer-1",
            "authorized-committer": "committer-1",
        },
        "target_files": ["app.txt"],
        "artifacts": {"lean_scope": [".workflow/scope.md"]},
        "incidents": [],
    }
    (workflow / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    (tmp_path / "app.txt").write_text("base\n", encoding="utf-8")
    _git(tmp_path, "add", ".workflow/manifest.json", ".workflow/scope.md", "app.txt")
    _git(tmp_path, "commit", "-m", "chore: initial")
    return tmp_path


@pytest.fixture
def workflow_policy(project_root):
    return load_policy(project_root / "config" / "workflow-policy.json")


@pytest.fixture
def workflow_manifest(git_project):
    return load_manifest(git_project, git_project / ".workflow" / "manifest.json")


def _candidate(
    git_project,
    workflow_manifest,
    workflow_policy,
    implementer_id="worker-1",
):
    return create_candidate(
        git_project,
        workflow_manifest,
        {},
        workflow_policy,
        implementer_id,
    )


def test_candidate_is_deterministic_for_same_index(
    git_project, workflow_manifest, workflow_policy
):
    (git_project / "app.txt").write_text("base\nchange\n", encoding="utf-8")
    _git(git_project, "add", "app.txt")
    first = _candidate(git_project, workflow_manifest, workflow_policy)
    second = _candidate(git_project, workflow_manifest, workflow_policy)
    assert first["candidate_id"] == second["candidate_id"]


def test_receipt_verifies_matching_commit(
    git_project, workflow_manifest, workflow_policy
):
    (git_project / "app.txt").write_text("base\napproved\n", encoding="utf-8")
    _git(git_project, "add", "app.txt")
    candidate = _candidate(git_project, workflow_manifest, workflow_policy)
    commit = _git(git_project, "commit", "-m", "feat: approved candidate")
    assert commit
    sha = _git(git_project, "rev-parse", "HEAD")
    review = create_review_decision(
        candidate,
        workflow_manifest,
        "technical-reviewer",
        "reviewer-1",
        "APPROVED",
        workflow_policy,
    )
    receipt = verify_commit_receipt(
        git_project,
        candidate,
        review,
        sha,
        workflow_policy,
        workflow_manifest,
        "committer-1",
    )
    assert receipt["verified"] is True
    assert receipt["commit_sha"] == sha


def test_receipt_rejects_stale_review(git_project, workflow_manifest, workflow_policy):
    (git_project / "app.txt").write_text("base\none\n", encoding="utf-8")
    _git(git_project, "add", "app.txt")
    candidate = _candidate(git_project, workflow_manifest, workflow_policy)
    other_candidate = _candidate(
        git_project, workflow_manifest, workflow_policy, "worker-2"
    )
    review = create_review_decision(
        other_candidate,
        workflow_manifest,
        "technical-reviewer",
        "reviewer-1",
        "APPROVED",
        workflow_policy,
    )
    with pytest.raises(EvidenceError, match="candidate"):
        verify_commit_receipt(
            git_project,
            candidate,
            review,
            "HEAD",
            workflow_policy,
            workflow_manifest,
            "committer-1",
        )


def test_candidate_rejects_undeclared_staged_path(
    git_project, workflow_manifest, workflow_policy
):
    (git_project / "app.txt").write_text("base\nchange\n", encoding="utf-8")
    (git_project / "extra.txt").write_text("extra\n", encoding="utf-8")
    _git(git_project, "add", "app.txt", "extra.txt")
    with pytest.raises(EvidenceError, match="target"):
        _candidate(git_project, workflow_manifest, workflow_policy)


def test_candidate_rejects_unstaged_declared_target(git_project, workflow_policy):
    manifest_path = git_project / ".workflow" / "manifest.json"
    manifest_data = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest_data["target_files"] = ["app.txt", "future.txt"]
    manifest_path.write_text(json.dumps(manifest_data), encoding="utf-8")
    _git(git_project, "add", ".workflow/manifest.json")
    _git(git_project, "commit", "-m", "test: expand target boundary")
    workflow_manifest = load_manifest(git_project, manifest_path)
    (git_project / "app.txt").write_text("base\nchange\n", encoding="utf-8")
    _git(git_project, "add", "app.txt")
    with pytest.raises(EvidenceError, match="missing"):
        _candidate(git_project, workflow_manifest, workflow_policy)


def test_review_decision_is_scoped_to_candidate(
    git_project, workflow_manifest, workflow_policy
):
    (git_project / "app.txt").write_text("base\nreview\n", encoding="utf-8")
    _git(git_project, "add", "app.txt")
    candidate = _candidate(git_project, workflow_manifest, workflow_policy)
    review = create_review_decision(
        candidate,
        workflow_manifest,
        "technical-reviewer",
        "reviewer-1",
        "APPROVED",
        workflow_policy,
    )
    assert review["candidate_id"] == candidate["candidate_id"]
    assert review["outcome"] == "APPROVED"
    assert review["review_id"]


def test_receipt_rejects_tampered_candidate(
    git_project, workflow_manifest, workflow_policy
):
    (git_project / "app.txt").write_text("base\ntamper\n", encoding="utf-8")
    _git(git_project, "add", "app.txt")
    candidate = _candidate(git_project, workflow_manifest, workflow_policy)
    review = create_review_decision(
        candidate,
        workflow_manifest,
        "technical-reviewer",
        "reviewer-1",
        "APPROVED",
        workflow_policy,
    )
    candidate["target_files"] = ["other.txt"]
    _git(git_project, "commit", "-m", "feat: candidate")
    with pytest.raises(EvidenceError, match="payload"):
        verify_commit_receipt(
            git_project,
            candidate,
            review,
            "HEAD",
            workflow_policy,
            workflow_manifest,
            "committer-1",
        )


def test_review_rejects_implementer_self_review(
    git_project, workflow_manifest, workflow_policy
):
    (git_project / "app.txt").write_text("base\nself review\n", encoding="utf-8")
    _git(git_project, "add", "app.txt")
    candidate = _candidate(
        git_project, workflow_manifest, workflow_policy, "reviewer-1"
    )
    with pytest.raises(EvidenceError, match="independent"):
        create_review_decision(
            candidate,
            workflow_manifest,
            "technical-reviewer",
            "reviewer-1",
            "APPROVED",
            workflow_policy,
        )


def test_review_rejects_unauthorized_role(
    git_project, workflow_manifest, workflow_policy
):
    (git_project / "app.txt").write_text("base\nrole\n", encoding="utf-8")
    _git(git_project, "add", "app.txt")
    candidate = _candidate(git_project, workflow_manifest, workflow_policy)
    with pytest.raises(EvidenceError, match="authorized"):
        create_review_decision(
            candidate,
            workflow_manifest,
            "the-implementer-itself",
            "reviewer-1",
            "APPROVED",
            workflow_policy,
        )


def test_receipt_rejects_tampered_review(
    git_project, workflow_manifest, workflow_policy
):
    (git_project / "app.txt").write_text("base\nreview tamper\n", encoding="utf-8")
    _git(git_project, "add", "app.txt")
    candidate = _candidate(git_project, workflow_manifest, workflow_policy)
    review = create_review_decision(
        candidate,
        workflow_manifest,
        "technical-reviewer",
        "reviewer-1",
        "CHANGES_REQUESTED",
        workflow_policy,
    )
    review["outcome"] = "APPROVED"
    _git(git_project, "commit", "-m", "feat: candidate")
    with pytest.raises(EvidenceError, match="review review_id"):
        verify_commit_receipt(
            git_project,
            candidate,
            review,
            "HEAD",
            workflow_policy,
            workflow_manifest,
            "committer-1",
        )


def test_review_rejects_actor_not_assigned_by_manifest(
    git_project, workflow_manifest, workflow_policy
):
    (git_project / "app.txt").write_text(
        "base\nunassigned reviewer\n", encoding="utf-8"
    )
    _git(git_project, "add", "app.txt")
    candidate = _candidate(git_project, workflow_manifest, workflow_policy)
    with pytest.raises(EvidenceError, match="Manifest role assignment"):
        create_review_decision(
            candidate,
            workflow_manifest,
            "technical-reviewer",
            "unassigned-attacker",
            "APPROVED",
            workflow_policy,
        )


def test_review_rejects_manifest_changed_after_candidate(
    git_project, workflow_manifest, workflow_policy
):
    (git_project / "app.txt").write_text("base\nmanifest changes\n", encoding="utf-8")
    _git(git_project, "add", "app.txt")
    candidate = _candidate(git_project, workflow_manifest, workflow_policy)
    manifest_path = git_project / ".workflow" / "manifest.json"
    data = json.loads(manifest_path.read_text(encoding="utf-8"))
    data["roles"]["technical-reviewer"] = "reviewer-2"
    manifest_path.write_text(json.dumps(data), encoding="utf-8")
    changed_manifest = load_manifest(git_project, manifest_path)
    with pytest.raises(EvidenceError, match="Manifest binding"):
        create_review_decision(
            candidate,
            changed_manifest,
            "technical-reviewer",
            "reviewer-2",
            "APPROVED",
            workflow_policy,
        )


def test_candidate_rejects_manifest_not_matching_index(git_project, workflow_policy):
    manifest_path = git_project / ".workflow" / "manifest.json"
    data = json.loads(manifest_path.read_text(encoding="utf-8"))
    data["roles"]["technical-reviewer"] = "reviewer-2"
    manifest_path.write_text(json.dumps(data), encoding="utf-8")
    changed_manifest = load_manifest(git_project, manifest_path)
    (git_project / "app.txt").write_text("base\nindex mismatch\n", encoding="utf-8")
    _git(git_project, "add", "app.txt")
    with pytest.raises(EvidenceError, match="Candidate index"):
        _candidate(git_project, changed_manifest, workflow_policy)


def test_candidate_includes_both_paths_for_rename(git_project, workflow_policy):
    manifest_path = git_project / ".workflow" / "manifest.json"
    data = json.loads(manifest_path.read_text(encoding="utf-8"))
    data["target_files"] = ["AGENTS.md", "CLAUDE.md"]
    manifest_path.write_text(json.dumps(data), encoding="utf-8")
    (git_project / "CLAUDE.md").write_text("project guidance\n", encoding="utf-8")
    _git(git_project, "add", ".workflow/manifest.json", "CLAUDE.md")
    _git(git_project, "commit", "-m", "test: add source instructions")
    workflow_manifest = load_manifest(git_project, manifest_path)

    (git_project / "CLAUDE.md").unlink()
    (git_project / "AGENTS.md").write_text("project guidance\n", encoding="utf-8")
    _git(git_project, "add", "-A")
    candidate = _candidate(git_project, workflow_manifest, workflow_policy)
    assert candidate["staged_files"] == ["AGENTS.md", "CLAUDE.md"]


def test_receipt_rejects_unassigned_committer(
    git_project, workflow_manifest, workflow_policy
):
    (git_project / "app.txt").write_text("base\ncommitter\n", encoding="utf-8")
    _git(git_project, "add", "app.txt")
    candidate = _candidate(git_project, workflow_manifest, workflow_policy)
    review = create_review_decision(
        candidate,
        workflow_manifest,
        "technical-reviewer",
        "reviewer-1",
        "APPROVED",
        workflow_policy,
    )
    _git(git_project, "commit", "-m", "feat: candidate")
    with pytest.raises(EvidenceError, match="committer identity"):
        verify_commit_receipt(
            git_project,
            candidate,
            review,
            "HEAD",
            workflow_policy,
            workflow_manifest,
            "unassigned-committer",
        )


def test_candidate_cli_uses_manifest_task_tier_and_targets(git_project, project_root):
    (git_project / "app.txt").write_text("base\ncli\n", encoding="utf-8")
    _git(git_project, "add", "app.txt")
    result = subprocess.run(
        [
            sys.executable,
            str(project_root / "scripts" / "check_workflow.py"),
            "candidate",
            "--project-root",
            str(git_project),
            "--implementer-id",
            "worker-1",
            "--target",
            "app.txt",
        ],
        text=True,
        capture_output=True,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    candidate = json.loads(result.stdout)
    assert candidate["task_id"] == "TASK-EVIDENCE"
    assert candidate["declared_tier"] == "T1"
    assert candidate["target_files"] == ["app.txt"]
    assert candidate["manifest_binding"]["role_assignments"] == {
        "authorized-committer": "committer-1",
        "human-owner": "owner-1",
        "technical-reviewer": "reviewer-1",
    }


def test_review_cli_requires_manifest_assigned_actor(git_project, project_root):
    (git_project / "app.txt").write_text("base\ncli review\n", encoding="utf-8")
    _git(git_project, "add", "app.txt")
    candidate_result = subprocess.run(
        [
            sys.executable,
            str(project_root / "scripts" / "check_workflow.py"),
            "candidate",
            "--project-root",
            str(git_project),
            "--implementer-id",
            "worker-1",
            "--target",
            "app.txt",
        ],
        text=True,
        capture_output=True,
    )
    assert candidate_result.returncode == 0, candidate_result.stdout
    candidate_path = git_project / "candidate.json"
    candidate_path.write_text(candidate_result.stdout, encoding="utf-8")

    base_command = [
        sys.executable,
        str(project_root / "scripts" / "check_workflow.py"),
        "review",
        "--project-root",
        str(git_project),
        "--candidate",
        str(candidate_path),
        "--reviewer-role",
        "technical-reviewer",
        "--outcome",
        "APPROVED",
    ]
    rejected = subprocess.run(
        [*base_command, "--reviewer-id", "unassigned-attacker"],
        text=True,
        capture_output=True,
    )
    assert rejected.returncode == 3
    assert "Manifest role assignment" in rejected.stdout

    approved = subprocess.run(
        [*base_command, "--reviewer-id", "reviewer-1"],
        text=True,
        capture_output=True,
    )
    assert approved.returncode == 0, approved.stdout + approved.stderr
