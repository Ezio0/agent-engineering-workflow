from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, List, Mapping


@dataclass(frozen=True)
class NeutralityFinding:
    rule_id: str
    path: Path
    line: int


def scan_content(
    project_root: Path,
    scan_roots: Iterable[str],
    exclude_paths: Iterable[str],
    patterns: Mapping[str, str],
) -> List[NeutralityFinding]:
    root = project_root.resolve()
    excluded = [(root / value).resolve() for value in exclude_paths]
    compiled = {name: re.compile(value) for name, value in patterns.items()}
    files = []
    for value in scan_roots:
        path = root / value
        if path.is_file():
            files.append(path)
        elif path.is_dir():
            files.extend(
                candidate
                for candidate in path.rglob("*")
                if candidate.is_file()
                and candidate.suffix in {".md", ".py", ".json", ".yml", ".yaml", ".sh"}
            )
    findings = []
    for path in sorted(set(files)):
        resolved = path.resolve()
        if any(
            resolved == excluded_path
            or excluded_path in resolved.parents
            for excluded_path in excluded
        ):
            continue
        try:
            lines = path.read_text(encoding="utf-8").splitlines()
        except (OSError, UnicodeDecodeError):
            continue
        for number, line in enumerate(lines, 1):
            for rule_id, pattern in compiled.items():
                if pattern.search(line):
                    findings.append(NeutralityFinding(rule_id, path, number))
    return findings
