from __future__ import annotations

import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, List

from .workflow_policy import WorkflowPolicy


@dataclass(frozen=True)
class TierAssessment:
    suggested: str
    files_changed: int
    lines_changed: int
    reasons: List[str]


def assess_changes(
    paths: Iterable[str], lines_changed: int, policy: WorkflowPolicy
) -> TierAssessment:
    files = sorted(set(paths))
    config = policy.classification
    top_levels = {
        Path(path).parts[0] if len(Path(path).parts) > 1 else "."
        for path in files
    }
    joined = " ".join(files).lower()
    reasons = []
    if len(top_levels) >= config["cross_module_top_level_count"]:
        reasons.append("cross-module")
    if any(marker in joined for marker in config["interface_path_markers"]):
        reasons.append("interface-change")
    if any(marker in joined for marker in config["schema_path_markers"]):
        reasons.append("schema-change")
    if lines_changed > config["large_change_lines"]:
        reasons.append("large-line-change")
    if len(files) > config["large_change_files"]:
        reasons.append("large-file-change")
    if reasons:
        suggested = "T2"
    elif len(files) <= 1 and lines_changed < config["direct_change_lines"]:
        suggested = "T0"
        reasons.append("small-direct-change")
    else:
        suggested = "T1"
        reasons.append("bounded-change")
    return TierAssessment(suggested, len(files), lines_changed, reasons)


def _run_git(root: Path, args: List[str]) -> str:
    result = subprocess.run(
        ["git", *args],
        cwd=root,
        check=True,
        capture_output=True,
        text=True,
        shell=False,
    )
    return result.stdout


def classify_worktree(
    project_root: Path, policy: WorkflowPolicy
) -> TierAssessment:
    root = project_root.resolve()
    changed = set(
        line
        for line in _run_git(root, ["diff", "HEAD", "--name-only"]).splitlines()
        if line
    )
    untracked = set(
        line
        for line in _run_git(
            root, ["ls-files", "--others", "--exclude-standard"]
        ).splitlines()
        if line
    )
    changed.update(untracked)
    lines_changed = 0
    for line in _run_git(root, ["diff", "HEAD", "--numstat"]).splitlines():
        parts = line.split("\t", 2)
        if len(parts) >= 2:
            for value in parts[:2]:
                if value.isdigit():
                    lines_changed += int(value)
    for relative in untracked:
        path = root / relative
        try:
            lines_changed += sum(1 for _ in path.open("rb"))
        except OSError:
            continue
    return assess_changes(changed, lines_changed, policy)
