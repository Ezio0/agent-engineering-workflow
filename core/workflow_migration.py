from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List

from .workflow_policy import WorkflowPolicy


class MigrationError(ValueError):
    """Raised when legacy project state cannot be migrated deterministically."""


LEGACY_ARTIFACT_DIRS = {
    "lean_scope": "docs/00-positioning",
    "positioning": "docs/00-positioning",
    "prd": "docs/01-prd",
    "spec": "docs/02-spec",
    "plan": "docs/03-plan",
    "test_plan": "docs/04-test-plan",
}


def _read_tier(root: Path) -> str:
    path = root / ".workflow" / "tier"
    if not path.is_file():
        raise MigrationError("legacy .workflow/tier is missing")
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip().lower().startswith("tier:"):
            return line.split(":", 1)[1].strip().upper()
    raise MigrationError("legacy Tier declaration is invalid")


def _candidates(root: Path, kind: str) -> List[Path]:
    relative = LEGACY_ARTIFACT_DIRS.get(kind)
    if relative is None:
        if kind == "kanban":
            return [
                path
                for path in (root / "kanban.md", root / ".kanban" / "README.md")
                if path.exists()
            ]
        return []
    directory = root / relative
    if not directory.is_dir():
        return []
    return sorted(
        path
        for path in directory.glob("*.md")
        if not any(
            marker in path.name.lower()
            for marker in ("template", "checklist", "_index")
        )
    )


def propose_manifest(project_root: Path, policy: WorkflowPolicy) -> Dict[str, Any]:
    root = project_root.resolve()
    tier = _read_tier(root)
    if tier not in policy.tiers:
        raise MigrationError("legacy Tier is not supported by Policy")
    artifacts = {}
    for kind in policy.tiers[tier]["required_artifacts"]:
        candidates = _candidates(root, kind)
        if len(candidates) != 1:
            raise MigrationError(
                "%s artifact is ambiguous or missing; candidates=%s"
                % (kind, [str(path.relative_to(root)) for path in candidates])
            )
        artifacts[kind] = [str(candidates[0].relative_to(root))]
    return {
        "schema_version": "1.0",
        "workflow_version": policy.policy_version,
        "task_id": "MIGRATION-REQUIRES-HUMAN-SELECTION",
        "tier_decision": {
            "declared": tier,
            "suggested": tier,
            "justification": "Migrated from .workflow/tier",
        },
        "roles": {
            role: "REQUIRES-HUMAN-SELECTION"
            for role in policy.tiers[tier].get("required_roles", [])
        },
        "target_files": ["REQUIRES-HUMAN-SELECTION"],
        "artifacts": artifacts,
        "incidents": [],
    }
