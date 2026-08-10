from __future__ import annotations

import re
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, List, Optional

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

    def is_test_path(path: str) -> bool:
        parts = [part.lower() for part in Path(path).parts]
        name = parts[-1] if parts else ""
        return (
            any(part in {"test", "tests", "__tests__"} for part in parts[:-1])
            or name.startswith("test_")
            or ".test." in name
            or ".spec." in name
        )

    def is_non_product_path(path: str) -> bool:
        normalized = Path(path).as_posix()
        return normalized in config.get("non_product_exact_paths", []) or any(
            normalized.startswith(prefix)
            for prefix in config.get("non_product_path_prefixes", [])
        )

    production_files = [
        path
        for path in files
        if not is_test_path(path) and not is_non_product_path(path)
    ]
    top_levels = {
        Path(path).parts[0] if len(Path(path).parts) > 1 else "."
        for path in production_files
    }
    path_tokens = {
        token
        for path in production_files
        for token in re.findall(r"[a-z0-9]+", path.lower())
    }
    reasons = []
    if len(top_levels) >= config["cross_module_top_level_count"]:
        reasons.append("cross-module")
    if any(
        marker.lower() in path_tokens for marker in config["interface_path_markers"]
    ):
        reasons.append("interface-change")
    if any(marker.lower() in path_tokens for marker in config["schema_path_markers"]):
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
    project_root: Path,
    policy: WorkflowPolicy,
    target_files: Optional[Iterable[str]] = None,
) -> TierAssessment:
    root = project_root.resolve()
    pathspecs = sorted(set(target_files or ["."]))
    changed = set(
        line
        for line in _run_git(
            root,
            [
                "--literal-pathspecs",
                "diff",
                "HEAD",
                "--name-only",
                "--no-renames",
                "--relative",
                "--",
                *pathspecs,
            ],
        ).splitlines()
        if line
    )
    untracked = set(
        line
        for line in _run_git(
            root,
            [
                "--literal-pathspecs",
                "ls-files",
                "--others",
                "--exclude-standard",
                "--",
                *pathspecs,
            ],
        ).splitlines()
        if line
    )
    changed.update(untracked)
    lines_changed = 0
    for line in _run_git(
        root,
        [
            "--literal-pathspecs",
            "diff",
            "HEAD",
            "--numstat",
            "--no-renames",
            "--relative",
            "--",
            *pathspecs,
        ],
    ).splitlines():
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
