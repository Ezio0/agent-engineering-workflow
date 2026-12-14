import json
import os
import subprocess
from pathlib import Path


def test_tools_registry_covers_all_active_tools_and_assets(project_root: Path):
    registry = json.loads(
        (project_root / "config" / "tools.example.json").read_text(encoding="utf-8")
    )
    assert registry["schema_version"] == "1.0"
    tools = registry["tools"]
    assert set(tools) == {"codex", "claude-code", "antigravity", "qoder"}
    assert tools["antigravity"]["hook_config_file"] == "~/.gemini/config/hooks.json"

    for name, cfg in tools.items():
        assert cfg["enabled"] is True, name
        assert isinstance(cfg["skills_dir"], str) and cfg["skills_dir"]
        for key in ("hook_template", "platform_doc_en", "platform_doc_zh"):
            target = project_root / cfg[key]
            assert target.is_file(), f"{name}.{key} missing: {target}"
        if "plugin_manifest" in cfg:
            assert (project_root / cfg["plugin_manifest"]).is_file()
        if "execpolicy_template" in cfg:
            assert (project_root / cfg["execpolicy_template"]).is_file()


def test_install_skills_script_symlinks_only_active_skills_and_respects_force(
    project_root: Path, tmp_path: Path
):
    skills_dst = tmp_path / "tool-a" / "skills"
    agents_dst = tmp_path / "tool-a" / "agents"
    cfg_path = tmp_path / "tools.json"
    cfg_path.write_text(
        json.dumps(
            {
                "schema_version": "1.0",
                "tools": {
                    "tool-a": {
                        "enabled": True,
                        "skills_dir": str(skills_dst),
                        "agents_dir": str(agents_dst),
                    }
                },
            }
        ),
        encoding="utf-8",
    )

    installer = project_root / "scripts" / "install_skills.sh"

    # Dry-run creates nothing.
    dry = subprocess.run(
        ["bash", str(installer), "--config", str(cfg_path), "--dry-run"],
        text=True,
        capture_output=True,
        check=False,
    )
    assert dry.returncode == 0, dry.stderr
    assert not skills_dst.exists()

    # Pre-create a regular directory to verify skip without --force.
    conflict = skills_dst / "prd-authoring"
    conflict.mkdir(parents=True)
    (conflict / "keep.txt").write_text("existing", encoding="utf-8")

    run1 = subprocess.run(
        ["bash", str(installer), "--config", str(cfg_path)],
        text=True,
        capture_output=True,
        check=False,
    )
    assert run1.returncode == 0, run1.stderr
    assert not conflict.is_symlink()
    assert (conflict / "keep.txt").is_file()
    assert (skills_dst / "spec-authoring").is_symlink()
    assert os.readlink(skills_dst / "spec-authoring") == str(
        (project_root / "skills" / "spec-authoring").resolve()
    )
    assert not (skills_dst / "archive").exists()
    assert (agents_dst / "workflow-artifact-reviewer.md").is_symlink()
    assert (agents_dst / "workflow-technical-reviewer.md").is_symlink()

    # With --force, conflict is replaced by symlink and all 7 skills are linked.
    run2 = subprocess.run(
        ["bash", str(installer), "--config", str(cfg_path), "--force"],
        text=True,
        capture_output=True,
        check=False,
    )
    assert run2.returncode == 0, run2.stderr
    assert conflict.is_symlink()
    linked_skills = sorted(p.name for p in skills_dst.iterdir() if p.is_symlink())
    assert len(linked_skills) == 7
    assert "archive" not in linked_skills

    # Idempotent re-run reports 'ok'.
    run3 = subprocess.run(
        ["bash", str(installer), "--config", str(cfg_path)],
        text=True,
        capture_output=True,
        check=False,
    )
    assert run3.returncode == 0, run3.stderr
    assert "ok   " in run3.stdout

    # Dangling symlink is replaced cleanly.
    dangling = skills_dst / "review-gate"
    dangling.unlink()
    os.symlink(tmp_path / "nonexistent-target", dangling)
    run4 = subprocess.run(
        ["bash", str(installer), "--config", str(cfg_path), "--tool", "tool-a"],
        text=True,
        capture_output=True,
        check=False,
    )
    assert run4.returncode == 0, run4.stderr
    assert os.readlink(dangling) == str(
        (project_root / "skills" / "review-gate").resolve()
    )

    # Misconfigured destination pointing to repo's own skills dir refuses self-overwrite.
    self_cfg = tmp_path / "self-tools.json"
    self_cfg.write_text(
        json.dumps(
            {
                "schema_version": "1.0",
                "tools": {
                    "bad": {
                        "enabled": True,
                        "skills_dir": str(project_root / "skills"),
                        "agents_dir": None,
                    }
                },
            }
        ),
        encoding="utf-8",
    )
    run_self = subprocess.run(
        ["bash", str(installer), "--config", str(self_cfg), "--force"],
        text=True,
        capture_output=True,
        check=False,
    )
    assert run_self.returncode == 0
    assert "refusing self-overwrite" in run_self.stderr
    assert (project_root / "skills" / "prd-authoring" / "SKILL.md").is_file()

    # Explicit nonexistent --config fails even with --dry-run.
    run_missing = subprocess.run(
        ["bash", str(installer), "--config", str(tmp_path / "missing.json"), "--dry-run"],
        text=True,
        capture_output=True,
        check=False,
    )
    assert run_missing.returncode == 1
