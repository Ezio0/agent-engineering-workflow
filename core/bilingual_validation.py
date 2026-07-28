from __future__ import annotations

import re
from pathlib import Path
from typing import List

from .workflow_types import CheckResult


def _heading_levels(path: Path) -> List[int]:
    levels = []
    for line in path.read_text(encoding="utf-8").splitlines():
        match = re.match(r"^(#{1,6})\s+", line)
        if match:
            levels.append(len(match.group(1)))
    return levels


def validate_pair(en_path: Path, zh_path: Path) -> List[CheckResult]:
    if not en_path.exists() or not zh_path.exists():
        return [
            CheckResult(
                check_id="bilingual.pair-exists",
                passed=False,
                subject=str(en_path if not en_path.exists() else zh_path),
                message="declared bilingual pair is incomplete",
            )
        ]
    en_levels = _heading_levels(en_path)
    zh_levels = _heading_levels(zh_path)
    if en_levels != zh_levels:
        return [
            CheckResult(
                check_id="bilingual.heading-structure",
                passed=False,
                subject=str(en_path),
                message="ordered heading structure differs: en=%s zh=%s"
                % (en_levels, zh_levels),
            )
        ]
    return []
