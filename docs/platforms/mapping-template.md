# Platform Mapping Template

> Chinese version: [mapping-template-zh.md](mapping-template-zh.md)

Use this template when adding a new coding tool to the standards library.
Mappings describe how a tool loads shared skills, reviewer agents, rules and
hooks; they must never redefine Tier rules or authorization boundaries.

## 1. Onboarding Checklist

- [ ] Register the tool in `config/tools.example.json` (skills dir, agents dir,
      rule file, hook config path, hook template, EN/ZH platform doc paths).
- [ ] Add a hook or command-policy template under `config/hooks/` calling
      `scripts/guard_irreversible.py` against `config/guard/irreversible-commands.json`.
- [ ] Verify the tool's exact hook stdin/stdout/exit-code contract against its
      official documentation and add protocol support + unit tests in
      `scripts/guard_irreversible.py` and `tests/unit/test_guard_irreversible.py`.
- [ ] Add bilingual platform mapping files `docs/platforms/<tool>.md` and
      `docs/platforms/<tool>-zh.md` with matching h1/h2/h3 headings.
- [ ] Run `scripts/install_skills.sh --tool <tool> --dry-run`, pytest,
      `bilingual_lint.py --strict .`, and `check_content_neutrality.py`.
- [ ] Execute a local smoke check: load `prd-authoring` from the symlinked
      source and confirm `git push --dry-run` is blocked.

## 2. Loading Shared Skills, Agents and Rules

Document exact user-level and project-level paths, plugin manifests if any, and
how read-only independent reviewer agents are invoked.

## 3. Irreversible-Command Guard

Document the hook config file, matching tool name, stdin/stdout/exit-code
behavior (especially whether failures fail open or closed), and the template
path under `config/hooks/`.

## 4. Authority Boundaries

List any tool-specific UI buttons, permission flags or modes that must never be
mistaken for commit, push, merge, deploy, release or external-message authority.
