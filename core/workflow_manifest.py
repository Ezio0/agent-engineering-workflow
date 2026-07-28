from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List


class ManifestError(ValueError):
    """Raised when project Manifest data is missing, unsafe, or invalid."""


@dataclass(frozen=True)
class WorkflowManifest:
    schema_version: str
    workflow_version: str
    task_id: str
    tier_decision: Dict[str, Any]
    artifacts: Dict[str, List[Path]]
    incidents: List[Path]
    path: Path
    project_root: Path


def _resolve_project_path(root: Path, relative: str) -> Path:
    if not isinstance(relative, str) or not relative:
        raise ManifestError("artifact path must be a non-empty string")
    candidate = root / relative
    try:
        resolved = candidate.resolve(strict=True)
    except OSError as exc:
        raise ManifestError("artifact does not exist: %s" % relative) from exc
    try:
        resolved.relative_to(root)
    except ValueError as exc:
        raise ManifestError("artifact resolves outside project root: %s" % relative) from exc
    return resolved


def load_manifest(project_root: Path, path: Path) -> WorkflowManifest:
    root = project_root.resolve()
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ManifestError("cannot load manifest: %s" % exc) from exc
    if not isinstance(data, dict) or data.get("schema_version") != "1.0":
        raise ManifestError("unsupported manifest schema_version")

    task_id = data.get("task_id")
    tier_decision = data.get("tier_decision")
    artifact_data = data.get("artifacts")
    if not isinstance(task_id, str) or not task_id:
        raise ManifestError("task_id is required")
    if not isinstance(tier_decision, dict):
        raise ManifestError("tier_decision must be an object")
    if not isinstance(artifact_data, dict):
        raise ManifestError("artifacts must be an object")

    artifacts: Dict[str, List[Path]] = {}
    for kind, values in artifact_data.items():
        if not isinstance(values, list) or not values:
            raise ManifestError("artifact %s must be a non-empty list" % kind)
        artifacts[kind] = [_resolve_project_path(root, value) for value in values]

    incident_data = data.get("incidents", [])
    if not isinstance(incident_data, list):
        raise ManifestError("incidents must be a list")
    incidents = [_resolve_project_path(root, value) for value in incident_data]
    return WorkflowManifest(
        schema_version=data["schema_version"],
        workflow_version=str(data.get("workflow_version", "")),
        task_id=task_id,
        tier_decision=tier_decision,
        artifacts=artifacts,
        incidents=incidents,
        path=path.resolve(),
        project_root=root,
    )
