#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[4]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from core.legacy.artifact_review import (  # noqa: E402
    ArtifactReviewError,
    load_delivery_graph,
    reduce_verdict,
)


def _load(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ArtifactReviewError(
            "E_INPUT", "cannot load %s: %s" % (path, exc)
        ) from exc


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Validate and reduce an artifact review bundle"
    )
    parser.add_argument("--envelope", type=Path, required=True)
    parser.add_argument("--state", type=Path, required=True)
    parser.add_argument("--verdict", type=Path, required=True)
    parser.add_argument(
        "--graph", type=Path, default=REPO_ROOT / "config" / "archive" / "delivery-graph.json"
    )
    parser.add_argument(
        "--policy", type=Path, default=REPO_ROOT / "config" / "workflow-policy.json"
    )
    parser.add_argument("--format", choices=("text", "json"), default="text")
    return parser


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    try:
        graph = load_delivery_graph(args.graph)
        policy = _load(args.policy)["artifact_review"]
        decision = reduce_verdict(
            _load(args.envelope),
            _load(args.state),
            _load(args.verdict),
            graph,
            policy,
        )
    except (ArtifactReviewError, KeyError, TypeError) as exc:
        code = exc.code if isinstance(exc, ArtifactReviewError) else "E_INPUT"
        decision = {"decision": "INVALID", "code": code, "message": str(exc)}
        print(
            json.dumps(decision, ensure_ascii=False, indent=2)
            if args.format == "json"
            else "%s: %s" % (code, decision["message"])
        )
        return 2
    print(
        json.dumps(decision, ensure_ascii=False, indent=2)
        if args.format == "json"
        else "%s %s: %s"
        % (decision["decision"], decision["code"], decision["message"])
    )
    return 0 if decision["decision"] in {"ADVANCE", "COMPLETE"} else 1


if __name__ == "__main__":
    sys.exit(main())
