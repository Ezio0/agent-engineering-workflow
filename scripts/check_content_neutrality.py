#!/usr/bin/env python3
from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from core.content_neutrality import scan_content
from core.workflow_policy import load_policy


def main() -> int:
    policy = load_policy(REPO_ROOT / "config" / "workflow-policy.json")
    config = policy.raw["content_neutrality"]
    findings = scan_content(
        REPO_ROOT,
        config["scan_roots"],
        config["exclude_paths"],
        config["patterns"],
    )
    for finding in findings:
        print(
            "%s:%s: %s"
            % (
                finding.path.relative_to(REPO_ROOT),
                finding.line,
                finding.rule_id,
            )
        )
    print("%s neutrality finding(s)" % len(findings))
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
