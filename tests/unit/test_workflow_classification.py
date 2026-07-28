from core.workflow_classification import assess_changes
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
