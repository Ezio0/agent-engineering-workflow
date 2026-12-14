"""Static package contracts; these checks do not execute the Qoder runtime."""

import json
import re
from pathlib import PurePosixPath

import pytest


@pytest.fixture
def plugin(project_root):
    return json.loads(
        (project_root / ".qoder-plugin/plugin.json").read_text(encoding="utf-8")
    )


def _component(project_root, relative):
    assert isinstance(relative, str)
    path = PurePosixPath(relative)
    assert not path.is_absolute()
    assert ".." not in path.parts
    assert "archive" not in path.parts
    resolved = (project_root / path).resolve()
    resolved.relative_to(project_root.resolve())
    assert resolved.exists(), relative
    return resolved


def _frontmatter(path):
    text = path.read_text(encoding="utf-8")
    assert text.startswith("---\n")
    frontmatter, body = text[4:].split("\n---\n", 1)
    fields = {}
    for line in frontmatter.splitlines():
        key, value = line.split(":", 1)
        assert key not in fields, "duplicate frontmatter key"
        fields[key] = value.strip()
    return fields, body


def test_manifest_declares_supported_metadata_and_explicit_components(plugin):
    # Only documented Qoder metadata and component declarations are exported.
    assert set(plugin) == {"name", "version", "description", "license", "skills", "agents"}
    assert re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", plugin["name"])
    assert plugin["version"] == "4.0.0"
    assert plugin["license"] == "MIT"
    assert isinstance(plugin["description"], str) and plugin["description"].strip()


def test_plugin_exports_every_active_skill_without_archive(project_root, plugin):
    assert isinstance(plugin["skills"], list) and plugin["skills"]
    exported = [_component(project_root, path) for path in plugin["skills"]]
    assert len(exported) == len(set(exported)) == 7
    active = {
        path.parent.resolve()
        for path in (project_root / "skills").glob("*/SKILL.md")
        if path.parent.name != "archive"
    }
    assert set(exported) == active
    assert not list((project_root / "skills" / "archive").rglob("SKILL.md"))
    for directory in exported:
        assert (directory / "SKILL.md").is_file()


def test_plugin_exports_only_both_independent_reviewers(project_root, plugin):
    assert isinstance(plugin["agents"], list)
    exported = [_component(project_root, path) for path in plugin["agents"]]
    assert len(exported) == len(set(exported)) == 2
    assert {path.name for path in exported} == {
        "workflow-artifact-reviewer.md",
        "workflow-technical-reviewer.md",
    }
    assert all(path.parent == project_root / "agents" for path in exported)


@pytest.mark.parametrize("name", ["workflow-artifact-reviewer", "workflow-technical-reviewer"])
def test_reviewers_have_read_only_permissions_and_explicit_roots(project_root, name):
    fields, body = _frontmatter(project_root / "agents" / (name + ".md"))
    body = " ".join(body.split())
    assert set(fields) == {"name", "description", "tools"}
    assert fields["name"] == name
    assert fields["description"]
    assert {tool.strip() for tool in fields["tools"].split(",")} == {"Read", "Grep", "Glob"}
    assert "workflow_source_root" in body
    assert "target_project_root" in body
    assert "author_id" in body or "implementer_id" in body
    assert "reviewer_id" in body
    assert "Do not edit" in body
    assert "Do not execute" in body


def test_adapter_documents_installation_and_source_dependencies(project_root):
    path = project_root / "docs/platforms/qoder.md"
    text = path.read_text(encoding="utf-8")
    for required in (
        ".qoder-plugin/plugin.json", ".qoder/skills", ".qoder/agents",
        "workflow_source_root", "target_project_root", "qoder plugins validate",
        "AGENTS.md", "Experts", "Accept", "not executed",
    ):
        assert required in text
    for destination in re.findall(r"\]\(([^)]+)\)", text):
        if destination.startswith("https://"):
            continue
        linked = (path.parent / destination).resolve()
        linked.relative_to(project_root.resolve())
        assert linked.exists(), destination
