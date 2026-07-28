import json

import pytest

from core.workflow_manifest import ManifestError, load_manifest


def write_manifest(root, **updates):
    payload = {
        "schema_version": "1.0",
        "workflow_version": "3.0.0",
        "task_id": "TASK-001",
        "tier_decision": {"declared": "T1", "suggested": "T1"},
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
    path = write_manifest(
        tmp_path, artifacts={"lean_scope": ["../outside.md"]}
    )
    with pytest.raises(ManifestError, match="outside"):
        load_manifest(tmp_path, path)


def test_manifest_rejects_missing_artifact(tmp_path):
    path = write_manifest(tmp_path)
    with pytest.raises(ManifestError, match="does not exist"):
        load_manifest(tmp_path, path)
