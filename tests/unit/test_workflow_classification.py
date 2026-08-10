import subprocess

from core.workflow_classification import assess_changes, classify_worktree
from core.workflow_policy import load_policy


def test_small_single_file_is_t0(project_root):
    policy = load_policy(project_root / "config" / "workflow-policy.json")
    result = assess_changes(["docs/readme.md"], 5, policy)
    assert result.suggested == "T0"


def test_cross_module_current_change_is_t2(project_root):
    policy = load_policy(project_root / "config" / "workflow-policy.json")
    result = assess_changes(["core/engine.py", "scripts/run.py"], 12, policy)
    assert result.suggested == "T2"
    assert "cross-module" in result.reasons


def test_large_change_threshold_comes_from_policy(project_root):
    policy = load_policy(project_root / "config" / "workflow-policy.json")
    threshold = policy.classification["large_change_lines"]
    result = assess_changes(["core/engine.py"], threshold + 1, policy)
    assert result.suggested == "T2"


def test_interface_marker_uses_path_tokens_not_substrings(project_root):
    policy = load_policy(project_root / "config" / "workflow-policy.json")
    result = assess_changes(["src/capital.py"], 5, policy)
    assert result.suggested == "T0"
    assert "interface-change" not in result.reasons


def test_implementation_and_tests_are_not_cross_module(project_root):
    policy = load_policy(project_root / "config" / "workflow-policy.json")
    result = assess_changes(["core/engine.py", "tests/test_engine.py"], 30, policy)
    assert result.suggested == "T1"
    assert "cross-module" not in result.reasons


def test_explicit_api_path_is_interface_change(project_root):
    policy = load_policy(project_root / "config" / "workflow-policy.json")
    result = assess_changes(["src/api/users.py"], 5, policy)
    assert result.suggested == "T2"
    assert "interface-change" in result.reasons


def test_workflow_scaffolding_is_not_cross_module(project_root):
    policy = load_policy(project_root / "config" / "workflow-policy.json")
    result = assess_changes(
        [
            "AGENTS.md",
            ".workflow/manifest.json",
            ".workflow/artifacts/ADOPT/lean-scope.md",
        ],
        80,
        policy,
    )
    assert result.suggested == "T1"
    assert "cross-module" not in result.reasons


def test_classification_is_scoped_to_selected_project_root(tmp_path, project_root):
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    subprocess.run(
        ["git", "config", "user.name", "Tier Test"], cwd=tmp_path, check=True
    )
    subprocess.run(
        ["git", "config", "user.email", "tier@example.invalid"],
        cwd=tmp_path,
        check=True,
    )
    selected = tmp_path / "selected"
    unrelated = tmp_path / "unrelated"
    selected.mkdir()
    unrelated.mkdir()
    (selected / "readme.md").write_text("base\n", encoding="utf-8")
    (unrelated / "api.py").write_text("base\n", encoding="utf-8")
    subprocess.run(["git", "add", "."], cwd=tmp_path, check=True)
    subprocess.run(["git", "commit", "-qm", "base"], cwd=tmp_path, check=True)
    (selected / "readme.md").write_text("base\nsmall\n", encoding="utf-8")
    (unrelated / "api.py").write_text("base\nlarge interface\n", encoding="utf-8")
    policy = load_policy(project_root / "config" / "workflow-policy.json")
    result = classify_worktree(selected, policy)
    assert result.suggested == "T0"
    assert result.files_changed == 1


def test_classification_counts_rename_source_and_destination(tmp_path, project_root):
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    subprocess.run(
        ["git", "config", "user.name", "Tier Test"], cwd=tmp_path, check=True
    )
    subprocess.run(
        ["git", "config", "user.email", "tier@example.invalid"],
        cwd=tmp_path,
        check=True,
    )
    (tmp_path / "CLAUDE.md").write_text("project guidance\n", encoding="utf-8")
    subprocess.run(["git", "add", "CLAUDE.md"], cwd=tmp_path, check=True)
    subprocess.run(["git", "commit", "-qm", "base"], cwd=tmp_path, check=True)
    (tmp_path / "CLAUDE.md").rename(tmp_path / "AGENTS.md")

    policy = load_policy(project_root / "config" / "workflow-policy.json")
    result = classify_worktree(project_root=tmp_path, policy=policy)
    assert result.files_changed == 2
