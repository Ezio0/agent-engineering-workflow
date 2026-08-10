import json

import pytest

from core.workflow_manifest import ManifestError, load_manifest


def write_manifest(root, **updates):
    payload = {
        "schema_version": "1.0",
        "workflow_version": "3.1.0",
        "task_id": "TASK-001",
        "tier_decision": {"declared": "T1", "suggested": "T1"},
        "roles": {
            "human-owner": "owner-1",
            "technical-reviewer": "reviewer-1",
            "authorized-committer": "committer-1",
        },
        "target_files": ["src/app.py"],
        "artifacts": {"lean_scope": ["docs/scope.md"]},
        "incidents": [],
    }
    payload.update(updates)
    path = root / ".workflow" / "manifest.json"
    path.parent.mkdir()
    path.write_text(json.dumps(payload), encoding="utf-8")
    return path


def test_manifest_resolves_declared_artifact(tmp_path):
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs" / "scope.md").write_text("# Scope", encoding="utf-8")
    manifest = load_manifest(tmp_path, write_manifest(tmp_path))
    assert manifest.artifacts["lean_scope"][0] == tmp_path / "docs" / "scope.md"


def test_manifest_rejects_traversal(tmp_path):
    path = write_manifest(tmp_path, artifacts={"lean_scope": ["../outside.md"]})
    with pytest.raises(ManifestError, match="outside"):
        load_manifest(tmp_path, path)


def test_manifest_rejects_missing_artifact(tmp_path):
    path = write_manifest(tmp_path)
    with pytest.raises(ManifestError, match="does not exist"):
        load_manifest(tmp_path, path)


def test_manifest_rejects_target_traversal(tmp_path):
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs" / "scope.md").write_text("# Scope", encoding="utf-8")
    path = write_manifest(tmp_path, target_files=["../outside.py"])
    with pytest.raises(ManifestError, match="outside"):
        load_manifest(tmp_path, path)


def test_manifest_requires_target_files(tmp_path):
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs" / "scope.md").write_text("# Scope", encoding="utf-8")
    path = write_manifest(tmp_path, target_files=[])
    with pytest.raises(ManifestError, match="target_files"):
        load_manifest(tmp_path, path)


def test_manifest_must_be_inside_project_root(tmp_path):
    project = tmp_path / "project"
    project.mkdir()
    outside = tmp_path / "manifest.json"
    outside.write_text('{"schema_version": "1.0"}', encoding="utf-8")
    with pytest.raises(ManifestError, match="inside the project root"):
        load_manifest(project, outside)
