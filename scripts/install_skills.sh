#!/usr/bin/env bash
# Symlink active Agent Engineering Workflow skills and reviewer agents into each
# coding tool registered in config/tools.json (or a custom --config path).
#
# Safety note: this script writes symlinks under user home directories (~/*).
# It is meant to be run manually by the repository owner, never automatically
# by an agent or CI against a real home directory.
#
# Usage:
#   ./scripts/install_skills.sh [--config PATH] [--tool NAME] [--dry-run] [--force]

set -euo pipefail

REPO_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
CONFIG_PATH="$REPO_ROOT/config/tools.json"
EXPLICIT_CONFIG=0
FILTER_TOOL=""
DRY_RUN=0
FORCE=0

usage() {
  cat <<'EOF'
Usage: install_skills.sh [--config PATH] [--tool NAME] [--dry-run] [--force]

Options:
  --config PATH  Path to tools config JSON (default: config/tools.json,
                 falls back to config/tools.example.json in --dry-run mode)
  --tool NAME    Install only for one tool key (e.g. codex, claude-code, antigravity, qoder)
  --dry-run      Print planned symlinks without creating files
  --force        Replace existing non-symlink files or directories at destination
  -h, --help     Show this help message
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --config)
      if [[ $# -lt 2 ]]; then
        echo "Missing value for --config" >&2
        exit 2
      fi
      CONFIG_PATH="$2"
      EXPLICIT_CONFIG=1
      shift 2
      ;;
    --tool)
      if [[ $# -lt 2 ]]; then
        echo "Missing value for --tool" >&2
        exit 2
      fi
      FILTER_TOOL="$2"
      shift 2
      ;;
    --dry-run)
      DRY_RUN=1
      shift
      ;;
    --force)
      FORCE=1
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "Unknown argument: $1" >&2
      usage >&2
      exit 2
      ;;
  esac
done

if [[ ! -f "$CONFIG_PATH" ]]; then
  if [[ "$DRY_RUN" -eq 1 && "$EXPLICIT_CONFIG" -eq 0 && -f "$REPO_ROOT/config/tools.example.json" ]]; then
    CONFIG_PATH="$REPO_ROOT/config/tools.example.json"
  else
    echo "Config not found: $CONFIG_PATH" >&2
    echo "Copy config/tools.example.json to config/tools.json first." >&2
    exit 1
  fi
fi

python3 - "$REPO_ROOT" "$CONFIG_PATH" "$FILTER_TOOL" "$DRY_RUN" "$FORCE" <<'PY'
import json
import os
import shutil
import sys
from pathlib import Path

repo_root = Path(sys.argv[1]).resolve()
config_path = Path(sys.argv[2]).resolve()
filter_tool = sys.argv[3]
dry_run = sys.argv[4] == "1"
force = sys.argv[5] == "1"

data = json.loads(config_path.read_text(encoding="utf-8"))
tools = data.get("tools", {})
if not isinstance(tools, dict) or not tools:
    print("Error: config has no tools entries", file=sys.stderr)
    sys.exit(1)

if filter_tool and filter_tool not in tools:
    print(f"Error: unknown tool {filter_tool!r} in {config_path}", file=sys.stderr)
    sys.exit(1)

active_skills = sorted(
    p.parent for p in (repo_root / "skills").glob("*/SKILL.md")
    if p.parent.name != "archive"
)
active_agents = sorted((repo_root / "agents").glob("*.md"))

def link_one(src: Path, dst: Path) -> None:
    try:
        is_link = dst.is_symlink()
        exists = dst.exists()
        same_target = (not is_link) and exists and dst.resolve() == src.resolve()
    except PermissionError:
        if dry_run:
            print(f"  plan link {dst} -> {src} (uninspected)")
            return
        raise
    if same_target:
        print(f"  skip {dst} (destination resolves to source; refusing self-overwrite)", file=sys.stderr)
        return
    if is_link:
        current = os.readlink(dst)
        if Path(current) == src:
            print(f"  ok   {dst} -> {src}")
            return
        if dry_run:
            print(f"  plan relink {dst} -> {src}")
            return
        dst.unlink()
    elif exists:
        if not force:
            print(f"  skip {dst} (exists and is not a symlink; re-run with --force to replace)", file=sys.stderr)
            return
        if dry_run:
            print(f"  plan replace {dst} -> {src}")
            return
        if dst.is_dir():
            shutil.rmtree(dst)
        else:
            dst.unlink()
    else:
        if dry_run:
            print(f"  plan link {dst} -> {src}")
            return

    dst.parent.mkdir(parents=True, exist_ok=True)
    os.symlink(src, dst)
    print(f"  link {dst} -> {src}")

for name, cfg in tools.items():
    if filter_tool and name != filter_tool:
        continue
    if not cfg.get("enabled", True):
        print(f"[{name}] disabled, skipping")
        continue
    print(f"[{name}]")
    skills_dir = cfg.get("skills_dir")
    if skills_dir:
        target_dir = Path(os.path.expanduser(skills_dir))
        for skill in active_skills:
            link_one(skill, target_dir / skill.name)
    agents_dir = cfg.get("agents_dir")
    if agents_dir:
        target_dir = Path(os.path.expanduser(agents_dir))
        for agent in active_agents:
            link_one(agent, target_dir / agent.name)
PY
