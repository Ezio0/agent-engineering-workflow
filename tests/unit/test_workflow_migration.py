import pytest

from core.workflow_migration import MigrationError, propose_manifest
from core.workflow_policy import load_policy


def test_migration_refuses_ambiguous_artifacts(tmp_path, project_root):
    workflow = tmp_path / ".workflow"
    workflow.mkdir()
    (workflow / "tier").write_text("tier: T1\n", encoding="utf-8")
    docs = tmp_path / "docs" / "00-positioning"
    docs.mkdir(parents=True)
    (docs / "one.md").write_text("# One", encoding="utf-8")
    (docs / "two.md").write_text("# Two", encoding="utf-8")
    policy = load_policy(project_root / "config" / "workflow-policy.json")
    with pytest.raises(MigrationError, match="ambiguous"):
        propose_manifest(tmp_path, policy)
    assert not (workflow / "manifest.json").exists()


def test_migration_proposes_unique_t1_manifest(tmp_path, project_root):
    workflow = tmp_path / ".workflow"
    workflow.mkdir()
    (workflow / "tier").write_text("tier: T1\n", encoding="utf-8")
    docs = tmp_path / "docs" / "00-positioning"
    docs.mkdir(parents=True)
    (docs / "scope.md").write_text("# Scope", encoding="utf-8")
    policy = load_policy(project_root / "config" / "workflow-policy.json")
    proposal = propose_manifest(tmp_path, policy)
    assert proposal["tier_decision"]["declared"] == "T1"
    assert proposal["artifacts"]["lean_scope"] == [
        "docs/00-positioning/scope.md"
    ]
